"""Un rumor lanzado por una huaca o un soldado: una brasa que susurra. Viaja en arco o recta y se puede desviar con el quipu.
Si existen imagenes/sprites/rumor_bala_1..3.png (y rumor_alto_1..3.png) se usan; si no, se dibuja en código."""
import math
import os
import pygame
from config import CARMINE, CARMINE_LIGHT, BONE, INK, GOLD, IMG_DIR
from config import sprite_path

_SPR = {}


def _frames(prefix):
    """Cuadros del sprite (miran a la derecha) o None si faltan."""
    if prefix not in _SPR:
        frames = []
        if pygame.display.get_surface():
            for i in (1, 2, 3):
                path = sprite_path(f'{prefix}_{i}.png')
                if os.path.exists(path):
                    try:
                        frames.append(pygame.image.load(path).convert_alpha())
                    except pygame.error:
                        pass
        _SPR[prefix] = frames or None
    return _SPR[prefix]


def _px(surface, color, x, y, w=1, h=1):
    surface.fill(color, (int(x), int(y), w, h))


def draw_rumor(surface, sx, sy, d, t, big=False, long_trail=False):
    """Un rumor en píxeles: brasa carmesí con cola de ceniza (pequeño) o llama negra con núcleo carmesí (grande)."""
    frames = _frames('rumor_alto' if big else 'rumor_bala')
    if frames:
        img = frames[int(t * 12) % len(frames)]
        if d < 0:
            img = pygame.transform.flip(img, True, False)
        surface.blit(img, (sx - img.get_width() // 2, sy - img.get_height() // 2))
        return
    n = 9 if long_trail else (7 if big else 6)
    for i in range(1, n):                      # estela de ceniza y brasas que se apagan
        wob = math.sin(t * 16 + i * 1.7) * (1.6 if big else 1.0)
        x = sx - d * (i * (4 if big else 3) + (3 if big else 2))
        c = (CARMINE if i < 3 else (96, 18, 30) if i < 5 else (44, 30, 36))
        s = max(1, (3 if big else 2) - i // 3)
        _px(surface, c, x - s // 2, sy + wob - s // 2, s, s)
    if big:                                    # llama negra con forma de calavera
        r = pygame.Rect(0, 0, 11, 10)
        r.center = (sx, sy)
        pygame.draw.ellipse(surface, INK, r)
        pygame.draw.ellipse(surface, CARMINE, r, 1)
        _px(surface, CARMINE, sx - 3, sy - 1, 6, 4)                 # núcleo
        _px(surface, CARMINE_LIGHT, sx - 3 + d, sy - 3, 2, 2)       # cuencas
        _px(surface, CARMINE_LIGHT, sx + 1 + d, sy - 3, 2, 2)
        _px(surface, BONE, sx - 1, sy + 2, 3, 1)                    # dientes
        for k, ox in enumerate((-3, 0, 3)):                         # lenguas de fuego
            h = 2 + int((math.sin(t * 14 + k * 2.1) + 1) * 1.6)
            _px(surface, CARMINE if k != 1 else CARMINE_LIGHT, sx + ox - 1, sy - 5 - h, 2, h)
    else:                                      # brasa en forma de lágrima con bocas que susurran
        pygame.draw.circle(surface, CARMINE, (sx, sy), 3)
        pygame.draw.polygon(surface, (120, 14, 30), [(sx - d * 2, sy - 2), (sx - d * 8, sy), (sx - d * 2, sy + 2)])
        _px(surface, CARMINE_LIGHT, sx - 1, sy - 1, 2, 2)
        if int(t * 12) % 2:
            _px(surface, BONE, sx, sy, 1, 1)
        _px(surface, BONE, sx - d * 5, sy + (1 if int(t * 8) % 2 else -2), 1, 1)    # bocas pálidas en la cola
        _px(surface, GOLD, sx - d * (3 + int(t * 20) % 4), sy - 2, 1, 1)          # chispas


class Bullet:
    def __init__(self, x, y, vx, vy, flat=False, kind='fuego'):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.kind = kind          # 'fuego', 'onda' (a ras de suelo) o 'rayo' (a la altura del pecho)
        self.flat = flat          # poder alto: va recto a la altura del pecho, hay que agacharse
        self.alive = True
        self.life = 4.0

    def rect(self):
        return pygame.Rect(int(self.x - 5), int(self.y - 5), 10, 10)

    def update(self, dt, ground):
        self.life -= dt
        if self.life <= 0:
            self.alive = False
        if not self.flat:
            self.vy += 450 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.y >= ground:
            self.alive = False

    def draw(self, surface, camera, t=None):
        sx, sy = camera.to_screen(self.x, self.y)
        t = pygame.time.get_ticks() / 1000.0 if t is None else t
        d = 1 if self.vx >= 0 else -1
        if self.kind == 'onda':   # onda oscura que corre por el suelo: hay que saltarla
            for i in range(5):
                h = 10 - i * 2
                pygame.draw.line(surface, (120, 60, 160) if i else (200, 150, 230),
                                 (int(sx - self.vx * 0.02 * i), sy + 5), (int(sx - self.vx * 0.02 * i), sy + 5 - h), 2)
            return
        if self.kind == 'rayo':   # rumor largo a la altura del pecho
            draw_rumor(surface, sx, sy, d, t, big=True, long_trail=True)
            return
        draw_rumor(surface, sx, sy, d, t, big=self.flat)
