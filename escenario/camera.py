"""Cámara que sigue al jugador con suavidad, sacude con los golpes y se acerca en los remates."""
import random
from config import LOW_W


class Camera:
    def __init__(self, world_width):
        self.world_width = world_width
        self.x = 0.0
        self.shake = 0.0
        self.offset = (0, 0)

    def add_shake(self, amount):
        self.shake = max(self.shake, amount)

    def update(self, dt, target_x):
        goal = max(0, min(self.world_width - LOW_W, target_x - LOW_W * 0.4))
        self.x += (goal - self.x) * min(1.0, dt * 6)
        self.shake = max(0.0, self.shake - dt * 1.8)
        s = self.shake * 7
        self.offset = (int(random.uniform(-s, s)), int(random.uniform(-s, s)))

    def to_screen(self, x, y):
        return int(x - self.x) + self.offset[0], int(y) + self.offset[1]
