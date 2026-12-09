"""Salpicaduras de tinta, polvo y chispas."""
import math
import random
import pygame
from config import GROUND


class ParticleManager:
    def __init__(self):
        self.items = []

    def burst(self, x, y, color, n=10, speed=110, up=60, size=(1, 3)):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            s = speed * random.uniform(0.3, 1.0)
            self.items.append([x, y, math.cos(a) * s, math.sin(a) * s - up, random.randint(*size), color,
                               random.uniform(0.35, 0.8), 0.0])

    def update(self, dt):
        for p in self.items:
            p[7] += dt
            p[3] += 380 * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            if p[1] > GROUND:
                p[1] = GROUND
                p[2] *= 0.5
                p[3] = 0
        self.items = [p for p in self.items if p[7] < p[6]]

    def draw(self, surface, camera):
        for x, y, _, _, r, color, life, t in self.items:
            sx, sy = camera.to_screen(x, y)
            if t / life > 0.7 and int(t * 30) % 2:
                continue
            pygame.draw.rect(surface, color, (sx, sy, r, r))
