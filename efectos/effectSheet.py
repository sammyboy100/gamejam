"""Hoja de un efecto de pixel art (imagenes/efectos/<nombre>.png + .json).
Los efectos vienen de pixelfx (github.com/patch-gg/pixelfx, licencia MIT), exportados con la paleta de InCARRY.
El 'pivot' es el punto del efecto que va sobre los pies del personaje (o el suelo)."""
import json
import os
import pygame
from config import IMG_DIR

EFFECT_DIR = os.path.join(IMG_DIR, 'efectos')


class EffectSheet:
    _cache = {}

    @classmethod
    def get(cls, name):
        if name not in cls._cache:
            cls._cache[name] = cls(name)
        return cls._cache[name]

    def __init__(self, name):
        self.name = name
        self.frames = []
        self.frames_flip = []
        self.fps, self.loop, self.pivot = 30, False, (0, 0)
        self.add = False
        meta_path = os.path.join(EFFECT_DIR, name + '.json')
        img_path = os.path.join(EFFECT_DIR, name + '.png')
        if not (os.path.exists(meta_path) and os.path.exists(img_path)) or pygame.display.get_surface() is None:
            return
        try:
            meta = json.load(open(meta_path, encoding='utf-8'))
            sheet = pygame.image.load(img_path).convert_alpha()
        except (pygame.error, OSError, ValueError):
            return
        w, h = meta['size']
        cols = meta['columns']
        for i in range(meta['frames']):
            frame = sheet.subsurface((i % cols * w, i // cols * h, w, h)).copy()
            self.frames.append(frame)
            self.frames_flip.append(pygame.transform.flip(frame, True, False))
        self.fps, self.loop, self.pivot = meta['fps'], meta['loop'], tuple(meta['pivot'])
        self.add = meta.get('blend') == 'add'      # luz sobre fondo negro (videos de Flow): se suma a la escena

    def available(self):
        return bool(self.frames)

    def duration(self):
        return len(self.frames) / self.fps

    def frame_index(self, t):
        """Cuadro que toca en el segundo t; None si el efecto ya terminó."""
        if not self.frames or t < 0:
            return None
        i = int(t * self.fps)
        if self.loop:
            return i % len(self.frames)
        return i if i < len(self.frames) else None

    def draw(self, surface, camera, x, y, t, flip=False, alpha=255):
        """Dibuja el cuadro del segundo t con el pivot sobre el punto (x, y) del mundo."""
        i = self.frame_index(t)
        if i is None:
            return
        sx, sy = camera.to_screen(x, y)
        self.draw_screen(surface, sx, sy, t, flip, alpha)

    def draw_screen(self, surface, sx, sy, t, flip=False, alpha=255):
        """Igual que draw, pero (sx, sy) ya está en la pantalla (sirve para las capas del fondo)."""
        i = self.frame_index(t)
        if i is None:
            return
        img = (self.frames_flip if flip else self.frames)[i]
        px = img.get_width() - self.pivot[0] if flip else self.pivot[0]
        if self.add:
            if alpha < 255:
                img = img.copy()
                img.fill((alpha, alpha, alpha), special_flags=pygame.BLEND_RGB_MULT)
            surface.blit(img, (sx - px, sy - self.pivot[1]), special_flags=pygame.BLEND_RGB_ADD)
            return
        if alpha < 255:
            img = img.copy()
            img.set_alpha(alpha)
        surface.blit(img, (sx - px, sy - self.pivot[1]))
