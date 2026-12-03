"""Desmentido (真, 'verdad'): una casilla que nunca cree ningún rumor y frena a los que pasan."""
import pygame
from building import Building
from config import INK, RED


class TruthStone(Building):
    def draw(self, screen, ox, oy, cell):
        x, y = self.pos(ox, oy, cell)
        pygame.draw.rect(screen, INK, (x + 1, y - 4, cell - 2, cell + 2), border_radius=3)
        self.label(screen, '真', (x + cell // 2, y + cell // 2 - 3), RED, cell)
