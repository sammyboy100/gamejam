"""Recorre todas las pantallas del juego dibujándolas de verdad, para atrapar errores que solo salen al jugar."""
import os
import sys
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import carpetas  # noqa: E402

import pygame
import tempfile as _tf
import savegame as _sg
_sg.PATH = os.path.join(_tf.mkdtemp(), 'save.json')   # las pruebas no tocan la partida real


class TestScreenFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(os.path.dirname(HERE))
        pygame.init()
        cls.win = pygame.display.set_mode((960, 540))
        from screenManager import ScreenManager
        cls.sm = ScreenManager(cls.win)

    def frames(self, screen, n):
        for _ in range(n):
            screen.update(1 / 60)
            screen.draw(screen.low)
            screen.present()

    def test_menus_and_cinematics(self):
        for name in ('title', 'options', 'credits', 'tutorial', 'start', 'zone_1', 'zone_2', 'zone_3', 'victory', 'defeat', 'result'):
            self.frames(self.sm.route(name), 40)

    def test_touching_the_door_then_walking_away_still_leaves(self):
        g = self.sm.route('tutorial')
        self.frames(g, 20)
        w = g.world
        w.spawner.next = len(w.spawner.waves)
        w.enemies = []
        self.frames(g, 70)
        w.player.x = w.door.x
        self.frames(g, 10)
        w.player.x = w.door.x - 80          # se aleja de la puerta a mitad del fundido
        self.frames(g, 120)
        self.assertEqual(g.next_screen, 'title')

    def test_reading_a_quipu_pauses_until_enter(self):
        g = self.sm.route('play_0')
        g.overlay.close()
        w = g.world
        w.events.append(('quipu', 'Quipu de prueba', 'Texto.'))
        self.frames(g, 2)
        self.assertTrue(g.overlay.modal())
        t0 = w.t
        self.frames(g, 60)
        self.assertEqual(w.t, t0)                       # el mundo no avanza mientras lees
        g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        self.assertFalse(g.overlay.modal())
        self.frames(g, 5)
        self.assertGreater(w.t, t0)

    def test_finishing_each_zone_goes_to_the_next(self):
        expected = ['zone_1', 'zone_2', 'zone_3', 'zone_4', 'victory']
        for i in range(5):
            g = self.sm.route(f'play_{i}')
            self.frames(g, 30)
            g.paused = True
            self.frames(g, 3)
            g.paused = False
            w = g.world
            w.spawner.next = len(w.spawner.waves)
            w.enemies = []
            if w.boss is not None:
                w.boss.alive = False
            self.frames(g, 70)
            w.player.x = w.door.x
            self.frames(g, 120)
            self.assertEqual(g.next_screen, expected[i])

    def test_jump_to_each_level(self):
        for i in range(5):
            g = self.sm.route(f'jump_{i}')
            self.frames(g, 20)
            self.assertEqual(self.sm.state.zone, i)

    def test_versus_and_ranking_open(self):
        v = self.sm.route('versus')
        self.frames(v, 10)
        self.assertEqual(v.phase, 'select')
        r = self.sm.route('ranking')
        self.frames(r, 10)
        self.assertEqual(r.mode, 'view')

    def test_zone_4_cinematic_exists(self):
        self.assertIn('zone_4', self.sm.story)          # la cueva antes del Fraile

    def test_death_screen(self):
        g = self.sm.route('play_0')
        g.world.player.knots = 0
        g.world.player.alive = False
        self.frames(g, 240)


if __name__ == '__main__':
    unittest.main()


class TestSaveGame(unittest.TestCase):
    def setUp(self):
        import savegame, tempfile
        self.savegame = savegame
        self.old = savegame.PATH
        savegame.PATH = os.path.join(tempfile.mkdtemp(), 'save.json')

    def tearDown(self):
        self.savegame.PATH = self.old

    def test_starting_a_zone_saves_and_continue_resumes_there(self):
        pygame.display.set_mode((960, 540))
        from screenManager import ScreenManager
        sm = ScreenManager(pygame.display.get_surface())
        self.assertFalse(self.savegame.exists())
        sm.state.voices, sm.state.purified = 2, 1
        sm.route('play_1')
        self.assertEqual(self.savegame.load()['zone'], 1)
        sm.state.reset()
        g = sm.route('continue')
        self.assertIs(g, sm.game)
        self.assertEqual((sm.state.zone, sm.state.voices, sm.state.purified), (1, 2, 1))
        sm.route('victory')
        self.assertFalse(self.savegame.exists())
