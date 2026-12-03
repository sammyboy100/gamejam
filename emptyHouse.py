"""Casa vacía: nadie vive ahí, así que nunca cree ni repite rumores."""
import pygame
from building import Building
from config import INK


class EmptyHouse(Building):
    def draw(self, screen, ox, oy, cell):
        x, y = self.pos(ox, oy, cell)
        pygame.draw.rect(screen, (59, 49, 40), (x + 4, y + 9, cell - 8, cell - 11))
        pygame.draw.polygon(screen, INK, [(x + 1, y + 10), (x + cell // 2, y - 2), (x + cell - 1, y + 10)])
        pygame.draw.rect(screen, (150, 120, 80), (x + cell // 2 - 2, y + 14, 5, 7))
