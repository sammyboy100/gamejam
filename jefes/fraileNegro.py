"""Jefe final: EL FRAILE NEGRO, el extirpador de idolatrías.
Drena la cabeza de Inkarrí, sellada con tres cadenas. Un escudo oscuro lo protege de los golpes normales
(que igual llenan la Kallpa). Solo el Rugido del Otorongo, las tres voces juntas, rompe una cadena
y le arranca un tercio de vida. Ataques: onda a ras de suelo (saltar), rayo a la altura del pecho
(agacharse, esquivar o cruzar al Ukhu Pacha) e invocar guardias."""
import math
import random
import pygame
from enemy import Enemy
from spriteSheet import SpriteSheet
from alabardero import Alabardero
from tambo import soft_glow
from config import IMG_DIR, GROUND, BONE, CARMINE, CARMINE_LIGHT, GOLD, INK
from config import sprite_path

ROBE = (22, 16, 20)
ROBE_EDGE = (60, 44, 48)
SKIN = (150, 150, 158)
PHASE_COLORS = [(120, 60, 160), (190, 30, 50), (226, 178, 70)]     # morada, roja, dorada
CHAIN_X = (96, 162, 228)           # dónde cuelgan las tres cadenas (en pantalla)
HEAD = (165, 96)
BITES = ((134, 84), (171, 64), (206, 86))   # dónde muerde cada grillete la corona (izq, arriba, der)                   # la frente de la cabeza del Inca en el fondo del Ukhu Pacha

_CHAIN = None


def _chain_imgs():
    """Piezas de la cadena maldita (sprites/cadena_*.png)."""
    global _CHAIN
    if _CHAIN is None:
        _CHAIN = {}
        import os
        names = ('eslabon_a', 'eslabon_b', 'eslabon_lado', 'argolla', 'grillete', 'grillete_b',
                 'rompe1', 'rompe2', 'rompe3', 'rompe4')
        try:
            for n in names:
                img = pygame.image.load(sprite_path('cadena_%s.png' % n)).convert_alpha()
                if n.startswith('grillete'):
                    img = pygame.transform.scale(img, (16, 17))
                _CHAIN[n] = img
        except (pygame.error, FileNotFoundError):
            _CHAIN = {}
    return _CHAIN


class FraileNegro(Enemy):
    max_hp = 300
    w, h = 26, 58
    damage = 1
    name = 'El Fraile Negro'
    whispers = ['Arrodíllate, idólatra.', 'Tu dios está muerto.', 'Quiero lo que hace volver a un rey.']

    def __init__(self, x, y=GROUND):
        super().__init__(x, y)
        self.chains = 3
        self.breaks = {}               # cadena -> momento en que se rompió (para la animación)
        self._rot = {}
        self._t = 0.0
        self.home_x = x
        self.set_state('intro', 2.6)
        self.cycle = 0
        self.stagger = 0.0
        self.drain = 0.0
        self.dying = 0.0
        self.talk = 2.0
        self.cast = None           # (pose, tiempo): la pose del ataque se queda un instante
        self.sprites = SpriteSheet('fraile')

    def phase(self):
        return 3 - self.chains          # 0, 1, 2

    def vulnerable(self):
        return False                    # los golpes normales nunca lo dañan

    def hurt(self, damage, direction):
        self.flash = 0.06
        return False

    def on_roar(self, world):
        """Un rugido del Otorongo rompe una cadena."""
        if self.chains <= 0 or self.dying:
            return
        self.chains -= 1
        self.breaks[2 - self.chains] = self._t
        self.hp = int(self.max_hp * self.chains / 3)
        self.flash = 0.4
        self.stagger = 1.2
        self.set_state('stagger', 1.2)
        cx = CHAIN_X[2 - self.chains] + world.camera.x
        for k in range(6):
            world.particles.burst(cx, 20 + k * 14, (200, 40, 60), 6, 90)
        world.sounds.play('kill')
        world.camera.add_shake(0.6)
        if self.chains == 0:
            self.dying = 2.4
            self.set_state('dying', 2.4)
            world.texts.add('¡Esto no termina aquí!', self.x, self.y - 80, CARMINE_LIGHT, 2.4, 12)
            world.sounds.play('roar')
        else:
            names = ['', 'Una cadena se rompe. Quedan dos.', 'Otra cadena cae. Queda una.']
            world.texts.add(names[3 - self.chains], world.player.x, world.player.y - 74, GOLD, 2.0, 10)

    def update(self, dt, player, world):
        self.timer -= dt
        if self.cast:
            self.cast = (self.cast[0], self.cast[1] - dt) if self.cast[1] > dt else None
        self.flash -= dt
        self.talk -= dt
        self.drain += dt
        s = self.state
        speed = 1 + 0.3 * self.phase()
        if s == 'dying':
            self.dying -= dt
            if self.dying <= 0:
                self.alive = False
                world.particles.burst(self.x, self.y - 30, INK, 40, 180)
                world.particles.burst(self.x, self.y - 30, CARMINE, 20, 140)
            return
        if s == 'intro':
            if not getattr(self, 'drain_fx', False):    # al entrar, roba las almas de la cabeza del Inca
                self.drain_fx = True
                world.effects.play('robo_almas', self.x, self.y - 20, flip=world.width * 0.25 < self.x,
                                   duration=2.6, layer='back')
            if self.timer <= 0:
                self.set_state('idle', 1.4)
            return
        if s == 'stagger':
            if self.timer <= 0:
                self.set_state('idle', 1.0)
            return
        # flota cerca del jugador sin pegarse a él
        dx = player.x - self.x
        self.face = 1 if dx > 0 else -1
        goal = player.x - self.face * 110
        goal = max(60, min(world.width - 60, goal))
        self.x += (goal - self.x) * min(1.0, dt * 0.8)
        if s == 'idle':
            if self.timer <= 0:
                self.cycle += 1
                options = ['wave', 'wave', 'summon']
                if self.phase() >= 1:
                    options += ['beam', 'beam']
                guards = sum(1 for e in world.enemies if isinstance(e, Alabardero) and e.alive)
                choice = random.choice(options)
                if choice == 'summon' and guards >= 2:
                    choice = 'wave'
                self.set_state(choice + '_wind', 0.8 / speed)
                if choice == 'beam':                  # el sello maldito avisa el rayo
                    world.effects.play('sello', self.x + self.face * 30, GROUND - 8, speed=4.0, flip=self.face < 0)
                world.sounds.play('tinya')
        elif s == 'wave_wind':
            if self.timer <= 0:
                # onda a ras de suelo: hay que saltarla
                for d in ((-1, 1) if self.phase() >= 2 else (self.face,)):
                    world.bullets.shoot_high(self.x + d * 16, d, 150 + 20 * self.phase(), y=GROUND - 6, kind='onda')
                world.sounds.play('throw')
                self.cast = ('onda', 0.4)
                self.set_state('idle', 1.3 / speed)
        elif s == 'beam_wind':
            if self.timer <= 0:
                # rayo a la altura del pecho: agacharse, esquivar o cruzar al Ukhu Pacha
                world.bullets.shoot_high(self.x + self.face * 20, self.face, 230, y=GROUND - 46, kind='rayo')
                world.sounds.play('hit')
                self.cast = ('rayo', 0.4)
                self.set_state('idle', 1.2 / speed)
        elif s == 'summon_wind':
            if self.timer <= 0:
                for side in (-1, 1):
                    x = max(40, min(world.width - 40, player.x + side * 140))
                    guard = Alabardero(x)
                    guard.max_hp = guard.hp = 3
                    world.enemies.append(guard)
                    guard.alert(world, shout=False)
                    world.particles.burst(x, GROUND - 20, CARMINE, 14, 100)
                    world.effects.play('manos', x, GROUND, speed=1.5, layer='back')
                world.sounds.play('pututu')
                self.cast = ('invocar', 0.5)
                self.set_state('idle', 1.6)

    def attack_box(self):
        return None

    def rect(self):
        return pygame.Rect(int(self.x - self.w / 2), int(self.y - self.h), self.w, self.h)

    # ------------------------------------------------------------------ dibujo
    def draw_chains(self, surface, camera, spirit, t):
        """Las tres cadenas que sellan la cabeza del Inca: eslabones de hierro maldito
        que bajan del techo y muerden la corona con un grillete. Al romperse, estallan."""
        imgs = _chain_imgs()
        if not imgs:
            return self._draw_chains_simple(surface, camera, spirit, t)
        bright = spirit.active
        now = self._t = t
        for i, cx in enumerate(CHAIN_X):
            top, end = (cx, -6), BITES[i]
            broken = i < 3 - self.chains
            if broken:
                born = self.breaks.get(i)
                if born is None:
                    continue
                age = now - born
                if age > 1.2:
                    continue
                self._draw_chain(surface, imgs, top, end, i, t, bright, fall=age)
                mx, my = (top[0] + end[0]) / 2, (top[1] + end[1]) / 2
                k = int(age / 0.1)
                if k < 4:
                    img = imgs['rompe%d' % (k + 1)]
                    surface.blit(img, (int(mx) - img.get_width() // 2, int(my) - img.get_height() // 2))
                    if k < 2:
                        soft_glow(surface, int(mx), int(my), 26, 26, (220, 150, 40), 1 - age * 4)
                continue
            self._draw_chain(surface, imgs, top, end, i, t, bright)
        if self.state not in ('dying', 'intro') and self.chains > 0:
            self._draw_drain(surface, camera, t)

    def _draw_chain(self, surface, imgs, top, end, i, t, bright, fall=None):
        dx, dy = end[0] - top[0], end[1] - top[1]
        length = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dx, dy))
        key = (i, round(ang))
        rot = self._rot.get(key)
        if rot is None:
            rot = [pygame.transform.rotate(imgs[n], ang) for n in ('eslabon_a', 'eslabon_lado', 'eslabon_b', 'eslabon_lado')]
            self._rot[key] = rot
        n = max(4, int(length / 9))
        alpha = 255 if fall is None else max(0, int(255 * (1 - fall / 1.2)))
        if bright and fall is None:            # en el Ukhu Pacha la maldición se ve: brillan rojo-violeta
            for k in range(1, 4):
                f = k / 4
                soft_glow(surface, int(top[0] + dx * f), int(top[1] + dy * f), 18, 18, (120, 20, 70), 0.6)
        for k in range(n):
            f = (k + 0.5) / n
            sway = math.sin(t * 1.6 + i * 2 + f * 3) * 2.5 * math.sin(math.pi * f)
            x = top[0] + dx * f + sway
            y = top[1] + dy * f
            if fall is not None:               # los pedazos caen y se apagan
                side = -1 if f < 0.5 else 1
                x += side * fall * 30 * (abs(f - 0.5) + 0.3)
                y += 240 * fall * fall * (0.6 + f)
            img = rot[k % 4]
            if alpha < 255:
                img = img.copy()
                img.set_alpha(alpha)
            surface.blit(img, (int(x) - img.get_width() // 2, int(y) - img.get_height() // 2))
        if fall is None:
            ring = imgs['argolla']
            surface.blit(ring, (top[0] - ring.get_width() // 2, 0))
            clamp = imgs['grillete' if i != 1 else 'grillete_b']
            surface.blit(clamp, (end[0] - clamp.get_width() // 2, end[1] - clamp.get_height() // 2))
            if bright:
                pulse = 0.5 + 0.3 * math.sin(t * 4 + i)
                soft_glow(surface, end[0], end[1], 20, 16, (160, 30, 60), pulse)

    def _draw_drain(self, surface, camera, t):
        """El Fraile se alimenta de la cabeza: chispas de alma que viajan hacia él."""
        sx, sy = camera.to_screen(self.x, self.y - 40)
        for k in range(3):                     # una corriente por cada cadena que sigue en pie
            if k < 3 - self.chains:
                continue
            hx, hy = BITES[k]
            for j in range(7):
                f = (t * 0.45 + j / 7 + k * 0.11) % 1.0
                bow = math.sin(math.pi * f) * (28 + k * 10)
                x = hx + (sx - hx) * f
                y = hy + (sy - hy) * f - bow + math.sin(t * 6 + j + k) * 2
                col = (int(200 - 80 * f), 30, int(60 + 90 * f))     # del rojo de la cabeza al violeta del Fraile
                soft_glow(surface, int(x), int(y), 7, 7, col, 0.9)
                surface.set_at((int(x), int(y)), (255, 190, 200))

    def _draw_chains_simple(self, surface, camera, spirit, t):
        bright = spirit.active
        for i, cx in enumerate(CHAIN_X):
            if i < 3 - self.chains:
                continue
            x0, y0 = cx, 0
            x1, y1 = HEAD
            for k in range(14):
                f = k / 14
                x = x0 + (x1 - x0) * f + math.sin(t * 2 + i + f * 4) * 2
                y = y0 + (y1 - y0) * f
                col = CARMINE_LIGHT if bright else (120, 104, 112)
                pygame.draw.ellipse(surface, INK, (int(x) - 4, int(y) - 5, 8, 10), 1)
                pygame.draw.ellipse(surface, col, (int(x) - 3, int(y) - 4, 6, 8), 2 if k % 2 else 1)

    def pose(self):
        s = self.state
        if s == 'dying' or not self.alive:
            return 'muerte'
        if s == 'stagger':
            return 'aturdido'
        if s == 'intro':
            return 'drenar'
        if s.endswith('_wind'):
            # al principio de la carga se ve quieto; al final, ya en la pose del ataque
            if self.timer > 0.35:
                return 'invocar' if s == 'summon_wind' else 'quieto'
            return {'wave_wind': 'onda', 'beam_wind': 'rayo', 'summon_wind': 'invocar'}[s]
        if self.cast:
            return self.cast[0]
        return 'quieto'

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, self.y)
        f = self.face
        if self.state != 'dying':                 # arde sobre fuego de sombra
            from effectSheet import EffectSheet
            EffectSheet.get('fuego_sombra').draw_screen(surface, sx, sy + 2, t, alpha=200)
        if self.sprites.available():
            alpha = 255
            if self.state == 'dying':
                alpha = int(255 * max(0.0, min(1.0, self.dying / 1.2)))
            tint = (120, 110, 130) if self.flash > 0 else None
            self.sprites.draw(surface, self.pose(), sx, sy, 1 if f > 0 else -1, alpha=alpha, tint=tint)
            top = sy - 70
            if self.state.endswith('_wind'):
                k = 1 - max(0.0, self.timer) / 0.8
                col = PHASE_COLORS[min(2, self.phase())]
                pygame.draw.circle(surface, col, (sx + f * 16, top + 30), int(4 + 8 * k), 1)
            if self.flash > 0.02 and self.state != 'dying':     # escudo oscuro cuando le pegas
                pygame.draw.ellipse(surface, (110, 60, 150), (sx - 26, top - 8, 52, 84), 1)
            return
        hover = int(math.sin(t * 2) * 3) - 4
        if self.state == 'dying':
            k = 1 - self.dying / 2.4
            if int(t * 20) % 2 and k > 0.5:
                return
            sy += int(k * 20)
        body = BONE if self.flash > 0 else ROBE
        top = sy - 58 + hover
        aura = pygame.Surface((70, 84))                # aura carmín: el poder de la reliquia
        v = 26 + int(10 * math.sin(t * 3))
        pygame.draw.ellipse(aura, (v * 2, v // 3, v // 2), aura.get_rect())
        surface.blit(aura, (sx - 35, top - 14), special_flags=pygame.BLEND_RGB_ADD)
        robe = [(sx - 8, top + 14), (sx + 8, top + 14), (sx + 16, sy + hover), (sx - 16, sy + hover)]
        pygame.draw.polygon(surface, body, robe)
        pygame.draw.polygon(surface, (150, 40, 60), robe, 1)
        for i in range(-14, 15, 5):            # bordes deshilachados
            pygame.draw.line(surface, ROBE, (sx + i, sy + hover), (sx + i + 1, sy + hover + 3), 1)
        pygame.draw.polygon(surface, body, [(sx - 9, top + 16), (sx, top - 2), (sx + 9, top + 16)])     # capucha
        pygame.draw.ellipse(surface, SKIN, (sx - 4 + f, top + 5, 8, 10))                             # rostro
        eye = CARMINE_LIGHT if int(t * 4) % 3 else CARMINE
        surface.set_at((sx - 1 + f * 2, top + 9), eye)
        surface.set_at((sx + 2 + f * 2, top + 9), eye)
        pygame.draw.line(surface, (130, 20, 40), (sx - 7, top + 32), (sx + 7, top + 32), 2)          # cordón carmín
        pygame.draw.line(surface, (130, 20, 40), (sx + 3, top + 32), (sx + 2, top + 46), 1)
        rel = (sx, top + 22)                                                                        # relicario
        pygame.draw.rect(surface, (90, 60, 40), (rel[0] - 3, rel[1] - 3, 7, 8))
        glow = 2 + int(math.sin(t * 6) * 1.5)
        pygame.draw.circle(surface, CARMINE_LIGHT, (rel[0], rel[1] + 1), glow)
        for hx in (-10, 10):                                                                         # manos de oro
            pygame.draw.rect(surface, GOLD, (sx + hx - 2, top + 30, 4, 5))
        if self.state.endswith('_wind'):
            k = 1 - max(0.0, self.timer) / 0.8
            col = PHASE_COLORS[min(2, self.phase())]
            pygame.draw.circle(surface, col, (sx + f * 12, top + 28), int(4 + 8 * k), 1)
        if self.flash > 0.2:                    # escudo oscuro cuando le pegas
            pygame.draw.ellipse(surface, (110, 60, 150), (sx - 22, top - 6, 44, 70), 1)
