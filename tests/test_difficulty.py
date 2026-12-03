"""Cada acto tiene que poder ganarse en todas las dificultades, y todas duran como máximo 5 minutos."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from levelManager import LevelManager  # noqa: E402
from act import Act  # noqa: E402
from difficulty import DIFFICULTIES  # noqa: E402


def play(level, diff, cells):
    act = Act(level, diff)
    for r, c in cells:
        if level.zone and level.zone.contains(r, c):
            act.toggle_seed(r, c)
        else:
            act.toggle_truth(r, c)
    act.load_start()
    for _ in range(act.gens + 5):
        res = act.step()
        if res:
            return res[0]
    return 'none'


class TestDifficulty(unittest.TestCase):
    def test_all_acts_winnable_in_every_difficulty(self):
        for diff in DIFFICULTIES:
            for lv in LevelManager().levels:
                with self.subTest(difficulty=diff.name, act=lv.name):
                    self.assertEqual(play(lv, diff, lv.solution()), 'win')

    def test_max_five_minutes(self):
        for diff in DIFFICULTIES:
            self.assertLessEqual(diff.clock, 300)

    def test_easy_gives_more(self):
        lv = LevelManager().levels[3]
        self.assertGreater(Act(lv, DIFFICULTIES[0]).blocks, Act(lv, DIFFICULTIES[2]).blocks)


if __name__ == '__main__':
    unittest.main()
