"""Lista de opciones de menú con estilo gótico: rombos carmín al lado de la opción elegida."""
import pygame
import fonts
from config import GOLD, CARMINE_LIGHT

DIM = (150, 132, 112)
OFF = (80, 72, 66)


class MenuList:
    def __init__(self, items, x, y, gap=22, size=17, align='left'):
        self.items = items            # [(id, texto, activo)]
        self.x, self.y, self.gap, self.size, self.align = x, y, gap, size, align
        self.index = 0

    def move(self, step):
        self.index = (self.index + step) % len(self.items)

    def current(self):
        return self.items[self.index]

    def draw(self, surface, t, labels=None):
        for i, (key, text, enabled) in enumerate(self.items):
            sel = i == self.index
            label = labels.get(key, text) if labels else text
            color = GOLD if sel else (DIM if enabled else OFF)
            if self.align == 'left':
                r = fonts.text(surface, label, color, self.size, (self.x + (6 if sel else 0), self.y + i * self.gap), 'midleft')
            else:
                r = fonts.text(surface, label, color, self.size, (self.x, self.y + i * self.gap), 'center')
            if sel:
                pulse = 1 if int(t * 3) % 2 else 0
                x = r.left - 10 - pulse
                pygame.draw.polygon(surface, CARMINE_LIGHT, [(x, r.centery - 4), (x + 4, r.centery), (x, r.centery + 4), (x - 4, r.centery)])
