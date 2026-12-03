"""Dibuja a la gente del pueblo en 2.5D: de pie si cree un rumor, sentada si no."""
import numpy as np
import pygame
from config import CELL, INK, DEAD

FRAMES = 8          # niveles de 'ponerse de pie'
SPR_W, SPR_H = 26, 44


def make_figure(color, stand, outline, faded=False):
    surf = pygame.Surface((SPR_W, SPR_H), pygame.SRCALPHA)
    cx, base = SPR_W // 2, SPR_H - 4
    body_h = 6 + 13 * stand
    half_b, half_t = 4.5 + 2.5 * stand, 2 + 1.2 * stand
    top = base - body_h
    head_r = 2.6 + 1.8 * stand
    body = [(cx - half_b, base), (cx + half_b, base), (cx + half_t, top), (cx - half_t, top)]
    head = (cx, int(top - head_r + 1))
    if outline:
        pygame.draw.polygon(surf, INK, [(x + (1.6 if x > cx else -1.6), y + (1 if y == base else -1.4)) for x, y in body])
        pygame.draw.circle(surf, INK, head, int(head_r) + 2)
    pygame.draw.polygon(surf, color, body)
    pygame.draw.circle(surf, color, head, int(head_r))
    if stand > 0.5:   # brillo de luz en el hombro
        light = tuple(min(255, v + 45) for v in color)
        pygame.draw.line(surf, light, (cx - half_t + 1, top + 2), (cx - half_b + 3, base - 2), 2)
    if faded:
        surf.set_alpha(150)
    return surf


class VillagerRenderer:
    def __init__(self, colors, cols, rows):
        self.colors = colors
        self.stand = np.zeros((rows, cols), np.float32)
        self.born = np.full((rows, cols), -9.0, np.float32)
        self.cache = {}
        for key, col in list(colors.items()) + [(0, DEAD)]:
            self.cache[key] = [make_figure(col, i / (FRAMES - 1), outline=key != 0 and i >= FRAMES // 2, faded=key == 0)
                               for i in range(FRAMES)]

    def reset(self):
        self.stand[:] = 0
        self.born[:] = -9

    def mark_births(self, mask, now):
        self.born[mask] = now

    def update(self, grid, dt):
        target = (grid > 0).astype(np.float32)
        self.stand += (target - self.stand) * min(1.0, dt * 9)

    def draw(self, screen, grid, fixed, ox, oy, now, hidden=None):
        rows, cols = grid.shape
        if not hasattr(self, 'dot'):
            self.dot = pygame.Surface((6, 6), pygame.SRCALPHA)
            pygame.draw.circle(self.dot, (*DEAD, 110), (3, 3), 2)
        for r in range(rows):
            y = oy + r * CELL + CELL - SPR_H + 8
            for c in range(cols):
                if fixed[r, c] or (hidden is not None and hidden[r, c]):
                    continue
                v = int(grid[r, c])
                frame = int(round(self.stand[r, c] * (FRAMES - 1)))
                if not v and frame == 0:      # quien no cree nada es solo un puntito: menos ruido
                    screen.blit(self.dot, (ox + c * CELL + CELL // 2 - 3, oy + r * CELL + CELL // 2))
                    continue
                spr = self.cache.get(v, self.cache[0])[frame] if v else self.cache[0][min(frame, 2)]
                x = ox + c * CELL + CELL // 2 - SPR_W // 2
                bob = 0
                if v:
                    bob = int(np.sin(now * 6 + r * 1.3 + c) * 1.2)
                    age = now - self.born[r, c]
                    if age < 0.3:   # anillo de "acaba de creer"
                        pygame.draw.circle(screen, self.colors[v], (x + SPR_W // 2, oy + r * CELL + CELL - 4),
                                           int(4 + age * 30), 2)
                screen.blit(spr, (x, y + bob))
