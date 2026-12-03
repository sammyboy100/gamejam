"""Clase base de los elementos fijos del pueblo (como Enemy en el Galaga)."""
import pygame
import fonts


class Building:
    def __init__(self, r, c):
        self.r, self.c = r, c

    def pos(self, ox, oy, cell):
        return ox + self.c * cell, oy + self.r * cell

    def label(self, screen, text, center, color, size):
        surf = fonts.brush(size).render(text, True, color)
        screen.blit(surf, surf.get_rect(center=center))

    def draw(self, screen, ox, oy, cell):
        raise NotImplementedError
