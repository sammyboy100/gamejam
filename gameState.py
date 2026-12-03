"""Estado compartido entre pantallas: reloj, estrellas y estadísticas por acto."""
import difficulty


class GameState:
    def __init__(self):
        self.difficulty = difficulty.get('medio')
        self.reset()

    def set_difficulty(self, key):
        self.difficulty = difficulty.get(key)
        self.reset()

    def reset(self):
        self.clock = self.difficulty.clock
        self.stats = {}          # índice de acto -> {'time', 'tries', 'hints', 'stars'}
        self.timed_out = False
        self.reached_act = 0

    def total_stars(self):
        return sum(s['stars'] for s in self.stats.values())

    @staticmethod
    def stars_for(hints, fails):
        return max(1, 3 - hints - (1 if fails else 0))
