"""Empalizada española: un muro de estacas que en el mundo de los vivos cierra el camino.
En el Ukhu Pacha no existe: se cruza pasando al mundo de los muertos."""
import math
import pygame
from config import GROUND, INK, CARMINE
from config import sprite_path

import os
from config import IMG_DIR
_SPRITE = []


def _sprite():
    if not _SPRITE:
        try:
            _SPRITE.append(pygame.image.load(sprite_path('empalizada.png')).convert_alpha())
        except (pygame.error, FileNotFoundError):
            _SPRITE.append(None)
    return _SPRITE[0]


WOOD = (92, 62, 40)
WOOD_DARK = (54, 36, 26)


class Barrier:
    def __init__(self, x, height=64, realm='vivos'):
        self.x, self.height, self.realm = x, height, realm
        self.w = 22

    def block(self, player, spirit):
        """Empuja al jugador fuera de la empalizada si existe en su mundo."""
        if not spirit.realm_ok(self.realm):
            return False
        left, right = self.x - self.w / 2 - player.w / 2, self.x + self.w / 2 + player.w / 2
        if left < player.x < right and player.y > GROUND - self.height:
            player.x = left if player.x < self.x else right
            player.vx = 0
            return True
        return False

    def draw(self, surface, camera, spirit, t):
        sx, sy = camera.to_screen(self.x, GROUND)
        here = spirit.realm_ok(self.realm)
        if not here:      # en el otro mundo solo queda un eco
            if int(t * 2) % 2:
                for i in range(-8, 9, 6):
                    pygame.draw.line(surface, (90, 70, 40), (sx + i, sy), (sx + i, sy - self.height + 8), 1)
            return
        img = _sprite()
        if img:
            k = (self.height + 8) / img.get_height()
            if abs(k - 1) > 0.01:
                img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), int(img.get_height() * k)))
            surface.blit(img, (sx - img.get_width() // 2, sy - img.get_height()))
            return
        for i, dx in enumerate(range(-10, 11, 5)):
            h = self.height - (i % 2) * 6
            pygame.draw.rect(surface, WOOD if i % 2 else WOOD_DARK, (sx + dx - 2, sy - h, 5, h))
            pygame.draw.polygon(surface, WOOD, [(sx + dx - 2, sy - h), (sx + dx + 3, sy - h), (sx + dx, sy - h - 6)])
        for y in (sy - 18, sy - self.height + 14):
            pygame.draw.line(surface, WOOD_DARK, (sx - 12, y), (sx + 12, y), 3)
        pygame.draw.line(surface, INK, (sx, sy - self.height - 4), (sx, sy - self.height - 22), 2)    # cruz
        pygame.draw.line(surface, INK, (sx - 6, sy - self.height - 16), (sx + 6, sy - self.height - 16), 2)
        pygame.draw.line(surface, CARMINE, (sx - 11, sy - 30), (sx + 11, sy - 36), 2)               # tela roja
