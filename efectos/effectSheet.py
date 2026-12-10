"""Hoja de un efecto de pixel art (imagenes/efectos/<nombre>.png + .json).
Los efectos vienen de pixelfx (github.com/patch-gg/pixelfx, licencia MIT), exportados con la paleta de InCARRY.
El 'pivot' es el punto del efecto que va sobre los pies del personaje (o el suelo)."""
import json
import os
import pygame
from config import IMG_DIR

EFFECT_DIR = os.path.join(IMG_DIR, 'efectos')
UNUSED = {'sol_inti', 'rayos_luz'}      # ya no se usan en ningún nivel: no se precargan


class EffectSheet:
    _cache = {}

    @classmethod
    def get(cls, name):
        if name not in cls._cache:
            cls._cache[name] = cls(name)
        return cls._cache[name]

    @classmethod
    def warm_jobs(cls):
        return [lambda n=f[:-5]: cls.get(n) for f in sorted(os.listdir(EFFECT_DIR))
                if f.endswith('.json') and f[:-5] not in UNUSED]

    @classmethod
    def warm_all(cls):
        """Carga todos los efectos al empezar: si se cargan en el primer golpe, la versión web se traba."""
        for f in os.listdir(EFFECT_DIR):
            if f.endswith('.json') and f[:-5] not in UNUSED:
                cls.get(f[:-5])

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
        self.size = (w, h)
        cols = meta['columns']
        # Cada cuadro se guarda recortado a lo que tiene dibujado (la mayor parte de la hoja es transparente)
        # y la versión volteada se hace solo si alguien la pide: así los efectos ocupan mucha menos memoria,
        # que en la versión web era lo que más trababa el juego.
        self.offs = []
        for i in range(meta['frames']):
            frame = sheet.subsurface((i % cols * w, i // cols * h, w, h))
            box = frame.get_bounding_rect(1)
            if box.w == 0 or box.h == 0:
                box = pygame.Rect(0, 0, 1, 1)
            self.frames.append(frame.subsurface(box).copy())
            self.offs.append((box.x, box.y))
            self.frames_flip.append(None)
        self.fps, self.loop, self.pivot = meta['fps'], meta['loop'], tuple(meta['pivot'])
        self.add = meta.get('blend') == 'add'      # luz sobre fondo negro (videos de Flow): se suma a la escena

    def available(self):
        return bool(self.frames)

    def full(self, i):
        """El cuadro i entero, del tamaño original de la hoja (para capas que cubren toda la pantalla)."""
        img = pygame.Surface(self.size, pygame.SRCALPHA)
        img.blit(self.frames[i], self.offs[i])
        return img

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
        if flip:
            img = self.frames_flip[i]
            if img is None:
                img = self.frames_flip[i] = pygame.transform.flip(self.frames[i], True, False)
            dx = self.size[0] - self.offs[i][0] - img.get_width()
            px = self.size[0] - self.pivot[0]
        else:
            img = self.frames[i]
            dx = self.offs[i][0]
            px = self.pivot[0]
        sx, sy = sx + dx, sy + self.offs[i][1]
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
