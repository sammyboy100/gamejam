"""Fondos con paralaje para cada zona: los Andes al atardecer, el interior de la huaca y la plaza de Cajamarca."""
import json
import math
import os
import random
import pygame
from layeredBackground import LayeredBackground
from ukhuBackground import UkhuBackground
from config import IMG_DIR, LOW_W, LOW_H, GROUND, NIGHT, NIGHT2, STONE, STONE_DARK, OCHRE, TERRACOTTA, CARMINE, GOLD, BONE, INK

SKIES = {
    'camino': [(42, 22, 38), (110, 46, 46), (196, 104, 58)],
    'huaca': [(14, 10, 14), (34, 20, 26), (60, 26, 30)],
    'cajamarca': [(20, 14, 26), (70, 24, 34), (150, 40, 40)],
}


def _gradient(colors):
    surf = pygame.Surface((LOW_W, LOW_H))
    n = len(colors) - 1
    for y in range(LOW_H):
        f = y / (LOW_H - 1) * n
        i = min(int(f), n - 1)
        k = f - i
        c = [int(colors[i][j] + (colors[i + 1][j] - colors[i][j]) * k) for j in range(3)]
        # bandas: dithering en escalones, se ve pixel art
        c = [v // 6 * 6 for v in c]
        pygame.draw.line(surf, c, (0, y), (LOW_W, y))
    return surf


def _ridge(width, base, amp, seed, color, peaks=True):
    rnd = random.Random(seed)
    surf = pygame.Surface((width, LOW_H), pygame.SRCALPHA)
    pts = [(0, LOW_H)]
    x = 0
    while x <= width:
        h = base - rnd.uniform(0, amp)
        pts.append((x, h))
        x += rnd.randint(14, 40) if peaks else rnd.randint(30, 60)
    pts += [(width, LOW_H)]
    pygame.draw.polygon(surf, color, pts)
    if peaks:     # nieve en las cumbres (apus)
        for (x1, y1) in pts[1:-1]:
            if y1 < base - amp * 0.7:
                pygame.draw.polygon(surf, BONE, [(x1 - 5, y1 + 6), (x1, y1), (x1 + 5, y1 + 6)])
    return surf


class Background:
    def __new__(cls, kind, world_width):
        try:
            if kind == 'ukhu' and UkhuBackground.available() and pygame.display.get_surface() is not None:
                return UkhuBackground()
            if kind == 'ocaso' and not LayeredBackground.available('ocaso'):
                kind = 'ocaso_tmp'                 # aún sin el fondo de Flow: el de la zona 1 teñido de atardecer
            if LayeredBackground.available(kind) and pygame.display.get_surface() is not None:
                return LayeredBackground(kind)
        except (pygame.error, OSError, ValueError):
            pass
        return super().__new__(cls)

    def __init__(self, kind, world_width):
        self.kind = kind
        self.world_width = world_width
        self.sky = _gradient(SKIES.get(kind, SKIES['camino']))
        w = LOW_W + world_width // 3 + 40
        if kind == 'camino':
            self.layers = [(_ridge(w, 150, 70, 1, (74, 40, 56)), 0.12),
                           (_ridge(w, 185, 50, 2, (52, 30, 42)), 0.3),
                           (_ridge(w + world_width // 2, 215, 25, 3, (36, 24, 32), peaks=False), 0.55)]
        elif kind == 'cajamarca':
            self.layers = [(_ridge(w, 160, 50, 7, (50, 22, 34)), 0.1),
                           (_ridge(w, 200, 30, 8, (34, 18, 28), peaks=False), 0.3)]
        else:
            self.layers = []
        self.torches = [(x, 0) for x in range(120, world_width, 260)]

    def draw(self, surface, camera, t):
        surface.blit(self.sky, (0, 0))
        if self.kind == 'camino':
            pygame.draw.circle(surface, (236, 170, 88), (360, 78), 22)       # Inti poniéndose
            pygame.draw.circle(surface, (246, 200, 120), (360, 78), 16)
        if self.kind == 'cajamarca':
            pygame.draw.circle(surface, (210, 200, 180), (90, 50), 12)      # luna
            pygame.draw.circle(surface, SKIES['cajamarca'][0], (95, 47), 11)
        for layer, speed in self.layers:
            surface.blit(layer, (-int(camera.x * speed), 0))
        if self.kind == 'huaca':
            self._draw_huaca_wall(surface, camera, t)
        if self.kind == 'cajamarca':
            self._draw_plaza(surface, camera, t)
        self._draw_ground(surface, camera)

    def _draw_huaca_wall(self, surface, camera, t):
        off = int(camera.x * 0.5)
        for row in range(0, GROUND, 18):        # muro de piedra inca: bloques de distinto ancho
            shift = (row // 18) * 13
            x = -((off + shift) % 40) - 40
            while x < LOW_W + 40:
                w = 26 + ((x + row * 7) // 9) % 18
                pygame.draw.rect(surface, (40, 30, 36), (x, row, w - 2, 16))
                pygame.draw.rect(surface, (28, 21, 26), (x, row, w - 2, 16), 1)
                x += w
        for i in range(-1, 4):                   # nichos trapezoidales
            nx = i * 160 - off % 160 + 60
            pygame.draw.polygon(surface, NIGHT, [(nx, 170), (nx + 26, 170), (nx + 22, 120), (nx + 4, 120)])
            flame = int(math.sin(t * 9 + i) * 2)
            pygame.draw.circle(surface, CARMINE, (nx + 13, 160 + flame), 4)
            pygame.draw.circle(surface, GOLD, (nx + 13, 161 + flame), 2)

    def _draw_plaza(self, surface, camera, t):
        # muros de la plaza triangular de Cajamarca y las cruces que llegaron
        pygame.draw.rect(surface, (44, 26, 34), (0, 176, LOW_W, 56))
        for x in range(0, LOW_W, 30):
            pygame.draw.polygon(surface, (30, 18, 26), [(x + 8, 232), (x + 22, 232), (x + 20, 196), (x + 10, 196)])
        for x in (40, 440):
            pygame.draw.rect(surface, INK, (x - 1, 130, 3, 46))
            pygame.draw.rect(surface, INK, (x - 8, 140, 17, 3))

    def _draw_ground(self, surface, camera):
        pygame.draw.rect(surface, STONE_DARK, (0, GROUND, LOW_W, LOW_H - GROUND))
        pygame.draw.line(surface, OCHRE if self.kind == 'camino' else STONE, (0, GROUND), (LOW_W, GROUND), 1)
        off = int(camera.x) % 24
        for x in range(-off, LOW_W, 24):         # losas del camino inca
            pygame.draw.line(surface, INK, (x, GROUND + 1), (x - 3, LOW_H), 1)
        for x in range(-off + 12, LOW_W, 24):
            pygame.draw.line(surface, STONE, (x, GROUND + 9), (x + 9, GROUND + 9), 1)
