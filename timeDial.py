"""Reloj de sol: cada generación es un 'día'. El sol avanza por un arco y el contador late al cambiar."""
import math
import pygame
import fonts
from config import PAPER, RED, GOLD


class TimeDial:
    def __init__(self):
        self.generation = 0
        self.angle = 0.0          # 0..1 de una vuelta del arco
        self.pulse = 0.0

    def set_generation(self, g):
        if g != self.generation:
            self.pulse = 1.0
        self.generation = g

    def update(self, dt, running, speed=1.0):
        target = (self.generation % 8) / 8
        diff = (target - self.angle) % 1.0
        self.angle = (self.angle + min(diff, dt * 1.5)) % 1.0
        self.pulse = max(0.0, self.pulse - dt * 2.5)

    def draw(self, screen, x, y, w, label='Generación'):
        h = 62
        pygame.draw.rect(screen, (45, 40, 35), (x, y, w, h), border_radius=8)
        arc = pygame.Rect(x + 12, y + 10, 92, 92)
        pygame.draw.arc(screen, (120, 110, 95), arc, 0, math.pi, 2)
        pygame.draw.line(screen, (120, 110, 95), (x + 8, y + 56), (x + 108, y + 56), 2)
        a = math.pi * (1 - self.angle)
        sx = arc.centerx + math.cos(a) * 46
        sy = arc.centery - math.sin(a) * 46
        r = 8 + int(4 * self.pulse)
        pygame.draw.circle(screen, RED, (int(sx), int(sy)), r)
        if self.pulse:
            pygame.draw.circle(screen, GOLD, (int(sx), int(sy)), r + 5, 2)
        size = 30 + int(8 * self.pulse)
        num = fonts.ui(size, True).render(str(self.generation), True, GOLD if self.pulse > 0.2 else PAPER)
        screen.blit(num, num.get_rect(midleft=(x + 122, y + 26)))
        screen.blit(fonts.ui(13).render(label, True, (190, 180, 160)), (x + 122, y + 42))
