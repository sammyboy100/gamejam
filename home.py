"""Tu casa (家): la chismosa quiere que su chisme llegue aquí."""
import pygame
from building import Building
from config import INK, RED


class Home(Building):
    def __init__(self, zone):
        super().__init__(zone.r + zone.h - 3, zone.c + zone.w - 4)

    def draw(self, screen, ox, oy, cell):
        x, y = self.pos(ox, oy, cell)
        w = cell * 3
        pygame.draw.rect(screen, (59, 49, 40), (x + 6, y + cell, w - 12, cell * 2 - 4))
        pygame.draw.polygon(screen, RED, [(x - 4, y + cell + 2), (x + w // 2, y - 6), (x + w + 4, y + cell + 2)])
        pygame.draw.rect(screen, (150, 120, 80), (x + w // 2 - 6, y + cell * 2 - 2, 12, cell - 2))
        self.label(screen, '家', (x + w // 2, y - 22), INK, 32)
