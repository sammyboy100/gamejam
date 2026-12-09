"""Quipu de memoria: cuerdas anudadas escondidas que cuentan pedazos de la verdad.
Algunos solo existen en el Ukhu Pacha."""
import math
import os
import pygame
from config import GOLD, OCHRE, CARMINE, BONE, INK, IMG_DIR
from config import sprite_path

_img = None


def _sprite():
    """Dibujo del quipu (Flow); None si falta y se usa el de respaldo."""
    global _img
    if _img is None:
        path = sprite_path('quipu.png')
        _img = False
        if os.path.exists(path) and pygame.display.get_surface() is not None:
            try:
                _img = pygame.image.load(path).convert_alpha()
            except pygame.error:
                _img = False
    return _img or None


class Quipu:
    def __init__(self, x, y, text, realm='ambos', title='Quipu', camino=''):
        self.x, self.y, self.text, self.realm, self.title = x, y, text, realm, title
        self.camino = camino          # hacia dónde seguir, dicho por el mismo cronista
        self.taken = False

    def rect(self):
        return pygame.Rect(int(self.x - 12), int(self.y - 26), 24, 26)

    def draw(self, surface, camera, spirit, t):
        if self.taken:
            return
        here = spirit.realm_ok(self.realm)
        sx, sy = camera.to_screen(self.x, self.y - 4 + math.sin(t * 2.5) * 2)
        if not here:
            if int(t * 3) % 3 == 0:          # un brillo casi invisible: hay algo en el otro mundo
                surface.set_at((sx, sy - 10), (120, 90, 40))
            return
        glow = pygame.Surface((26, 30))
        v = int(30 + 20 * math.sin(t * 4))
        pygame.draw.ellipse(glow, (v * 2, int(v * 1.5), v // 2), glow.get_rect())
        img = _sprite()
        if img:
            big = pygame.Surface((44, 40))
            big.fill((0, 0, 0))
            pygame.draw.ellipse(big, (v * 2, int(v * 1.5), v // 2), big.get_rect())
            surface.blit(big, (sx - 22, sy - 32), special_flags=pygame.BLEND_RGB_ADD)
            surface.blit(img, (sx - img.get_width() // 2, sy - img.get_height() + 2))
            return
        surface.blit(glow, (sx - 13, sy - 25), special_flags=pygame.BLEND_RGB_ADD)
        pygame.draw.line(surface, OCHRE, (sx - 7, sy - 18), (sx + 7, sy - 18), 2)
        for i, col in enumerate((BONE, CARMINE, GOLD, OCHRE, CARMINE)):
            x = sx - 6 + i * 3
            pygame.draw.line(surface, col, (x, sy - 18), (x + (i % 2), sy - 4 - (i % 3) * 2), 1)
            surface.set_at((x, sy - 12 + (i % 2) * 3), INK)
