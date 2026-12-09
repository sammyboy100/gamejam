"""Pruebas de KIMSA. Ejecutar desde la carpeta kimsa:  python -m unittest discover tests"""
import os
import sys
import random
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import carpetas  # noqa: E402
sys.path.insert(0, HERE)

import pygame
import tempfile as _tf
import savegame as _sg
_sg.PATH = os.path.join(_tf.mkdtemp(), 'save.json')   # las pruebas no tocan la partida real
pygame.init()
pygame.display.set_mode((10, 10))

from world import World, load_zones
from alabardero import Alabardero
from arcabucero import Arcabucero
from rodelero import Rodelero
from otorongo import Otorongo
from falsoViracocha import FalsoViracocha
from player import Player, MAX_KNOTS
from huaca import Huaca
from fraileNegro import FraileNegro
from bot import play_zone, SilentSounds, Keys
import cronica


class TestZones(unittest.TestCase):
    def test_every_zone_can_be_cleared(self):
        for zone in load_zones():
            random.seed(1)
            result = play_zone(zone)
            self.assertTrue(result['cleared'], (zone['id'], result))

    def test_whole_game_fits_in_five_minutes(self):
        total = sum(play_zone(z)['time'] for z in load_zones())
        self.assertLess(total, 180)   # el bot juega rápido; con cinemáticas y una persona da ~4–5 min


class TestEnemyAI(unittest.TestCase):
    def make_world(self, enemies, player_x=400):
        zone = {'title': 't', 'subtitle': 's', 'background': 'camino', 'width': 1600,
                'platforms': [], 'waves': [], 'hints': []}
        w = World(zone, SilentSounds(), [])
        w.player.x = player_x
        w.enemies = enemies
        return w

    def simulate(self, w, seconds, keys=None):
        for _ in range(int(seconds * 60)):
            w.update(1 / 60, keys or Keys())
            w.player.knots = MAX_KNOTS
            w.player.alive = True

    def test_soldier_does_not_see_you_from_behind(self):
        e = Alabardero(600)
        e.patrol_dir = e.face = 1          # mira a la derecha, el jugador está a la izquierda
        w = self.make_world([e], player_x=480)
        self.assertFalse(e.can_see(w.player))
        e.face = -1
        self.assertTrue(e.can_see(w.player))

    def test_alert_spreads_to_nearby_soldiers(self):
        a, b, far = Alabardero(600), Alabardero(700), Alabardero(1400)
        w = self.make_world([a, b, far])
        a.alert(w)
        self.assertTrue(b.aware)
        self.assertFalse(far.aware)

    def test_only_two_attack_at_once(self):
        group = [Alabardero(430 + i * 12) for i in range(5)]
        w = self.make_world(group)
        for e in group:
            e.alert(w, shout=False)
        most = 0
        for _ in range(60 * 6):
            w.update(1 / 60, Keys())
            w.player.knots, w.player.alive = MAX_KNOTS, True
            attacking = sum(1 for e in w.enemies if e.state in ('windup', 'attack'))
            most = max(most, attacking)
        self.assertLessEqual(most, 2)
        self.assertGreaterEqual(most, 1)

    def test_shield_blocks_from_the_front_only(self):
        r = Rodelero(450)
        w = self.make_world([r], player_x=400)
        r.alert(w, shout=False)
        r.set_state('chase')
        r.face = -1
        self.assertTrue(r.blocks(w.player))     # el jugador está delante
        w.player.x = 500
        self.assertFalse(r.blocks(w.player))    # por la espalda

    def test_arquebusier_keeps_distance_and_fires_high(self):
        a = Arcabucero(480)
        w = self.make_world([a], player_x=400)
        a.alert(w, shout=False)
        fired = False
        for _ in range(60 * 5):
            w.update(1 / 60, Keys())
            w.player.knots, w.player.alive = MAX_KNOTS, True
            fired = fired or any(b.flat for b in w.bullets.items)
        self.assertGreater(abs(a.x - w.player.x), 100)
        self.assertTrue(fired)

    def test_wounded_soldier_retreats_and_calls_help(self):
        a, b = Alabardero(460), Alabardero(700)
        w = self.make_world([a, b])
        a.alert(w, shout=False)
        b.aware = False
        a.hp = 2
        a.hurt(1, 1)
        self.simulate(w, 0.4)
        self.assertEqual(a.state, 'retreat')
        self.assertTrue(b.aware)


class TestCombat(unittest.TestCase):
    def test_third_hit_of_combo_hits_harder_and_further(self):
        p = Player(100)
        reaches = []
        for _ in range(3):
            p.attack = 0
            p.press_attack()
            p.attack = 0.12
            reaches.append(p.attack_box().w)
        self.assertEqual(p.combo, 3)
        self.assertGreater(reaches[2], reaches[0])

    def test_dash_gives_invulnerability(self):
        p = Player(100)
        p.press_dash()
        self.assertFalse(p.take_hit(1, 120))
        self.assertEqual(p.knots, MAX_KNOTS)

    def test_player_dies_when_out_of_knots(self):
        p = Player(100)
        for _ in range(MAX_KNOTS):
            p.inv = 0
            p.take_hit(1, 120)
        self.assertFalse(p.alive)

    def test_boss_only_takes_damage_when_grounded(self):
        b = FalsoViracocha(240)
        b.set_state('hover', 1)
        b.hurt(2, 1)
        self.assertEqual(b.hp, b.max_hp)
        b.set_state('grounded', 2)
        b.hurt(2, 1)
        self.assertEqual(b.hp, b.max_hp - 2)

    def test_boss_has_three_heads(self):
        b = FalsoViracocha(240)
        b.set_state('grounded', 99)
        for _ in range(3):
            for _ in range(3):
                b.state = 'grounded'
                b.hurt(2, 1)
        self.assertFalse(b.alive)
        self.assertEqual(b.heads, [0, 0, 0])


class TestCrouch(unittest.TestCase):
    def fire(self, crouched):
        zone = {'title': 't', 'subtitle': 's', 'background': 'camino', 'width': 1200,
                'platforms': [], 'waves': [], 'hints': []}
        w = World(zone, SilentSounds(), [])
        w.player.x = 400
        w.bullets.shoot_high(250, 1)
        keys = Keys()
        if crouched:
            keys[pygame.K_s] = True
        for _ in range(120):
            w.update(1 / 60, keys)
        return w.player.knots

    def test_crouching_dodges_high_powers(self):
        self.assertEqual(self.fire(crouched=True), MAX_KNOTS)

    def test_standing_gets_hit_by_high_powers(self):
        self.assertLess(self.fire(crouched=False), MAX_KNOTS)


class TestCronica(unittest.TestCase):
    def test_procedural_scenes_exist_for_every_panel(self):
        import json
        from config import DATA_DIR
        story = json.load(open(os.path.join(DATA_DIR, 'story.json'), encoding='utf-8'))
        for items in story.values():
            for item in items:
                if item['type'] == 'panel':
                    img = cronica.get(item['image'])
                    self.assertGreaterEqual(img.get_width(), 400)
                    self.assertGreaterEqual(img.get_height(), 180)

    def test_stylize_uses_only_the_palette(self):
        src = pygame.Surface((300, 400))
        for y in range(400):
            pygame.draw.line(src, (y % 256, (y * 3) % 256, 90), (0, y), (300, y))
        out = cronica.stylize(src)
        colors = {tuple(out.get_at((x, y)))[:3] for x in range(0, out.get_width(), 7) for y in range(0, out.get_height(), 7)}
        allowed = {tuple(int(v) for v in c) for c in cronica.RAMP} | {cronica.RED}
        self.assertTrue(colors <= allowed, colors - allowed)


if __name__ == '__main__':
    unittest.main()


class TestNewMechanics(unittest.TestCase):
    def world(self, voices=3, **extra):
        zone = {'title': 't', 'subtitle': 's', 'background': 'camino', 'width': 1200,
                'platforms': [], 'waves': [], 'hints': []}
        zone.update(extra)
        w = World(zone, SilentSounds(), [], voices=voices)
        w.player.x = 300
        return w

    def step(self, w, seconds, keys=None):
        for _ in range(int(seconds * 60)):
            w.update(1 / 60, keys or Keys())

    def test_spirit_world_drains_kallpa_and_returns(self):
        w = self.world()
        w.player.kallpa = 30
        w.handle_key(pygame.K_q)
        self.assertTrue(w.spirit.active)
        self.step(w, 4)
        self.assertFalse(w.spirit.active)
        self.assertLess(w.player.kallpa, 15)   # tras expulsarte empieza a volver sola

    def test_living_soldiers_are_shades_in_the_spirit_world(self):
        w = self.world()
        alive = Alabardero(w.player.x + 20)
        cursed = Alabardero(w.player.x + 20, corroido=True)
        w.enemies += [alive, cursed]
        self.assertFalse(w.is_shade(alive))
        w.player.kallpa = 100
        w.handle_key(pygame.K_q)
        self.assertTrue(w.is_shade(alive))
        self.assertFalse(w.is_shade(cursed))
        hp = alive.hp
        w._hit_enemy  # el látigo solo alcanza a los no-sombra
        w.collisions.player_attacks(w.player, [e for e in w.enemies if not w.is_shade(e)], lambda e: e.hurt(1, 1))
        self.assertEqual(alive.hp, hp)

    def test_cannot_cross_without_kallpa(self):
        w = self.world()
        w.player.kallpa = 5
        w.handle_key(pygame.K_q)
        self.assertFalse(w.spirit.active)

    def test_barrier_only_exists_among_the_living(self):
        w = self.world(barriers=[{'x': 340}])
        keys = Keys()
        keys[pygame.K_d] = True
        self.step(w, 1.5, keys)
        self.assertLess(w.player.x, 340)
        w.player.kallpa = 100
        w.handle_key(pygame.K_q)
        self.step(w, 1.5, keys)
        self.assertGreater(w.player.x, 360)

    def test_dead_platforms_only_hold_you_in_the_spirit_world(self):
        w = self.world(platforms=[{'x': 280, 'y': 200, 'w': 60, 'realm': 'muertos'}])
        self.assertEqual(len(w.active_platforms()), 0)
        w.player.kallpa = 100
        w.handle_key(pygame.K_q)
        self.assertEqual(len(w.active_platforms()), 1)

    def test_bullets_pass_through_in_the_spirit_world(self):
        w = self.world()
        w.player.kallpa = 100
        w.handle_key(pygame.K_q)
        w.bullets.shoot_high(200, 1)
        self.step(w, 1.0)
        self.assertEqual(w.player.knots, MAX_KNOTS)

    def test_ally_strike_hurts_inkarry_if_he_stands_inside(self):
        w = self.world(voices=3)
        w.handle_key(pygame.K_i)            # la maza cae 58 px adelante
        w.player.x += 58
        self.step(w, 0.8)
        self.assertLess(w.player.knots, MAX_KNOTS)
        self.assertEqual(w.allies.friendly_hits, 1)

    def test_ally_strike_spares_inkarry_in_the_spirit_world(self):
        w = self.world(voices=3)
        w.player.kallpa = 100
        w.handle_key(pygame.K_i)
        w.player.x += 58
        w.handle_key(pygame.K_q)
        self.step(w, 0.8)
        self.assertEqual(w.player.knots, MAX_KNOTS)

    def test_assists_need_the_rescued_voices(self):
        w = self.world(voices=1)
        w.handle_key(pygame.K_u)
        self.assertEqual(w.allies.strikes, [])
        w = self.world(voices=2)
        w.handle_key(pygame.K_u)
        self.assertEqual(len(w.allies.strikes), 3)

    def test_huaca_kneels_and_can_be_purified(self):
        w = self.world()
        h = Huaca(320)
        w.enemies = [h]
        for _ in range(h.max_hp):
            h.hurt(1, 1)
        self.assertTrue(h.kneeling and h.alive)
        w.player.kallpa = 40
        w.handle_key(pygame.K_e)
        self.assertEqual(h.fate, 'purificada')
        self.assertEqual(w.purified, 1)

    def test_fraile_only_falls_to_three_roars(self):
        w = self.world(voices=3, width=480)
        f = FraileNegro(300)
        w.enemies, w.boss = [f], f
        f.hurt(5, 1)
        self.assertEqual(f.chains, 3)
        for _ in range(3):
            w.player.kallpa = 100
            w.handle_key(pygame.K_l)
            self.step(w, 0.7)
        self.assertEqual(f.chains, 0)
        self.step(w, 3)
        self.assertFalse(f.alive)


class TestGuardAndExecution(unittest.TestCase):
    def setUp(self):
        zone = {'title': 't', 'subtitle': 's', 'background': 'camino', 'width': 1200,
                'platforms': [], 'waves': [], 'hints': []}
        self.w = World(zone, SilentSounds(), [], voices=1)
        self.w.player.x = 300
        self.w.player.face = 1
        self.e = Alabardero(330)
        self.e.face = -1
        self.w.enemies.append(self.e)

    def step(self, seconds, held=()):
        keys = Keys()
        for k in held:
            keys[k] = True
        for _ in range(int(seconds * 60)):
            self.w.update(1 / 60, keys)

    def test_guard_blocks_frontal_hit_without_damage(self):
        self.step(0.5, held=[pygame.K_o])
        p = self.w.player
        self.assertTrue(p.guard)
        before = p.knots
        self.w._hit_player(self.e)
        self.assertEqual(p.knots, before)
        self.assertLess(p.stamina, 100)

    def test_guard_does_not_cover_the_back(self):
        self.step(0.5, held=[pygame.K_o])
        p = self.w.player
        p.face = -1                       # le das la espalda al enemigo
        before = p.knots
        self.w._hit_player(self.e)
        self.assertLess(p.knots, before)

    def test_perfect_parry_staggers_the_attacker(self):
        p = self.w.player
        self.step(0.05, held=[pygame.K_o])        # acaba de cubrirse
        self.assertLessEqual(p.guard_time, 0.18)
        before = p.knots
        self.w._hit_player(self.e)
        self.assertEqual(p.knots, before)
        self.assertEqual(self.e.state, 'stagger')
        self.assertTrue(self.e.executable(self.w))

    def test_guard_breaks_when_out_of_stamina(self):
        self.step(0.5, held=[pygame.K_o])
        p = self.w.player
        p.stamina = 5
        before = p.knots
        self.w._hit_player(self.e)
        self.assertLess(p.knots, before)
        self.assertFalse(p.guard)

    def test_cannot_whip_while_guarding(self):
        self.step(0.4, held=[pygame.K_o])
        self.assertFalse(self.w.player.press_attack())

    def test_execute_staggered_enemy(self):
        self.e.stagger(self.w)
        self.assertIs(self.w.execution_target(), self.e)
        before_kills = self.w.kills
        self.w.handle_key(pygame.K_e)
        self.assertGreater(self.w.player.execute, 0)
        self.step(1.3)
        self.assertFalse(self.e.alive)
        self.assertEqual(self.w.kills, before_kills + 1)
        self.assertLessEqual(self.w.player.execute, 0)      # la animación ya terminó

    def test_healthy_enemy_cannot_be_executed(self):
        self.assertIsNone(self.w.execution_target())
        self.w.handle_key(pygame.K_e)
        self.assertEqual(self.w.player.execute, 0)

    def test_badly_hurt_enemy_can_be_executed(self):
        self.e.hp = 1
        self.e.set_state('hurt', 0.3)
        self.assertIs(self.w.execution_target(), self.e)

    def test_execution_on_the_anda_only_takes_a_big_bite(self):
        from andaDelSanto import AndaDelSanto
        boss = AndaDelSanto(330)
        boss.face = -1
        self.w.enemies = [boss]
        boss.stagger(self.w)
        hp = boss.hp
        self.w.handle_key(pygame.K_e)
        self.step(1.3)
        self.assertTrue(boss.alive)
        self.assertLess(boss.hp, hp)


class TestDifficulty(unittest.TestCase):
    def tearDown(self):
        import difficulty
        difficulty.set_level('guerrero')

    def test_levels_change_damage_and_enemy_life(self):
        import difficulty
        from enemySpawner import EnemySpawner
        hits = {}
        for lv in ('aprendiz', 'guerrero', 'leyenda'):
            difficulty.set_level(lv)
            p = Player(100)
            p.take_hit(1, 300)
            hits[lv] = 100 - p.knots
            e = EnemySpawner.make({'type': 'alabardero', 'x': 200})
            hits[lv + '_hp'] = e.max_hp
        self.assertLess(hits['aprendiz'], hits['guerrero'])
        self.assertLess(hits['guerrero'], hits['leyenda'])
        self.assertLess(hits['aprendiz_hp'], hits['leyenda_hp'])


class TestCoca(unittest.TestCase):
    def test_chewing_heals_and_a_hit_interrupts(self):
        p = Player(100)
        p.knots = 40
        self.assertTrue(p.press_chew())
        self.assertEqual(p.coca, 2)
        for _ in range(60):
            p.update(1 / 60, Keys(), [], 2000) if hasattr(p, 'update') else None
        self.assertGreater(p.knots, 40)
        p.knots = 40
        p.inv = 0
        p.press_chew()
        p.take_hit(1, 300)
        self.assertEqual(p.chew, 0.0)

    def test_execution_always_drops_coca_and_tambo_refills(self):
        w = World(load_zones()[0], SilentSounds(), [], voices=1)
        w.spawner.update = lambda *a: None
        e = Alabardero(w.player.x + 30)
        w.enemies = [e]
        w.finish_execution(e)
        w.hitstop = 0
        w.update(1 / 60, Keys())
        self.assertEqual(len(w.pickups), 1)
        w.player.coca = 0
        w.pickups[0].x = w.player.x
        w.pickups[0].y = w.player.y
        for _ in range(5):
            w.update(1 / 60, Keys())
        self.assertEqual(w.player.coca, 1)
