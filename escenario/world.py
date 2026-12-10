"""Una zona jugable: junta jugador, enemigos, plataformas, cámara y efectos, y resuelve el combate."""
import json
import math
import random
import os
import pygame
import fonts
from config import IMG_DIR, DATA_DIR, GROUND, CARMINE, CARMINE_LIGHT, GOLD, BONE, INK, OCHRE
from config import sprite_path
from camera import Camera
from player import Player, MAX_KNOTS
from stonePlatform import StonePlatform
from particles import ParticleManager
from bulletManager import BulletManager
from enemySpawner import EnemySpawner
from collisionDetector import CollisionDetector
from background import Background
from whisperText import WhisperText
from otorongo import Otorongo
from huaca import Huaca
from huacaFx import HuacaFx
from ejecucion import EjecucionFx
from effectManager import EffectManager
from incaCage import IncaCage
from ambience import Ambience
from tambo import Tambo, HEAL_KNOTS, HEAL_KALLPA
from falsoViracocha import FalsoViracocha
from fraileNegro import FraileNegro
from spiritWorld import SpiritWorld
from barrier import Barrier
from quipu import Quipu
from allies import Allies
from soldier import Soldier
from attackDirector import AttackDirector
from door import Door


def load_zones():
    with open(os.path.join(DATA_DIR, 'zones.json'), encoding='utf-8') as f:
        return json.load(f)


class World:
    def __init__(self, zone, sounds, events=None, voices=1):
        self.zone = zone
        self.sounds = sounds
        self.events = events if events is not None else []   # avisos para la pantalla (títulos, jefe)
        self.width = zone['width']
        self.player = Player(40)
        style = zone.get('platform_style', 'piedra')
        self.platforms = [self._platform(p, style) for p in zone['platforms']]
        self.spirit = SpiritWorld()
        self.barriers = [Barrier(**b) if isinstance(b, dict) else Barrier(b) for b in zone.get('barriers', [])]
        self.quipus = [Quipu(**q) for q in zone.get('quipus', [])]
        self.allies = Allies(voices)
        self.purified = 0
        self.destroyed = 0
        self.quipus_found = 0
        self.enemies = []
        self.camera = Camera(self.width)
        self.particles = ParticleManager()
        self.effects = EffectManager()           # efectos de pixel art (pixelfx)
        # fuegos fijos del escenario (braseros y antorchas), definidos en data/zones.json
        self.fires = [(f['x'], f.get('tipo', 'brasero')) for f in zone.get('fuegos', [])]
        self.cage = IncaCage(zone['jaula']['x']) if zone.get('jaula') else None   # la cabeza del Inca presa
        self.ambience = Ambience(zone.get('ambiente', []))     # niebla y rayos de luz
        self.boss_light = False        # la luz que baja cuando cae el jefe y se libera un general
        self.silhouette = bool(zone.get('silueta'))   # el último atardecer: todos son sombras negras contra el sol
        self.bullets = BulletManager()
        self.spawner = EnemySpawner(zone['waves'])
        self.collisions = CollisionDetector()
        self.background = Background(zone['background'], self.width)
        self.texts = WhisperText()
        self.hints = list(zone.get('hints', []))
        self.hint = None
        self.hint_hold = False        # True mientras otro cartel ocupa la parte de arriba
        self.hitstop = 0.0
        self.chain = 0                 # golpes seguidos sin que te toquen (el contador de combo)
        self.chain_t = 0.0
        self.t = 0.0
        self.boss = None
        self.otorongos_born = 0
        self.kills = 0
        self.director = AttackDirector()
        self.attack_log = []           # momentos en que el jugador atacó (para que la IA reaccione)
        door_kind = zone.get('door', 'puerta1')
        door_x = self.width / 2 if door_kind == 'portal' else self.width - 80
        self.door = Door(door_x, door_kind)
        self.corpses = []              # soldados caídos que se desvanecen
        self.waves_fx = []             # ondas del golpe de Inti
        self.pickups = []              # hojas de coca en el suelo
        self.fx = []                   # animaciones de huacas purificadas o destruidas
        self.tambos = [Tambo(t['x'] if isinstance(t, dict) else t) for t in zone.get('tambos', [])]
        self.checkpoint = None         # lo que guarda el último tambo encendido

    @staticmethod
    def _platform(p, style):
        if isinstance(p, dict):
            return StonePlatform(p['x'], p['y'], p['w'], p.get('style', style), p.get('realm', 'ambos'))
        return StonePlatform(*p) if len(p) > 3 else StonePlatform(*p, style)

    def active_platforms(self):
        return [pl for pl in self.platforms if self.spirit.realm_ok(pl.realm)]

    @property
    def voices(self):
        return self.allies.voices

    # ---------- eventos que llaman otras clases ----------
    def on_otorongo_born(self, tiger):
        self.otorongos_born += 1
        self.camera.add_shake(0.6)
        self.particles.burst(tiger.x, GROUND - 15, INK, 30, 160)
        self.particles.burst(tiger.x, GROUND - 15, OCHRE, 14, 120)
        self.sounds.play('roar')
        self.sounds.stinger('rugido')
        self.events.append(('banner', 'Tres voces hacen un otorongo'))

    def on_boss(self, kind, boss):
        self.boss = boss
        if kind == 'fraile':
            self.events.append(('boss', 'El Fraile Negro', 'el que encadenó el alma del Inca'))
        elif kind == 'anda':
            self.events.append(('boss', 'El Anda del Santo', 'el altar que encierra a Rumiñahui'))
        elif kind == 'viracocha':
            self.events.append(('boss', 'El Falso Viracocha', 'el rumor hecho dios, de tres bocas'))
        else:
            self.events.append(('boss', 'Otorongo de Hierro', 'la bestia de hierro del falso tigre'))

    # ---------- lo que usa la IA de los enemigos ----------
    def alert_nearby(self, source, radius, force=False):
        """Un soldado que te ve avisa a los que están cerca (con un pequeño retraso, como un grito)."""
        for e in self.enemies:
            if e is not source and e.alive and hasattr(e, 'alert') and abs(e.x - source.x) <= radius:
                if force or not e.aware:
                    e.alert(self, shout=False, delay=0.25)

    def aggression(self):
        """Cuántas veces atacó el jugador en los últimos 2.5 segundos."""
        self.attack_log = [t for t in self.attack_log if self.t - t < 2.5]
        return len(self.attack_log)

    # ---------- entrada ----------
    def handle_key(self, key):
        p = self.player
        if p.chew > 0:                          # mascando coca: hay que esperar
            return
        if key == pygame.K_h:
            if p.press_chew():
                self.sounds.play('text')
                self.texts.add('mascando coca…', p.x, p.y - 62, (130, 170, 90), 0.6, 8)
            elif p.coca <= 0:
                self.texts.add('la chuspa está vacía', p.x, p.y - 60, (150, 130, 110), 1.0, 8)
            return
        if key in (pygame.K_w, pygame.K_SPACE, pygame.K_UP):
            p.press_jump()
        elif key in (pygame.K_j, pygame.K_z):
            move = p.press_attack()
            if move:
                self.sounds.play('whip')
                self.attack_log.append(self.t)
                self._act_move(move)
        elif key in (pygame.K_l, pygame.K_c):
            if p.press_special():
                if self.voices >= 3:
                    self.allies.roar(self)          # las tres voces: el Otorongo Dorado
                    if isinstance(self.boss, FraileNegro) and self.boss.alive:
                        self.boss.on_roar(self)
                else:
                    self._inti_wave()
            else:
                self.texts.add('falta Kallpa', p.x, p.y - 60, (150, 130, 110), 0.8, 8)
        elif key == pygame.K_q:
            self.spirit.toggle(self)
        elif key == pygame.K_u:
            self.allies.call('rumi', self)
        elif key == pygame.K_i:
            self.allies.call('quisquis', self)
        elif key in (pygame.K_e, pygame.K_f):
            if self.kneeling_huaca():
                self.purify_nearby()
            elif self.execution_target():
                self.start_execution(self.execution_target())
            else:
                self.use_tambo()
        elif key in (pygame.K_k, pygame.K_x, pygame.K_LSHIFT):
            if p.press_dash():
                self.sounds.play('dash')
                self.particles.burst(p.x - p.face * 6, p.y - 3, (150, 128, 100), 8, 70)   # polvo al arrancar

    # ---------- bucle ----------
    def update(self, dt, keys):
        self.t += dt
        if self.hitstop > 0:          # congelar unos milisegundos: los golpes pesan
            self.hitstop -= dt
            return
        p = self.player
        was_ground = p.on_ground
        p.update(dt, keys, self.active_platforms(), self.width)
        for b in self.barriers:
            b.block(p, self.spirit)
        self.spirit.update(dt, self)
        self.allies.update(dt, self)
        for q in self.quipus:
            if not q.taken and self.spirit.realm_ok(q.realm) and q.rect().colliderect(p.rect()):
                self._take_quipu(q)
        if was_ground and not p.on_ground and p.vy < 0:
            self.sounds.play('jump')
        self.spawner.update(dt, self)
        for e in self.enemies:
            if e.alive:
                e.update(dt, p, self)
                line = e.wants_to_talk()
                if line and abs(e.x - p.x) < 260:
                    self.texts.add(line, e.x, e.y - e.h - 4, (170, 150, 140), 1.8, 8, shout=True)
        self.bullets.update(dt, self.particles)
        solid = [e for e in self.enemies if e.alive and not self.is_shade(e)]
        self.collisions.player_attacks(p, solid, self._hit_enemy)
        self.collisions.enemy_attacks(solid, p, self._hit_player)
        if not self.spirit.active:       # los disparos de los vivos no alcanzan el Ukhu Pacha
            self.collisions.projectiles(self.bullets, p, self._hit_by_bullet, self._parry)
        for e in self.enemies:           # tocar al otorongo también duele
            if e.alive and isinstance(e, Otorongo) and e.state == 'prowl' and e.rect().colliderect(p.rect()):
                self._hit_player(e)
        for e in self.enemies:                 # algunos enemigos sueltan un kintu de coca al morir
            if not e.alive and not getattr(e, 'coca_checked', False):
                e.coca_checked = True
                self._maybe_drop_coca(e)
        self.enemies = [e for e in self.enemies if e.alive]
        for leaf in self.pickups:
            leaf.update(dt, self)
            if not leaf.taken and leaf.rect().colliderect(p.rect()) and p.alive:
                leaf.taken = True
                self._take_coca(leaf)
        self.pickups = [l for l in self.pickups if not l.done()]
        if p.chew_done:
            p.chew_done = False
            self.sounds.play('bell')
            self.particles.burst(p.x, p.y - 26, (120, 170, 80), 14, 70, up=30)
            self.effects.play('coca', p.x, p.y, follow=p)
            self.texts.add('+ vida', p.x, p.y - 62, (140, 200, 100), 1.0, 10)
        if p.chew > 0 and random.random() < 0.4:
            self.particles.burst(p.x + p.face * 4, p.y - 34, (110, 160, 70), 1, 25, up=20)
        self.particles.update(dt)
        self.effects.update(dt)
        self.chain_t -= dt
        if self.chain_t <= 0:
            self.chain = 0
        if p.slam_landed:
            p.slam_landed = False
            self._condor_land()
        if self.cage:
            self.cage.update(dt, self)
        self._dramatic_entrances()
        if self.boss is not None and not self.boss.alive and not self.boss_light:
            self._boss_freed()
        self.texts.update(dt)
        if self.cleared() and not (self.boss is not None and self.boss.alive):
            self.door.open(self)
        self.door.update(dt)
        for c in self.corpses:                 # el cuerpo cae hasta el suelo (o la plataforma) antes de desvanecerse
            e = c[0]
            if not getattr(e, 'landed', False):
                e.fall_vy = getattr(e, 'fall_vy', 0.0) + 900 * dt
                prev = e.y
                e.y = min(GROUND, e.y + e.fall_vy * dt)
                e.landed = e.y >= GROUND
                for pl in self.platforms:
                    if pl.x - 3 < e.x < pl.x + pl.w + 3 and prev <= pl.y + 1 <= e.y + 1:
                        e.y, e.landed = pl.y, True
                        break
                if e.landed:
                    c[1] = max(c[1], 2.2)          # recién tocó el suelo: que se vea un rato
                    continue
            c[1] -= dt
        self.corpses = [c for c in self.corpses if c[1] > 0]
        for tb in self.tambos:
            tb.update(dt)
        for f in self.fx:
            f.update(dt, self)
        self.fx = [f for f in self.fx if not f.done()]
        for w in self.waves_fx:
            w[3] += dt
        self.waves_fx = [w for w in self.waves_fx if w[3] < (INTI_TIME if _inti_imgs() else 0.5)]
        self.camera.update(dt, p.x)
        if self.width <= 480:
            self.camera.x = 0
        for h in list(self.hints):
            if p.x >= h[0]:
                self.hint = (h[1], 6.0)
                self.hints.remove(h)
        if self.hint and not self.hint_hold:
            self.hint = (self.hint[0], self.hint[1] - dt)
            if self.hint[1] <= 0:
                self.hint = None

    def is_shade(self, e):
        """Desde el Ukhu Pacha, los soldados vivos (sin oro maldito) y los chasquis son sombras
        del otro mundo: no puedes herirlos y ellos tampoco a ti. Jefes y huacas siguen ahí."""
        if not self.spirit.active or e is self.boss:
            return False
        from chasqui import Chasqui
        from andaDelSanto import AndaDelSanto
        if isinstance(e, AndaDelSanto):
            return False
        if isinstance(e, Soldier):
            return not e.corroido
        return isinstance(e, Chasqui)

    # ---------- ejecuciones (penitencias) ----------
    EXEC_REACH = 52

    def execution_target(self):
        """El enemigo aturdido o malherido más cercano al que Inkarry puede aplicar una penitencia."""
        p = self.player
        if not p.alive or p.execute > 0 or p.hurt > 0:
            return None
        best, best_d = None, 1e9
        for e in self.enemies:
            if isinstance(e, Soldier) and not self.is_shade(e) and e.executable(self):
                d = abs(e.x - p.x)
                if d <= self.EXEC_REACH and abs(e.y - p.y) < 35 and d < best_d:
                    best, best_d = e, d
        return best

    def start_execution(self, e):
        p = self.player
        p.execute = 0.95
        p.face = 1 if e.x >= p.x else -1
        p.vx = 0.0
        p.inv = max(p.inv, 1.2)
        p.guard = False
        e.vx = 0.0
        e.set_state('stagger', 1.5)
        self.fx.append(EjecucionFx(e, p))
        self.sounds.play('whip')
        self.hitstop = 0.1
        self.texts.add('penitencia', p.x, p.y - 64, GOLD, 1.0, 10)

    def finish_execution(self, e):
        """Los nudos se cierran: el enemigo cae. Un jefe pequeño (el Anda) solo pierde buena parte de su vida."""
        p = self.player
        r = e.rect()
        boss = e.max_hp >= 10
        dmg = max(1, int(e.max_hp * 0.4)) if boss else e.hp
        e.coca_sure = True                           # la penitencia siempre deja coca
        died = e.hurt(dmg, p.face)
        self.sounds.play('kill')
        self.sounds.play('bell')
        self.camera.add_shake(0.4)
        self.hitstop = 0.16
        self.particles.burst(r.centerx, r.centery, GOLD, 22, 150)
        self.particles.burst(r.centerx, r.centery, CARMINE, 14, 130)
        self.particles.burst(r.centerx, r.centery, INK, 10, 100)
        p.gain_kallpa(20)
        p.knots = min(MAX_KNOTS, p.knots + 10)
        self.texts.add('+ nudo', p.x, p.y - 34, GOLD, 1.2, 9)
        if died:
            self._leave_corpse(e)
            self.kills += 1
        elif e.alive:
            e.set_state('hurt', 0.8)

    # ---------- huacas, quipus y aliados ----------
    def kneeling_huaca(self):
        p = self.player
        for e in self.enemies:
            if isinstance(e, Huaca) and e.kneeling and e.alive and abs(e.x - p.x) < 46 and abs(e.y - p.y) < 50:
                return e
        return None

    def purify_nearby(self):
        h = self.kneeling_huaca()
        p = self.player
        if not h:
            return
        if p.kallpa < Huaca.PURIFY_COST:
            self.texts.add(f'purificar cuesta {Huaca.PURIFY_COST} de Kallpa', p.x, p.y - 60, (150, 130, 110), 1.0, 8)
            return
        p.kallpa -= Huaca.PURIFY_COST
        h.decide('purificada')
        self.fx.append(HuacaFx(h, 'purificada'))
        self.purified += 1
        self.sounds.play('bell')
        self.sounds.play('pututu')
        self.particles.burst(h.x, h.y - 16, GOLD, 40, 160)
        self.effects.play('alma', h.x, h.y)
        self.particles.burst(h.x, h.y - 30, BONE, 16, 110)
        self.camera.add_shake(0.35)
        self.hitstop = 0.12
        self.spirit.flash = 0.35                  # destello dorado en toda la pantalla
        self.texts.add('huaca purificada', h.x, h.y - 70, GOLD, 2.4, 13)
        self.texts.add('«Gracias, guerrero del quipu… nos envenenaron.»', h.x, h.y - 54, BONE, 3.0, 9)

    # ---------- tambos: guardar el camino ----------
    def nearby_tambo(self):
        for t in self.tambos:
            if t.near(self.player):
                return t
        return None

    def use_tambo(self):
        t, p = self.nearby_tambo(), self.player
        if not t:
            return
        if t.lit:
            self.texts.add('este tambo ya guarda tu camino', t.x, p.y - 62, (170, 150, 120), 1.2, 8)
            return
        if any(e.alive and abs(e.x - p.x) < 320 for e in self.enemies):
            self.texts.add('hay enemigos cerca: no puedes anudar', t.x, p.y - 62, (150, 130, 110), 1.2, 8)
            return
        t.light()
        p.knots = min(MAX_KNOTS, p.knots + HEAL_KNOTS)
        from coca import COCA_MAX
        p.coca = COCA_MAX                          # el tambo llena la chuspa
        p.gain_kallpa(HEAL_KALLPA)
        self.checkpoint = {'x': t.x, 'wave': self.spawner.next,
                           'quipus': [i for i, q in enumerate(self.quipus) if q.taken],
                           'purified': self.purified, 'destroyed': self.destroyed,
                           'tambos': [i for i, tb in enumerate(self.tambos) if tb.lit]}
        self.sounds.play('bell')
        self.camera.add_shake(0.15)
        self.particles.burst(t.x + 14, GROUND - 28, GOLD, 22, 110, up=50)
        self.effects.play('coca', p.x, p.y, follow=p)
        self.events.append(('banner', 'Un nudo más: el camino queda guardado'))

    def apply_checkpoint(self, cp):
        """Vuelve al último tambo: sin las oleadas ya vencidas y con lo que ya recogiste."""
        p = self.player
        p.x = float(cp['x'] - 26)
        self.camera.x = max(0.0, min(self.width - 480, p.x - 480 * 0.4))
        self.spawner.next = cp['wave']
        for i in cp['quipus']:
            if i < len(self.quipus):
                self.quipus[i].taken = True
        self.quipus_found = len(cp['quipus'])
        self.purified, self.destroyed = cp['purified'], cp['destroyed']
        for i in cp['tambos']:
            if i < len(self.tambos):
                self.tambos[i].lit = True
                self.tambos[i].t_lit = 9.0
        self.hints = [h for h in self.hints if h[0] > p.x]
        self.checkpoint = cp

    def destroy_huaca(self, h):
        h.decide('destruida')
        self.fx.append(HuacaFx(h, 'destruida'))
        self.destroyed += 1
        self.sounds.play('kill')
        self.sounds.play('hit')
        self.particles.burst(h.x, h.y - 14, INK, 40, 190)
        self.effects.play('quiebre', h.x, h.y)
        self.particles.burst(h.x, h.y - 14, CARMINE, 24, 160)
        self.camera.add_shake(0.6)
        self.hitstop = 0.1
        self.texts.add('huaca destruida', h.x, h.y - 70, CARMINE_LIGHT, 2.4, 13)
        self.texts.add('la huaca se apaga para siempre', h.x, h.y - 54, (170, 120, 110), 2.4, 9)
        self.player.knots = min(MAX_KNOTS, self.player.knots + 15)

    def _take_quipu(self, q):
        q.taken = True
        self.quipus_found += 1
        self.sounds.play('quipu')
        self.particles.burst(q.x, q.y - 12, GOLD, 16, 90)
        self.events.append(('quipu', q.title, q.text, q.camino))

    def ally_damage(self, e, damage, direction, kind):
        """Daño de las voces aliadas: no les importa el escudo ni la armadura corroída."""
        if isinstance(e, FraileNegro):
            self.particles.burst(e.x, e.y - 30, (120, 60, 160), 6, 80)
            return
        if isinstance(e, Huaca) and e.kneeling:
            return
        if kind == 'maza' and isinstance(e, Soldier):
            e.shield_broken = 3.0                       # la maza rompe la guardia del rodelero
        soldier = isinstance(e, Soldier)              # los jefes no tienen esos estados: se quedarían trabados
        if kind == 'piedra' and soldier and e.state == 'aim':
            e.set_state('recover', 1.0)                 # la piedra interrumpe el disparo
        r = e.rect()
        self.particles.burst(r.centerx, r.centery, GOLD, 10, 120)
        if e.hurt(damage, direction):
            self._leave_corpse(e)
            self.kills += 1
        elif kind == 'maza' and e.alive and soldier:
            e.set_state('hurt', 1.5)                    # aturdido (solo soldados)

    def _hit_enemy(self, e):
        p = self.player
        dmg = 2 if p.combo == 3 else 1
        if isinstance(e, Huaca) and e.kneeling:
            self.destroy_huaca(e)
            return
        if isinstance(e, FraileNegro):                 # su escudo resiste, pero tu Kallpa crece
            p.gain_kallpa(7)
            e.hurt(0, p.face)
            self.particles.burst(e.x, e.y - 30, (120, 60, 160), 8, 90)
            self.sounds.play('parry')
            if self.t - getattr(self, '_shield_msg', -9) > 4:
                self._shield_msg = self.t
                self.texts.add('su escudo resiste: reúne las tres voces', p.x, p.y - 66, (190, 160, 220), 2.2, 9)
            return
        if isinstance(e, Soldier) and e.corroido and not self.spirit.active:
            r = e.rect()
            self.particles.burst(r.centerx, r.centery, GOLD, 6, 90)
            self.sounds.play('parry')
            p.gain_kallpa(4)
            if self.t - getattr(self, '_corr_msg', -9) > 4:
                self._corr_msg = self.t
                self.texts.add('oro maldito: hiérelo desde el Ukhu Pacha (Q)', e.x, e.y - e.h - 6, GOLD, 2.2, 9)
            return
        if isinstance(e, FalsoViracocha) and not e.vulnerable():
            self.particles.burst(e.rect().centerx, e.rect().centery, GOLD, 4, 60)
            self.sounds.play('parry')
            return
        if hasattr(e, 'blocks') and e.blocks(p):      # el rodelero para el golpe con su escudo
            r = e.rect()
            self.particles.burst(r.centerx + e.face * 8, r.centery, GOLD, 6, 90)
            self.sounds.play('parry')
            p.vx = -p.face * 120
            self.hitstop = 0.04
            return
        p.gain_kallpa(10 if dmg == 1 else 16)
        died = e.hurt(dmg, p.face)
        self.hitstop = 0.06 if dmg == 1 else 0.13          # el golpe fuerte congela más: se siente el peso
        self.camera.add_shake(0.15 if dmg == 1 else 0.32)
        r = e.rect()
        if dmg > 1 and p.attack > 0 and p.combo == 3 and not getattr(self, '_in_condor', False):  # destello crítico solo en el remate del combo
            self.effects.play('critico', e.x, e.y - 4, flip=p.face < 0, speed=1.4, duration=0.3)
        self._count_hit(e)
        if dmg == 1:
            self.effects.play('chispa', e.x, e.y, flip=p.face < 0, speed=1.5, duration=0.2)
        self.particles.burst(r.centerx, r.centery, CARMINE, 3 + dmg * 2, 110)
        self.sounds.play('hit')
        if died:
            self._leave_corpse(e)
            self.kills += 1
            self.sounds.play('kill')
            self.particles.burst(r.centerx, r.centery, INK, 12, 130)
            if isinstance(e, (Otorongo, Huaca)) or e.max_hp >= 5:    # vencer a un enemigo grande devuelve un nudo
                p.knots = min(MAX_KNOTS, p.knots + (30 if isinstance(e, Otorongo) else 15))
                self.texts.add('+ nudo', p.x, p.y - 34, GOLD, 1.2, 9)
            if isinstance(e, Otorongo):
                self.texts.add('el rumor se deshace', e.x, e.y - 40, GOLD, 2.0, 9)

    def _on_block(self, src):
        """Feedback de la guardia: bloqueo, parry (aturde al enemigo) o guardia rota."""
        p = self.player
        result, p.block_result = p.block_result, None
        if not result:
            return None
        bx, by = p.x + p.face * 16, p.y - 28
        if result == 'parry':
            self.sounds.play('parry')
            self.sounds.play('bell')
            self.particles.burst(bx, by, GOLD, 18, 160)
            self.effects.play('parry', bx, by + 40)
            self.texts.add('¡parry!', p.x, p.y - 62, GOLD, 0.9, 10)
            self.camera.add_shake(0.22)
            self.hitstop = 0.12
            p.gain_kallpa(12)
            if hasattr(src, 'stagger'):
                src.stagger(self)
        elif result == 'bloqueo':
            self.sounds.play('parry')
            self.particles.burst(bx, by, BONE, 8, 120)
            self.texts.add('¡bloqueado!', p.x, p.y - 58, BONE, 0.6, 8)
            self.camera.add_shake(0.1)
            self.hitstop = 0.05
        else:
            self.sounds.play('hurt')
            self.particles.burst(bx, by, CARMINE, 12, 130)
            self.texts.add('guardia rota', p.x, p.y - 58, CARMINE_LIGHT, 1.0, 9)
            self.camera.add_shake(0.3)
            self.hitstop = 0.08
        return result

    def _hit_player(self, src):
        hit = self.player.take_hit(src.damage, src.x)
        if self._on_block(src) == 'rotura':
            return
        if hit:
            self.chain = 0                          # te tocaron: el combo se corta
            self.sounds.play('hurt')
            self.camera.add_shake(0.35)
            self.hitstop = 0.08
            self.particles.burst(self.player.x, self.player.y - 14, CARMINE, 14, 120)

    def _hit_by_bullet(self, b):
        hit = self.player.take_hit(1, b.x)
        if self._on_block(b) == 'rotura':
            return
        if hit:
            self.chain = 0
            self.sounds.play('hurt')
            self.camera.add_shake(0.3)
            if getattr(b, 'kind', '') in ('rayo', 'onda'):    # el poder del Fraile te maldice un momento
                p = self.player
                self.effects.play('maldicion', p.x, p.y - 4, follow=p, speed=1.5, duration=1.5)

    def _inti_wave(self):
        """Golpe de Inti: onda dorada hacia adelante; atraviesa escudos."""
        p = self.player
        self.sounds.play('pututu')
        self.sounds.play('kill')
        self.camera.add_shake(0.5)
        self.hitstop = 0.12
        self.waves_fx.append([p.x, p.y - 26, p.face, 0.0])
        self.texts.add('¡Inti!', p.x, p.y - 64, GOLD, 1.2, 12)
        for e in self.enemies:
            dx = (e.x - p.x) * p.face
            if e.alive and -20 < dx < 170 and abs(e.y - p.y) < 80:
                if isinstance(e, (FalsoViracocha, FraileNegro)) and not e.vulnerable():
                    continue
                if isinstance(e, Huaca) and e.kneeling:
                    continue
                r = e.rect()
                self.particles.burst(r.centerx, r.centery, GOLD, 16, 140)
                if e.hurt(3, p.face):
                    self._leave_corpse(e)
                    self.kills += 1

    def _leave_corpse(self, e):
        sprites = getattr(e, 'sprites', None)
        if sprites is not None and sprites.available() and sprites.has('muerte'):
            self.corpses.append([e, 3.0])

    def _parry(self, b):
        self.player.gain_kallpa(6)
        self.sounds.play('parry')
        self.particles.burst(b.x, b.y, GOLD, 10, 110)
        self.effects.play('parry', b.x, b.y + 40, speed=1.3)

    def _draw_shade(self, surface, e):
        sx, sy = self.camera.to_screen(e.x, e.y)
        if getattr(e, 'sprites', None) and e.sprites.available():
            pose = e.pose() if hasattr(e, 'pose') else 'quieto'
            e.sprites.draw(surface, pose, sx, sy, getattr(e, 'face', 1), alpha=115, tint=None,
                           scale=getattr(e, 'sprite_scale', 1.0), shade=True)

    def cleared(self):
        return self.spawner.done(self)

    def at_exit(self):
        return self.door.touching(self.player)

    # ---------- dibujo ----------
    def draw(self, surface):
        self.background.draw(surface, self.camera, self.t)
        self.ambience.draw(surface, self.t, front=False)
        if isinstance(self.boss, FraileNegro):
            self.boss.draw_chains(surface, self.camera, self.spirit, self.t)
        self.door.draw(surface, self.camera, self.t)
        for pl in self.platforms:
            pl.draw(surface, self.camera, self.spirit, self.t)
        for b in self.barriers:
            b.draw(surface, self.camera, self.spirit, self.t)
        self._draw_shadows(surface)            # sombras de contacto: todos pisan el suelo
        for tb in self.tambos:
            tb.draw(surface, self.camera, self.t)
        for i, (fx_x, kind) in enumerate(self.fires):
            EffectManager.draw_loop(surface, self.camera, kind, fx_x, GROUND, self.t + i * 0.7)
        if self.cage:
            self.cage.draw(surface, self.camera, self.t)
        self.effects.draw(surface, self.camera, 'back')
        target = surface
        if self.silhouette:                    # los cuerpos se dibujan aparte y después se vuelven siluetas
            surface = _body_layer()
        for e, left in self.corpses:
            sx, sy = self.camera.to_screen(e.x, e.y)
            if getattr(e, 'corroido', False):
                self._draw_burning(surface, e, sx, sy, left)
                continue
            e.sprites.draw(surface, 'muerte', sx, sy, e.face, alpha=int(255 * min(1.0, left / 1.0)))
        shades = [e for e in self.enemies if self.is_shade(e)]
        for e in self.enemies:
            if e not in shades:
                e.draw(surface, self.camera, self.t)
        if self.silhouette:
            surface = target
        for f in self.fx:
            f.draw(surface, self.camera, self.t)
        for x, y, face, t in self.waves_fx:
            if _inti_imgs():
                self._draw_inti(surface, x, y, face, t)
                continue
            sx, sy = self.camera.to_screen(x + face * t * 340, y)
            k = 1 - t / 0.5
            for i in range(3):
                pygame.draw.arc(surface, GOLD if i else BONE, (sx - 30 - i * 6, sy - 34 - i * 6, 60 + i * 12, 68 + i * 12),
                                -1.2 if face > 0 else 1.94, 1.2 if face > 0 else 4.34, max(1, int(4 * k)))
        for leaf in self.pickups:
            leaf.draw(surface, self.camera, self.t)
        if self.silhouette:
            body = _body_layer(clear=False)
            self.player.draw(body, self.camera, self.t)
            self.allies.draw(body, self.camera, self.t)
            _blit_silhouette(surface, body)
        else:
            self.player.draw(surface, self.camera, self.t)
            self.allies.draw(surface, self.camera, self.t)
        self.bullets.draw(surface, self.camera)
        self.particles.draw(surface, self.camera)
        self.effects.draw(surface, self.camera, 'front')
        self.ambience.draw(surface, self.t, front=True)
        for e in self.enemies:           # estrellas sobre el enemigo aturdido: listo para la penitencia
            if isinstance(e, Soldier) and e.alive and not self.is_shade(e) and e.executable(self):
                EffectManager.draw_loop(surface, self.camera, 'aturdido', e.x, e.y - e.h + 4, self.t)
        self.spirit.apply(surface)
        for q in self.quipus:            # con sus colores aun en el Ukhu Pacha: se ven como tesoro
            q.draw(surface, self.camera, self.spirit, self.t)
        for e in shades:                 # sombras grises, fuera del dorado del Ukhu Pacha
            self._draw_shade(surface, e)
        if self.spirit.active:           # los que sí puedes herir brillan dorados
            for e in self.enemies:
                if e.alive and e not in shades and isinstance(e, Soldier):
                    sx, sy = self.camera.to_screen(e.x, e.y)
                    for i in range(3):
                        a = self.t * 2.4 + i * 2.1 + e.x * 0.01
                        ox, oy = int(math.cos(a) * 11), int(math.sin(a * 1.3) * 16) - e.h // 2
                        pygame.draw.circle(surface, GOLD, (sx + ox, sy + oy), 1)
        tb = self.nearby_tambo()
        if tb and not tb.lit and not self.kneeling_huaca():
            sx, sy = self.camera.to_screen(tb.x, GROUND - 56)
            fonts.text(surface, '[E] anudar el quipu del tambo', BONE, 10, (sx, sy), 'midbottom')
        target = self.execution_target()
        if target and not self.kneeling_huaca():
            sx, sy = self.camera.to_screen(target.x, target.y - target.h - 12)
            fonts.text(surface, '[E] penitencia', GOLD, 10, (sx, sy + int(math.sin(self.t * 6) * 1.5)), 'midbottom')
        for e in self.enemies:                     # huacas vencidas: esperan tu decisión
            if isinstance(e, Huaca) and e.kneeling and e.alive:
                self._draw_huaca_choice(surface, e, e is self.kneeling_huaca())
        self.texts.draw(surface, self.camera)


    def _maybe_drop_coca(self, e):
        from chasqui import Chasqui
        import difficulty
        if not isinstance(e, (Soldier, Chasqui)) or e is self.boss or e.max_hp >= 10:
            return
        if getattr(e, 'coca_sure', False) or random.random() < difficulty.get('coca_drop'):
            from coca import CocaLeaf
            self.pickups.append(CocaLeaf(e.x, e.y - 20))

    def _take_coca(self, leaf):
        from coca import COCA_MAX, FULL_HEAL
        p = self.player
        self.sounds.play('text')
        self.particles.burst(leaf.x, leaf.y - 8, (120, 170, 80), 10, 70)
        if p.coca < COCA_MAX:
            p.coca += 1
            self.texts.add('+1 coca', leaf.x, leaf.y - 24, (140, 200, 100), 1.0, 9)
        else:
            p.knots = min(MAX_KNOTS, p.knots + FULL_HEAL)
            self.texts.add('+ vida', leaf.x, leaf.y - 24, (140, 200, 100), 1.0, 9)

    def _draw_inti(self, surface, x, y, face, t):
        """Golpe de Inti: el sol inca aparece detrás de Inkarry y dispara una ola de luz."""
        imgs = _inti_imgs()
        sx, sy = self.camera.to_screen(x - face * 8, y - 8)

        def put(name, cx, cy, alpha=255, ax=None):
            img = imgs[name]
            if face < 0:
                img = pygame.transform.flip(img, True, False)
            if alpha < 255:
                img = img.copy()
                img.set_alpha(alpha)
            w, h = img.get_size()
            left = cx - (w // 2 if ax is None else (ax if face > 0 else w - ax))
            surface.blit(img, (int(left), int(cy - h // 2)))

        if t < 0.08:
            put('chispa', sx, sy)
        elif t < 0.2:
            put('sol1', sx, sy)
        elif t < 0.36:
            put('sol2', sx, sy)
        elif t < 0.5:
            put('dispara', sx, sy, ax=27)
        else:
            put('sol_apagado', sx, sy, int(255 * max(0.0, 1 - (t - 0.5) / (INTI_TIME - 0.5))))
        if t > 0.42:                                   # la ola de luz viaja hacia adelante
            k = t - 0.42
            wx = sx + face * (34 + k * 330)
            put('ola', wx, sy, int(255 * max(0.0, min(1.0, (INTI_TIME - t) / 0.2))))

    def _draw_huaca_choice(self, surface, h, near):
        """Momento de decidir: la huaca brilla entre carmesí y dorado, el resto se oscurece y
        aparecen las dos opciones (destruir o purificar)."""
        from tambo import soft_glow
        sx, sy = self.camera.to_screen(h.x, h.y)
        pulse = 0.5 + 0.5 * math.sin(self.t * 3)
        soft_glow(surface, sx, sy - 22, 44, 38, (150, 40, 40), 0.55 + 0.3 * (1 - pulse))
        soft_glow(surface, sx, sy - 22, 34, 30, (160, 120, 40), 0.35 + 0.4 * pulse)
        if not near:
            bob = int(math.sin(self.t * 4) * 2)
            fonts.text(surface, '¿?', GOLD, 14, (sx, sy - 52 + bob), 'midbottom')
            return
        surface.blit(_vignette(sx, sy - 22), (0, 0))
        p = self.player
        can = p.kallpa >= Huaca.PURIFY_COST
        top = sy - 100
        # una franja de penumbra (sin marco) para que se lea sobre cualquier fondo
        band = _choice_band()
        surface.blit(band, (sx - band.get_width() // 2, top - 14))
        # título con un filete gótico: línea fina, rombo al centro
        fonts.text(surface, '¿Qué harás con la huaca?', BONE, 11, (sx, top), 'midbottom')
        for d in (-1, 1):
            pygame.draw.line(surface, (120, 96, 60), (sx + d * 8, top + 4), (sx + d * 84, top + 4), 1)
            surface.set_at((sx + d * 86, top + 4), (120, 96, 60))
        pygame.draw.polygon(surface, GOLD, [(sx, top + 1), (sx + 3, top + 4), (sx, top + 7), (sx - 3, top + 4)])
        pygame.draw.line(surface, (90, 70, 50), (sx, top + 12), (sx, top + 34), 1)     # el fiel de la balanza
        options = (('J', 'Destruir', '+15 de vida', CARMINE_LIGHT, (150, 30, 36), True, -1),
                   ('E', 'Purificar', f'-{Huaca.PURIFY_COST} de Kallpa' if can else 'te falta Kallpa', GOLD,
                    (170, 120, 40), can, 1))
        for key, title, sub, col, glow, ok, side in options:
            cx, cy = sx + side * 50, top + 22
            pulse = 0.5 + 0.5 * math.sin(self.t * 4 + side)
            dim = (96, 86, 82)
            c = col if ok else dim
            ex = cx - 34                            # emblema a la izquierda del texto
            if ok:
                soft_glow(surface, ex, cy, 14, 14, glow, 0.35 + 0.3 * pulse)
            if side < 0:                            # piedra partida
                pts = [(ex - 6, cy - 4), (ex + 1, cy - 7), (ex + 6, cy - 2), (ex + 3, cy + 6), (ex - 5, cy + 5)]
                pygame.draw.polygon(surface, (40, 30, 34), pts)
                pygame.draw.polygon(surface, c, pts, 1)
                pygame.draw.lines(surface, c, False, [(ex, cy - 7), (ex - 1, cy - 2), (ex + 2, cy + 1), (ex, cy + 6)], 1)
            else:                                   # el sol que limpia
                for k in range(8):
                    ang = k * math.pi / 4 + self.t * 0.8
                    r2 = 8 if k % 2 else 6
                    pygame.draw.line(surface, c, (ex + math.cos(ang) * 4, cy + math.sin(ang) * 4),
                                     (ex + math.cos(ang) * r2, cy + math.sin(ang) * r2), 1)
                pygame.draw.circle(surface, (60, 40, 16), (ex, cy), 3)
                pygame.draw.circle(surface, c, (ex, cy), 3, 1)
            cap = pygame.Rect(0, 0, 11, 11)
            cap.midleft = (cx - 22, cy - 5)
            pygame.draw.rect(surface, (14, 9, 10), cap)
            pygame.draw.rect(surface, c, cap, 1)
            if ok and int(self.t * 2.5) % 2:
                pygame.draw.rect(surface, c, cap.inflate(2, 2), 1)
            fonts.text(surface, key, c, 9, (cap.centerx, cap.centery + 1), 'center')
            fonts.text(surface, title, c, 11, (cap.right + 4, cy - 5), 'midleft')
            fonts.text(surface, sub, BONE if ok else dim, 8, (cx - 22, cy + 7), 'midleft')

    # ---------- sombras: que nada parezca flotar ----------
    def _draw_shadows(self, surface):
        def put(x, y, w, k=1.0):
            if k <= 0.05:
                return
            sx, sy = self.camera.to_screen(x, y)
            img = _shadow_img(int(w))
            if k < 1:
                img = img.copy()
                img.set_alpha(int(255 * k))
            surface.blit(img, (sx - img.get_width() // 2, sy - img.get_height() // 2 - 1))
        for tb in self.tambos:
            put(tb.x + 4, GROUND, 96)
        for e, _ in self.corpses:
            put(e.x, e.y, e.w * 1.6, 0.7)
        for e in self.enemies:
            if not e.alive:
                continue
            if getattr(e, 'on_ground', True) or e.y >= GROUND - 1:
                put(e.x, e.y, max(18, e.w * 1.4))
            else:                                  # en el aire: la sombra se queda en el suelo y se achica
                k = max(0.0, 1 - (GROUND - e.y) / 140)
                put(e.x, GROUND, max(14, e.w * 1.4) * (0.5 + 0.5 * k), k)
        p = self.player
        if p.alive:
            if p.on_ground:
                put(p.x, p.y, 26)
            else:
                k = max(0.0, 1 - (GROUND - p.y) / 120)
                put(p.x, GROUND, 26 * (0.5 + 0.5 * k), k)

    # ---------- momentos dramáticos (pixelfx) ----------
    def _dramatic_entrances(self):
        """Los soldados corrompidos salen de un portal de sombra; las huacas vencidas muestran su maldición."""
        for e in self.enemies:
            if getattr(e, 'fx_seen', False):
                continue
            e.fx_seen = True
            if getattr(e, 'corroido', False):
                self.effects.play('portal_sombra', e.x, e.y, speed=1.6, layer='back')
        for e in self.enemies:
            if isinstance(e, Huaca) and e.kneeling and not getattr(e, 'curse_seen', False):
                e.curse_seen = True
                self.effects.play('maldicion', e.x, e.y - 6, speed=1.3, duration=1.9)

    def _boss_freed(self):
        """Cae el jefe de la zona: baja un pilar de luz donde estaba (el general queda libre)."""
        self.boss_light = True
        b = self.boss
        if isinstance(b, FraileNegro):
            return                           # en el Ukhu Pacha la luz la da la jaula al romperse
        self.effects.play('rayo_jefe', b.x, GROUND)        # el rayo de Flow que se lo lleva
        self.sounds.play('bell')

    def _draw_burning(self, surface, e, sx, sy, left):
        """Muerte de un soldado corrompido: el cuerpo se quema de los pies a la cabeza en fuego morado."""
        k = min(1.0, max(0.0, (3.0 - left) / 1.4))        # 0 → 1 mientras se consume
        img, (x, y) = e.sprites.placed('muerte', sx, sy, e.face)
        h = img.get_height()
        line = int(h * (1 - k))                            # lo que queda por quemar, de arriba hacia abajo
        if line > 0:
            surface.blit(img, (x, y), (0, 0, img.get_width(), line))
            for px in range(0, img.get_width(), 2):        # la brasa del borde que sube
                if img.get_at((px, max(0, line - 1))).a > 0:
                    surface.set_at((x + px, y + line - 1), (255, 150, 220) if (px + int(self.t * 20)) % 4 else (255, 240, 255))
        if k < 1.0:
            EffectManager.draw_loop(surface, self.camera, 'fuego_sombra', e.x, e.y, self.t)   # el fuego nace del suelo

    # ---------- combos: cada golpe con su cuerpo ----------
    def _act_move(self, move):
        """El trazo del golpe (pixelfx), según el movimiento y el número del combo."""
        p = self.player
        flip = p.face < 0
        if move == 'latigazo' and p.crouch <= 0:
            # solo el trazo: se corta antes de que salgan las chispas que se quedan flotando
            if p.combo == 1:
                self.effects.play('tajo1', p.x, p.y, flip=flip, speed=1.4, duration=0.16, follow=p)
            elif p.combo == 2:
                self.effects.play('tajo2', p.x, p.y, flip=flip, speed=1.3, duration=0.2, follow=p)
            else:                                   # el tercero baja con todo: el corte pesado
                self.effects.play('tajo3', p.x, p.y, flip=flip, speed=1.5, start=0.3, duration=0.22, follow=p)
        elif move == 'embestida':
            self.sounds.play('dash')
            self.effects.play('tajo2', p.x, p.y, flip=flip, speed=1.6, duration=0.18, follow=p)
            self._name_move('¡embestida!')
        elif move == 'condor':
            self._name_move('¡golpe de cóndor!')

    def _name_move(self, name):
        """El nombre de una técnica sale solo la primera vez que la haces en el nivel."""
        told = self.__dict__.setdefault('_told', set())
        if name not in told:
            told.add(name)
            p = self.player
            self.texts.add(name, p.x, p.y - 62, GOLD, 0.8, 9)

    def _condor_land(self):
        """Golpe de cóndor: al tocar el suelo, una onda que golpea a todos los que están cerca."""
        p = self.player
        self.effects.play('condor', p.x, p.y, speed=1.4, duration=0.6)
        self.particles.burst(p.x, p.y - 2, (150, 128, 100), 10, 140, up=30)
        self.camera.add_shake(0.55)
        self.hitstop = 0.12
        self.sounds.play('hit')
        self.sounds.play('tinya')
        face = p.face
        self._in_condor = True
        for e in list(self.enemies):
            if not e.alive or self.is_shade(e) or id(e) in p.hit_ids:
                continue
            if abs(e.x - p.x) < 72 and abs(e.y - p.y) < 30:
                p.hit_ids.add(id(e))
                p.face = 1 if e.x >= p.x else -1
                p.combo = 3
                self._hit_enemy(e)
        self._in_condor = False
        p.face = face

    def _count_hit(self, e):
        """Contador de golpes seguidos: al 5.º y al 8.º aparece en dorado sobre Inkarry."""
        p = self.player
        self.chain += 1
        self.chain_t = 1.6
        if self.chain in (5, 8):                    # solo los hitos: contar cada golpe llenaba la pantalla
            word = {5: 'golpes ¡bien!', 8: 'golpes ¡furia de Inti!'}[self.chain]
            self.texts.add(f'{self.chain} {word}', p.x, p.y - 74, GOLD if self.chain < 8 else CARMINE_LIGHT, 0.9, 10)
            p.gain_kallpa(8)

    def _draw_exit(self, surface):
        sx, sy = self.camera.to_screen(self.width - 20, GROUND)
        pygame.draw.polygon(surface, INK, [(sx - 12, sy), (sx + 12, sy), (sx + 8, sy - 40), (sx - 8, sy - 40)])
        pygame.draw.polygon(surface, GOLD, [(sx - 12, sy), (sx + 12, sy), (sx + 8, sy - 40), (sx - 8, sy - 40)], 1)
        if int(self.t * 3) % 2:
            pygame.draw.polygon(surface, GOLD, [(sx - 30, sy - 20), (sx - 24, sy - 24), (sx - 24, sy - 16)])


_VIGNETTE = {}
_BODY = []


def _body_layer(clear=True):
    """Capa transparente donde se dibujan los cuerpos de la zona en silueta."""
    from config import LOW_W, LOW_H
    if not _BODY:
        _BODY.append(pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA))
    if clear:
        _BODY[0].fill((0, 0, 0, 0))
    return _BODY[0]


def _blit_silhouette(surface, body):
    """Pinta los cuerpos como siluetas negras, con un filo de luz del atardecer en el borde."""
    rim = body.copy()
    rim.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGB_MULT)
    rim.fill((230, 120, 60, 0), special_flags=pygame.BLEND_RGB_ADD)
    surface.blit(rim, (-1, 0))                 # el sol, a la izquierda, recorta un borde naranja
    dark = body.copy()
    dark.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGB_MULT)
    dark.fill((10, 6, 12, 0), special_flags=pygame.BLEND_RGB_ADD)
    surface.blit(dark, (0, 0))
_SHADOWS = {}


def _shadow_img(w):
    """Una sombra ovalada y suave (más oscura al centro) de w píxeles de ancho."""
    w = max(8, w - w % 2)
    if w not in _SHADOWS:
        h = max(4, w // 5)
        img = pygame.Surface((w, h), pygame.SRCALPHA)
        for k, a in ((1.0, 70), (0.75, 100), (0.5, 130)):
            rw, rh = int(w * k), max(2, int(h * k))
            pygame.draw.ellipse(img, (6, 3, 6, a), ((w - rw) // 2, (h - rh) // 2, rw, rh))
        _SHADOWS[w] = img
    return _SHADOWS[w]
_BAND = []


def _choice_band():
    """Franja oscura que se desvanece en los bordes: el fondo de la elección de la huaca."""
    if not _BAND:
        w, h = 230, 52
        band = pygame.Surface((w, h), pygame.SRCALPHA)
        for x in range(w):
            k = min(1.0, min(x, w - 1 - x) / 40)
            for y in range(h):
                ky = min(1.0, min(y, h - 1 - y) / 10)
                band.set_at((x, y), (8, 5, 7, int(190 * k * ky)))
        _BAND.append(band)
    return _BAND[0]


def _vignette(cx, cy):
    """Oscurece la pantalla salvo un círculo suave alrededor de (cx, cy)."""
    key = (int(cx) // 4, int(cy) // 4)
    v = _VIGNETTE.get(key)
    if v is None:
        if len(_VIGNETTE) > 64:
            _VIGNETTE.clear()
        from config import LOW_W, LOW_H
        v = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
        v.fill((6, 4, 6, 120))
        for r, a in ((90, 90), (74, 60), (60, 30), (48, 0)):
            pygame.draw.circle(v, (6, 4, 6, a), (int(cx), int(cy)), r)
        _VIGNETTE[key] = v
    return v


INTI_TIME = 0.95
IMG_DIR_SPRITES = os.path.join(IMG_DIR, 'sprites')
_INTI = None


def _inti_imgs():
    """Dibujos del Golpe de Inti (Flow); vacío si faltan y se usan los arcos de respaldo."""
    global _INTI
    if _INTI is None:
        _INTI = {}
        names = ('chispa', 'sol1', 'sol2', 'dispara', 'ola', 'sol_apagado')
        if pygame.display.get_surface() is not None:
            try:
                _INTI = {n: pygame.image.load(sprite_path(f'inti_{n}.png')).convert_alpha() for n in names}
            except (pygame.error, FileNotFoundError):
                _INTI = {}
    return _INTI
