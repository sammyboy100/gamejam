"""Carga los dibujos de un personaje (imagenes/sprites/<nombre>.json + PNG) y los dibuja
apoyados en los pies, volteándolos cuando mira a la izquierda.
Si los archivos no están, available() es False y el personaje usa su dibujo de respaldo."""
import json
import os
import pygame
from config import IMG_DIR
from config import sprite_path

SPRITE_DIR = os.path.join(IMG_DIR, 'sprites')
# si falta una pose, se usa la más parecida que exista
FALLBACK = {'preparar': ('quieto',), 'atacar': ('caminar1',), 'herido': ('quieto',), 'muerte': ()}


class SpriteSheet:
    def __init__(self, name):
        self.name = name
        self.meta = {}
        path = sprite_path(name + '.json')
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                self.meta = json.load(f)
        self.cache = {}

    def available(self):
        return bool(self.meta)

    def has(self, pose):
        return pose in self.meta

    def _image(self, pose, flip, scale=1.0):
        key = (pose, flip, scale)
        if key not in self.cache:
            m = self.meta[pose]
            img = self._outlined(pygame.image.load(sprite_path(m['file'])).convert_alpha())
            if flip:
                img = pygame.transform.flip(img, True, False)
            if scale != 1.0:
                img = pygame.transform.scale(img, (round(img.get_width() * scale), round(img.get_height() * scale)))
            self.cache[key] = img
        return self.cache[key]

    def placed(self, pose, foot_x, foot_y, face=1, scale=1.0):
        """(imagen, (x, y)) de una pose apoyada en los pies: sirve para efectos que la cortan o la mezclan."""
        if pose not in self.meta:
            pose = next(iter(self.meta))
        m = self.meta[pose]
        img = self._image(pose, face < 0, scale)
        ax = ((m['ax'] if face > 0 else m['w'] - m['ax']) + 1) * scale
        return img, (int(foot_x - ax), int(foot_y - (m['ay'] + 1) * scale))

    @staticmethod
    def _outlined(img):
        """Contorno oscuro de 1 píxel: el personaje se lee sobre cualquier fondo."""
        w, h = img.get_size()
        out = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
        sil = pygame.mask.from_surface(img, 100).to_surface(setcolor=(8, 5, 8, 255), unsetcolor=(0, 0, 0, 0))
        for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
            out.blit(sil, (dx, dy))
        out.blit(img, (1, 1))
        return out

    def draw(self, surface, pose, foot_x, foot_y, face=1, alpha=255, tint=None, scale=1.0, shade=False):
        if pose not in self.meta:
            pose = next((p for p in FALLBACK.get(pose, ()) + ('quieto', 'caminar2', 'caminar1') if p in self.meta),
                        next(iter(self.meta)))
        m = self.meta[pose]
        img = self._image(pose, face < 0, scale)
        ax = ((m['ax'] if face > 0 else m['w'] - m['ax']) + 1) * scale
        if shade:                      # silueta gris del mundo de los vivos
            img = img.copy()
            img.fill((0, 0, 0), special_flags=pygame.BLEND_RGB_MULT)
            img.fill((70, 70, 78), special_flags=pygame.BLEND_RGB_ADD)
            img.set_alpha(alpha)
        elif tint or alpha < 255:
            img = img.copy()
            if tint:
                img.fill(tint, special_flags=pygame.BLEND_RGB_ADD)
            img.set_alpha(alpha)
        surface.blit(img, (int(foot_x - ax), int(foot_y - (m['ay'] + 1) * scale)))
