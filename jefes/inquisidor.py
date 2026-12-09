"""El Inquisidor del cielo: una figura enorme, medio humo y medio nube, que vigila el mundo desde
las nubes del fondo. Cambia de gesto despacio, flota de lado a lado y su túnica se deshace en ceniza."""
import math
import os
import pygame
from config import IMG_DIR, LOW_W
from config import sprite_path

# (pose, segundos): bendice, acusa, quema el quipu, maldice, ruge
CYCLE = [('quieto', 5.0), ('bendicion', 4.0), ('quieto', 3.0), ('senalar', 4.5), ('quieto', 3.0),
         ('quemar', 5.0), ('maldecir', 4.5), ('quieto', 2.5), ('rugir', 3.0)]
FADE = 1.3          # fundido entre gestos
HEIGHT = 190        # alto en pantalla (la imagen original mide ~320)
ALPHA = 150        # transparencia: es parte del cielo, no un enemigo
TINT = 0.95        # casi sin oscurecer: sobre el cielo oscuro ya se funde solo


class InquisidorCielo:
    def __init__(self):
        self.imgs = {}
        for name in {p for p, _ in CYCLE}:
            path = sprite_path(f'inquisidor_{name}.png')
            self.imgs[name] = self._prepare(pygame.image.load(path).convert_alpha())
        self.total = sum(d for _, d in CYCLE)

    @staticmethod
    def _prepare(img):
        k = HEIGHT / 320
        img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
        c = int(255 * TINT)
        img.fill((c, c, c, 255), special_flags=pygame.BLEND_RGBA_MULT)
        w, h = img.get_size()
        mask = pygame.Surface((w, h), pygame.SRCALPHA)       # la túnica se deshace hacia abajo
        for y in range(h):
            a = 255 if y < h * 0.55 else int(255 * max(0.0, 1 - (y - h * 0.55) / (h * 0.45)))
            pygame.draw.line(mask, (255, 255, 255, a), (0, y), (w, y))
        img.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return img

    def _pose_at(self, t):
        t %= self.total
        for i, (name, dur) in enumerate(CYCLE):
            if t < dur:
                return i, t
            t -= dur

    def draw(self, surface, camera, t):
        i, lt = self._pose_at(t)
        name = CYCLE[i][0]
        cx = LOW_W * 0.5 + math.sin(t * 0.11) * 120 - camera.x * 0.02
        by = 0 + HEIGHT + math.sin(t * 0.5) * 3          # flota despacio
        k = min(1.0, lt / FADE)
        if k < 1.0:                                      # el gesto anterior se disuelve
            prev = CYCLE[i - 1][0]
            if prev != name:
                self._blit(surface, prev, cx, by, ALPHA * (1 - k))
        self._blit(surface, name, cx, by, ALPHA * (k if CYCLE[i - 1][0] != name else 1.0))

    def _blit(self, surface, name, cx, by, alpha):
        img = self.imgs[name]
        img.set_alpha(int(alpha))
        surface.blit(img, (int(cx - img.get_width() / 2), int(by - img.get_height())))
