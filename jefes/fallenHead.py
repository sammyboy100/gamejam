"""Una cabeza del Falso Viracocha que se cae: sale girando, rebota en el suelo, queda un momento
y se deshace en polvo. Cada tercio de vida que le quitas, una de sus tres bocas se calla."""
import math
import random
import pygame
from config import GROUND, BONE, GOLD, INK, CARMINE

GRAVITY = 620


class FallenHead:
    def __init__(self, image, x, y, direction):
        self.image = image
        self.x, self.y = x, y
        self.vx = direction * random.uniform(50, 80)
        self.vy = -random.uniform(150, 190)
        self.angle = 0.0
        self.spin = direction * random.uniform(300, 420)
        self.t = 0.0
        self.rest = None                 # cuándo quedó quieta en el suelo
        self.bounces = 0
        self.crumbled = False

    def done(self):
        return self.crumbled

    def update(self, dt, world):
        self.t += dt
        if self.rest is None:
            self.vy += GRAVITY * dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.angle += self.spin * dt
            half = self.image.get_height() / 2
            if self.y + half >= GROUND and self.vy > 0:
                self.y = GROUND - half
                world.particles.burst(self.x, GROUND - 2, (150, 128, 100), 8, 70)
                world.camera.add_shake(0.12)
                if self.bounces == 0:
                    world.sounds.play('hit')
                self.bounces += 1
                if self.bounces >= 3 or abs(self.vy) < 60:
                    self.rest = self.t
                    self.angle = round(self.angle / 90) * 90 + 90   # queda de lado, mirando al cielo
                else:
                    self.vy *= -0.38
                    self.vx *= 0.55
                    self.spin *= 0.5
        elif self.t - self.rest > 2.2:   # se vuelve polvo: era solo una mentira
            for color, n, speed in ((BONE, 16, 80), (GOLD, 8, 70), (INK, 8, 60)):
                world.particles.burst(self.x, self.y, color, n, speed, up=30)
            world.particles.burst(self.x, GROUND - 2, CARMINE, 4, 40)
            self.crumbled = True

    def draw(self, surface, camera, t):
        img = pygame.transform.rotate(self.image, self.angle)
        if self.rest is not None:
            left = 2.2 - (self.t - self.rest)
            if left < 0.6 and int(self.t * 20) % 2:        # parpadea antes de deshacerse
                return
        sx, sy = camera.to_screen(self.x, self.y)
        surface.blit(img, img.get_rect(center=(int(sx), int(sy))))
