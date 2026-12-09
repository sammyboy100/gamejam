"""Administra los rumores en el aire (como el bulletManager del Galaga)."""
from bullet import Bullet
from config import GROUND


class BulletManager:
    def __init__(self):
        self.items = []

    def throw(self, x, y, tx, ty, flight=1.05):
        vx = (tx - x) / flight
        vy = (ty - y) / flight - 0.5 * 450 * flight
        self.items.append(Bullet(x, y, vx, vy))

    def shoot_high(self, x, direction, speed=170, y=None, kind='fuego'):
        """Poder alto: vuela recto a la altura del pecho. Se esquiva agachándose."""
        self.items.append(Bullet(x, GROUND - 50 if y is None else y, direction * speed, 0, flat=True, kind=kind))

    def update(self, dt, particles):
        for b in self.items:
            b.update(dt, GROUND)
            if not b.alive:
                particles.burst(b.x, GROUND, (176, 18, 44), 6, 60)
        self.items = [b for b in self.items if b.alive]

    def draw(self, surface, camera):
        for b in self.items:
            b.draw(surface, camera)

    def clear(self):
        self.items = []
