"""Plataformas: andén de piedra inca, andamio español de madera o puente de cuerdas (Q'eswachaka).
Usa los dibujos de imagenes/plataformas si existen; si no, dibuja una piedra simple."""
import os
import pygame
from config import STONE, STONE_DARK, OCHRE, IMG_DIR

PLAT_DIR = os.path.join(IMG_DIR, 'plataformas')
# cuánto sube el dibujo sobre la línea donde se pisa
TOP = {'piedra': 4, 'madera': 2, 'puente': 13}
_cache = {}


def _image(style):
    if style not in _cache:
        path = os.path.join(PLAT_DIR, style + '.png')
        try:
            _cache[style] = pygame.image.load(path).convert_alpha() if os.path.exists(path) else None
        except pygame.error:
            _cache[style] = None
    return _cache[style]


class StonePlatform:
    def __init__(self, x, y, w, style='piedra', realm='ambos'):
        self.x, self.y, self.w, self.style = x, y, w, style
        self.realm = realm            # 'ambos', 'vivos' o 'muertos' (solo existe en el Ukhu Pacha)

    def draw(self, surface, camera, spirit=None, t=0.0):
        sx, sy = camera.to_screen(self.x, self.y)
        if spirit is not None and not spirit.realm_ok(self.realm):
            if self.realm == 'muertos' and int(t * 2) % 3 == 0:     # un eco: aquí hay algo en el otro mundo
                for i in range(0, self.w, 6):
                    surface.set_at((sx + i, sy), (120, 90, 40))
            return
        img = _image(self.style) if pygame.display.get_surface() else None
        if img:
            tile = img.get_width()
            count = max(1, round(self.w / tile))
            piece = pygame.transform.scale(img, (self.w // count + 1, img.get_height()))
            for i in range(count):
                flip = pygame.transform.flip(piece, True, False) if i % 2 else piece
                surface.blit(flip, (sx + i * (self.w // count), sy - TOP.get(self.style, 0)))
            return
        pygame.draw.rect(surface, STONE, (sx, sy, self.w, 8))
        pygame.draw.rect(surface, STONE_DARK, (sx, sy + 8, self.w, 4))
        for i in range(0, self.w, 12):
            pygame.draw.line(surface, STONE_DARK, (sx + i, sy), (sx + i + 2, sy + 8), 1)
        pygame.draw.line(surface, OCHRE, (sx, sy), (sx + self.w - 1, sy), 1)
