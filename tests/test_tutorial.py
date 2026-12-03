"""Cada paso del tutorial se completa si el jugador toca lo marcado."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from tutorial import Tutorial  # noqa: E402


class TestTutorial(unittest.TestCase):
    def test_every_step_succeeds(self):
        t = Tutorial()
        while True:
            with self.subTest(step=t.step['title']):
                for r, c in t.ghost_cells() | t.truth_cells():
                    t.toggle(r, c)
                self.assertTrue(t.ready())
                t.start()
                result = None
                while result is None:
                    result = t.advance()
                self.assertTrue(result)
            if t.is_last():
                break
            t.next()

    def test_cannot_touch_outside_marks(self):
        t = Tutorial()
        self.assertFalse(t.toggle(0, 0))


if __name__ == '__main__':
    unittest.main()
