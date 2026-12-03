"""Comprueba que cada acto tiene solución (la de la última pista) y que sin hacer nada se pierde."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from levelManager import LevelManager  # noqa: E402
from act import Act  # noqa: E402
from board import TRUTH  # noqa: E402


def play(level, cells, truths=()):
    act = Act(level)
    for r, c in truths:
        act.toggle_truth(r, c)
    for r, c in cells:
        if level.zone and level.zone.contains(r, c):
            act.toggle_seed(r, c)
        else:
            act.toggle_truth(r, c)
    act.load_start()
    for _ in range(level.gens + 5):
        res = act.step()
        if res:
            return res[0]
    return 'none'


class TestLevels(unittest.TestCase):
    def setUp(self):
        self.lm = LevelManager()

    def test_every_act_has_a_solution(self):
        for lv in self.lm.levels:
            with self.subTest(act=lv.name):
                self.assertEqual(play(lv, lv.solution()), 'win')

    def test_naive_glider_fails_in_act_2(self):
        lv = self.lm.levels[1]
        self.assertEqual(play(lv, [(3, 4), (4, 5), (5, 3), (5, 4), (5, 5)]), 'fail')

    def test_doing_nothing_loses_acts_4_and_5(self):
        self.assertEqual(play(self.lm.levels[3], []), 'fail')
        lv = self.lm.levels[4]
        cells = [c for c in lv.solution() if lv.zone.contains(*c)]  # planeadores sin desmentido
        self.assertEqual(play(lv, cells), 'fail')


if __name__ == '__main__':
    unittest.main()
