"""Jugador controlado por la computadora (hereda de Player, como EnemyBomb hereda de Enemy)."""
import random
from player import Player


class PlayerCpu(Player):
    is_cpu = True

    def __init__(self, number, accuracy=0.72):
        super().__init__(number)
        self.accuracy = accuracy
        self.think = 1.5 + random.random() * 2

    def update(self, dt, board):
        self.energy = min(4, self.energy + dt / 1.8)
        self.cool = max(0.0, self.cool - dt)
        self.think -= dt
        if self.think > 0:
            return False
        self.think = 1.6 + random.random() * 2.2
        self.pattern_i = 1 if self.energy >= 2 and random.random() < 0.35 else 0
        if self.energy < self.pattern.cost:
            return False
        good, anywhere = [], []
        p = self.pattern
        for _ in range(90):
            r = self.qr + random.randrange(13 - p.height)
            c = self.qc + random.randrange(21 - p.width)
            if not self.valid(r, c):
                continue
            anywhere.append((r, c))
            if self.path(r, c)[1]:
                good.append((r, c))
        options = good if good and random.random() < self.accuracy else anywhere
        if not options:
            return False
        self.r, self.c = random.choice(options)
        return self.stamp(board)
