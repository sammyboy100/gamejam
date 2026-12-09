"""Hojas de coca. Inkarry lleva una chuspa (bolsita andina) con cargas de coca: al mascarla ([H])
recupera vida. Los enemigos a veces sueltan un kintu (tres hojas atadas) que devuelve una carga."""
import math
import os
import pygame
from config import GROUND, GOLD, CARMINE, INK, IMG_DIR
from config import sprite_path

COCA_MAX = 3            # cargas de la chuspa
CHEW_TIME = 0.8         # segundos que tarda en mascar (queda expuesto)
CHEW_HEAL = 35          # vida que devuelve una carga
FULL_HEAL = 10          # si la chuspa está llena, la hoja cura un poco
LEAF = (70, 120, 50)
LEAF_LIGHT = (120, 170, 80)
_imgs = {}


def _load(name):
    """Imágenes del kintu: sprites/kintu1-4 (hoja en el suelo), ui/kintu_lleno, kintu_vacio, chuspa."""
    if name not in _imgs:
        _imgs[name] = None
        folder = 'sprites' if name[-1].isdigit() else 'ui'
        path = sprite_path(name + '.png') if folder == 'sprites' else os.path.join(IMG_DIR, folder, name + '.png')
        if os.path.exists(path) and pygame.display.get_surface() is not None:
            try:
                _imgs[name] = pygame.image.load(path).convert_alpha()
            except pygame.error:
                pass
    return _imgs[name]


def sprite(t=0.0, seed=0.0):
    """Cuadro del kintu en el suelo: casi siempre quieto y cada tanto un brillo cruza las tres hojas."""
    cycle = (t + seed) % 1.8
    n = 1 if cycle < 1.2 else 2 + min(2, int((cycle - 1.2) / 0.2))
    return _load(f'kintu{n}') or _load('kintu1')


def draw_leaves(surface, cx, cy, size=1.0, dim=False):
    """Tres hojas de coca en abanico atadas con un hilo rojo (dibujo de respaldo e ícono del HUD)."""
    icon = _load('kintu_vacio' if dim else 'kintu_lleno') if size < 1.0 else sprite()
    if icon:
        surface.blit(icon, (int(cx) - icon.get_width() // 2, int(cy) - icon.get_height() // 2))
        return
    col, light = ((52, 52, 48), (70, 70, 64)) if dim else (LEAF, LEAF_LIGHT)
    for ang in (-0.5, 0.0, 0.5):
        tip = (cx + math.sin(ang) * 6 * size, cy - math.cos(ang) * 6 * size)
        base = (cx, cy + 3 * size)
        mid_l = (cx + math.sin(ang - 0.5) * 3 * size, cy - math.cos(ang - 0.5) * 3 * size)
        mid_r = (cx + math.sin(ang + 0.5) * 3 * size, cy - math.cos(ang + 0.5) * 3 * size)
        pygame.draw.polygon(surface, col, [base, mid_l, tip, mid_r])
        pygame.draw.line(surface, light, base, tip, 1)
    pygame.draw.circle(surface, (40, 40, 36) if dim else CARMINE, (int(cx), int(cy + 3 * size)), max(1, int(1.5 * size)))


class CocaLeaf:
    """Kintu de coca que suelta un enemigo: salta, cae al suelo y espera un rato."""
    LIFE = 9.0

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.vy = -110.0
        self.t = 0.0
        self.taken = False

    def rect(self):
        return pygame.Rect(int(self.x - 7), int(self.y - 14), 14, 14)

    def update(self, dt, world):
        self.t += dt
        floor = GROUND
        for pl in world.active_platforms():
            if pl.x <= self.x <= pl.x + pl.w and self.y <= pl.y + 2 and pl.y < floor:
                floor = pl.y
        self.vy = min(400.0, self.vy + 700 * dt)
        self.y = min(floor, self.y + self.vy * dt)
        if self.y >= floor:
            self.vy = 0.0

    def done(self):
        return self.taken or self.t >= self.LIFE

    def draw(self, surface, camera, t):
        left = self.LIFE - self.t
        if left < 2.5 and int(t * 8) % 2:        # parpadea antes de desaparecer
            return
        sx, sy = camera.to_screen(self.x, self.y - 8 + math.sin(t * 3 + self.x) * 1.5)
        from tambo import soft_glow
        soft_glow(surface, int(sx), int(sy), 12, 12, (60, 90, 30), 0.7)
        img = sprite(t, self.x * 0.01)
        if img:
            surface.blit(img, (int(sx) - img.get_width() // 2, int(sy) - img.get_height() // 2))
        else:
            draw_leaves(surface, sx, sy)
