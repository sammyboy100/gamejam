"""Pruebas del motor de Conway con varios rumores."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from board import Board, DOUBT  # noqa: E402
from patternGlider import Glider  # noqa: E402
from patternShip import Ship  # noqa: E402


class TestBoard(unittest.TestCase):
    def test_block_is_stable(self):
        b = Board()
        b.place([(5, 5), (5, 6), (6, 5), (6, 6)], 1)
        for _ in range(10):
            b.step()
        self.assertEqual(b.count(1), 4)

    def test_blinker_oscillates(self):
        b = Board()
        b.place([(5, 4), (5, 5), (5, 6)], 1)
        b.step()
        self.assertEqual(sorted(zip(*b.grid.nonzero())), [(4, 5), (5, 5), (6, 5)])

    def test_three_neighbours_make_a_believer(self):
        b = Board()
        b.place([(4, 4), (4, 6), (6, 5)], 1)
        b.step()
        self.assertEqual(b.grid[5, 5], 1)

    def test_majority_and_doubt(self):
        b = Board()
        b.place([(5, 5), (5, 7)], 1)
        b.place([(4, 6)], 2)
        b.step()
        self.assertEqual(b.grid[5, 6], 1)
        b = Board()
        b.place([(5, 5)], 1)
        b.place([(5, 7)], 2)
        b.place([(4, 6)], 3)
        b.step()
        self.assertEqual(b.grid[5, 6], DOUBT)

    def test_glider_travels(self):
        b = Board()
        b.place(Glider().at(2, 2), 1)
        for _ in range(8):
            b.step()
        self.assertEqual(b.count(1), 5)
        self.assertGreater(b.grid.nonzero()[0].mean(), 4)

    def test_ship_goes_right(self):
        b = Board()
        b.place(Ship(dc=1).at(5, 5), 1)
        c0 = b.grid.nonzero()[1].mean()
        for _ in range(8):
            b.step()
        self.assertGreater(b.grid.nonzero()[1].mean(), c0 + 2)

    def test_back_restores(self):
        b = Board()
        b.place([(5, 4), (5, 5), (5, 6)], 1)
        before = b.grid.copy()
        b.step()
        b.back()
        self.assertTrue((b.grid == before).all())


if __name__ == '__main__':
    unittest.main()
