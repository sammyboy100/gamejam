"""Lo que pasa cuando decides sobre una huaca vencida.
Purificada: el carmesí se apaga, la piedra se aclara, salen destellos dorados y brotan flores de la montaña.
Destruida: se parte en fragmentos que caen y se vuelven polvo."""
import math
import random
import pygame
from config import GOLD, BONE, INK, CARMINE, STONE, STONE_DARK, OCHRE
from config import sprite_path

PURIFY_TIME = 2.4
BREAK_TIME = 1.4
FLOWER_COLORS = (BONE, (216, 150, 160), GOLD, (150, 130, 200))
STEM = (70, 96, 58)


_ANIMS = None


def _anims():
    """Animaciones de purificar y destruir (Flow): dos de cada una, se elige al azar."""
    global _ANIMS
    if _ANIMS is None:
        import json, os
        from config import IMG_DIR
        _ANIMS = {}
        path = sprite_path('huaca_fx.json')
        if os.path.exists(path) and pygame.display.get_surface() is not None:
            try:
                meta = json.load(open(path, encoding='utf-8'))
                for name, m in meta.items():
                    frames = [pygame.image.load(sprite_path(f)).convert_alpha() for f in m['frames']]
                    _ANIMS[name] = (frames, m['ax'], m['ay'])
            except (pygame.error, OSError, ValueError):
                _ANIMS = {}
    return _ANIMS


class HuacaFx:
    def __init__(self, huaca, fate):
        self.x, self.y, self.face = huaca.x, huaca.y, huaca.face
        prefix = 'purifica' if fate == 'purificada' else 'destruye'
        options = [v for k, v in sorted(_anims().items()) if k.startswith(prefix)]
        self.anim = random.choice(options) if options else None
        self.sprites = huaca.sprites
        self.fate = fate
        self.t = 0.0
        self.dur = PURIFY_TIME if fate == 'purificada' else BREAK_TIME
        rnd = random.Random(int(self.x))
        self.flowers = [(rnd.randint(-17, 17), rnd.choice(FLOWER_COLORS), rnd.uniform(0.15, 0.7), rnd.randint(5, 9))
                        for _ in range(7)]
        self.chunks = []
        if self.anim:
            self.dur = 2.6 if fate == 'purificada' else 1.8
        if fate == 'destruida' and not self.anim and self.sprites.available() and self.sprites.has('arrodillada'):
            img, (ix, iy) = self.sprites.placed('arrodillada', self.x, self.y, self.face)
            w, h = img.get_size()
            cols, rows = 5, 6
            for cy in range(rows):
                for cx in range(cols):
                    r = pygame.Rect(cx * w // cols, cy * h // rows, w // cols + 1, h // rows + 1)
                    piece = img.subsurface(r.clip(img.get_rect())).copy()
                    px, py = ix + r.x, iy + r.y
                    vx = (px + r.w / 2 - (ix + w / 2)) * 2.4 + rnd.uniform(-14, 14)
                    vy = -rnd.uniform(20, 95) - (rows - cy) * 6
                    self.chunks.append([piece, float(px), float(py), vx, vy])

    def done(self):
        return self.t >= self.dur

    def update(self, dt, world):
        self.t += dt
        if self.fate == 'purificada':
            if random.random() < 0.75:
                world.particles.burst(self.x + random.randint(-9, 9), self.y - random.randint(6, 40), GOLD, 1, 32, up=48)
        else:
            for c in self.chunks:
                c[4] += 520 * dt
                c[1] += c[3] * dt
                c[2] += c[4] * dt
            if self.t < 0.5 and random.random() < 0.9:
                world.particles.burst(self.x + random.randint(-10, 10), self.y - random.randint(4, 36), STONE, 1, 70)

    def _pillar(self, surface, sx, sy, k):
        """Respaldo sin sprites: una estela que pasa de piedra oscura a piedra clara."""
        col = tuple(int(STONE[i] + (BONE[i] - STONE[i]) * k) for i in range(3))
        r = pygame.Rect(sx - 8, sy - 22, 16, 22)
        pygame.draw.rect(surface, col, r)
        pygame.draw.rect(surface, STONE_DARK, r, 1)

    def _beam(self, surface, sx, sy):
        """Columna de luz dorada que baja del cielo sobre la huaca purificada."""
        k = max(0.0, 1 - abs(self.t - 0.35) / 0.9)
        if k <= 0:
            return
        h = sy
        for w, s in ((34, 0.25), (20, 0.5), (8, 1.0)):
            col = (int(160 * k * s), int(120 * k * s), int(40 * k * s))
            layer = pygame.Surface((w, max(1, h)))
            layer.fill(col)
            surface.blit(layer, (sx - w // 2, 0), special_flags=pygame.BLEND_RGB_ADD)
        # anillo dorado que se expande por el suelo
        r = int(10 + self.t * 90)
        if self.t < 1.2:
            a = 1 - self.t / 1.2
            pygame.draw.ellipse(surface, tuple(int(c * a) for c in GOLD), (sx - r, sy - r // 5, r * 2, r // 5 * 2 + 1), 2)

    def _blast(self, surface, sx, sy):
        """Estallido carmesí al destruir: destello y onda de choque."""
        if self.t < 0.18:
            k = 1 - self.t / 0.18
            flash = pygame.Surface(surface.get_size())
            flash.fill((int(120 * k), int(10 * k), int(16 * k)))
            surface.blit(flash, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        if self.t < 0.7:
            a = 1 - self.t / 0.7
            r = int(8 + self.t * 150)
            pygame.draw.ellipse(surface, tuple(int(c * a) for c in CARMINE), (sx - r, sy - 20 - r // 2, r * 2, r), 3)
            pygame.draw.ellipse(surface, tuple(int(c * a * 0.6) for c in INK), (sx - r // 2, sy - r // 6, r, r // 3), 0)

    def _draw_anim(self, surface, sx, sy):
        frames, ax, ay = self.anim
        n = len(frames)
        k = self.t / self.dur
        i = min(n - 1, int(k * n * 1.15))          # el último cuadro se queda un momento
        img = frames[i]
        if self.face < 0:
            img = pygame.transform.flip(img, True, False)
            ax = img.get_width() - ax
        tail = 0.45
        if self.t > self.dur - tail:
            img = img.copy()
            img.set_alpha(int(255 * max(0.0, (self.dur - self.t) / tail)))
        surface.blit(img, (sx - ax, sy - ay))

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, self.y)
        if self.anim:
            if self.fate == 'purificada':
                from tambo import soft_glow
                soft_glow(surface, sx, sy - 30, 36, 44, (140, 100, 34), 0.8 * min(1.0, self.t / 0.6))
            else:
                self._blast(surface, sx, sy)
            self._draw_anim(surface, sx, sy)
            return
        if self.fate == 'purificada':
            self._beam(surface, sx, sy)
            k = min(1.0, self.t / 1.1)                         # de enferma a sana
            fade = 1.0 if self.t < PURIFY_TIME - 0.7 else max(0.0, (PURIFY_TIME - self.t) / 0.7)
            lift = int(max(0.0, self.t - 1.2) * 9)
            if self.sprites.available() and self.sprites.has('sana'):
                a = int(255 * (1 - k))
                if a > 0:
                    self.sprites.draw(surface, 'arrodillada', sx, sy, self.face, alpha=a)
                self.sprites.draw(surface, 'sana', sx, sy - lift, self.face, alpha=int(255 * k * fade))
            else:
                self._pillar(surface, sx, sy - lift, k)
            from tambo import soft_glow
            soft_glow(surface, sx, sy - 30 - lift, 30, 40, (140, 100, 34), 0.9 * min(1.0, self.t / 0.8) * fade)
            for ox, col, start, hgt in self.flowers:           # flores de la montaña que brotan de la base
                g = max(0.0, min(1.0, (self.t - start) / 0.8))
                if g <= 0:
                    continue
                h = int(hgt * g)
                pygame.draw.line(surface, STEM, (sx + ox, sy), (sx + ox, sy - h), 1)
                if g > 0.7:
                    pygame.draw.rect(surface, col, (sx + ox - 1, sy - h - 2, 3, 3))
                    surface.set_at((sx + ox, sy - h - 1), OCHRE)
        else:
            self._blast(surface, sx, sy)
            alpha = int(255 * max(0.0, min(1.0, (self.dur - self.t) / 0.6)))
            if self.chunks:
                for piece, px, py, _, _ in self.chunks:
                    piece.set_alpha(alpha)
                    surface.blit(piece, camera.to_screen(px, py))
            elif self.t < 0.5:
                self._pillar(surface, sx, sy, 0.0)
