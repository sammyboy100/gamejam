"""Tambo-quipu: una posta inca que guarda tu camino. Con E anudas un nudo en el quipu del tambo:
el progreso queda guardado (si caes, vuelves aquí) y recuperas algo de vida y Kallpa. Solo una vez por tambo.
Si existen imagenes/sprites/tambo.json (poses 'apagado' y 'encendido') se usan; si no, se dibuja en código."""
import math
import pygame
from config import GROUND, GOLD, BONE, OCHRE, INK, CARMINE, STONE, STONE_DARK
from spriteSheet import SpriteSheet

HEAL_KNOTS = 35
HEAL_KALLPA = 40
REACH = 50


_GLOWS = {}


def soft_glow(surface, cx, cy, rx, ry, color, strength=1.0):
    """Resplandor aditivo con degradado (círculos concéntricos, sin borde duro)."""
    key = (rx, ry, color, round(strength, 2))
    g = _GLOWS.get(key)
    if g is None:
        g = pygame.Surface((rx * 2, ry * 2))
        steps = 9
        for i in range(steps):
            k = ((i + 1) / steps) ** 2.2 * strength            # el centro es lo más brillante
            c = tuple(int(v * k) for v in color)
            f = 1 - i / steps
            pygame.draw.ellipse(g, c, (int(rx - rx * f), int(ry - ry * f), int(rx * 2 * f), int(ry * 2 * f)))
        _GLOWS[key] = g
    surface.blit(g, (cx - rx, cy - ry), special_flags=pygame.BLEND_RGB_ADD)


class Tambo:
    def __init__(self, x):
        self.x = x
        self.lit = False
        self.t_lit = 0.0
        self.sprites = SpriteSheet('tambo')

    def near(self, player):  # el tambo mide ~95 px de ancho
        return abs(player.x - self.x) < REACH and abs(player.y - GROUND) < 40

    def light(self):
        self.lit = True
        self.t_lit = 0.0

    def update(self, dt):
        if self.lit:
            self.t_lit += dt

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, GROUND)
        if self.sprites.available() and self.sprites.has('encendido') and self.sprites.has('apagado'):
            self.sprites.draw(surface, 'encendido' if self.lit else 'apagado', sx, sy, 1)
        else:
            self._draw_code(surface, sx, sy, t)
        if self.lit:
            soft_glow(surface, sx + 6, sy - 22, 56, 36, (150, 96, 30), 0.55 + 0.12 * math.sin(t * 7))

    def _draw_code(self, surface, sx, sy, t):
        # choza de adobe con techo de ichu y puerta trapezoidal inca
        pygame.draw.rect(surface, (70, 52, 42), (sx - 22, sy - 26, 44, 26))
        pygame.draw.rect(surface, STONE_DARK, (sx - 22, sy - 26, 44, 26), 1)
        pygame.draw.polygon(surface, (122, 98, 58), [(sx - 29, sy - 25), (sx + 29, sy - 25), (sx + 16, sy - 45), (sx - 16, sy - 45)])
        for k in range(-24, 26, 6):
            pygame.draw.line(surface, (92, 72, 44), (sx + k, sy - 26), (sx + k // 2, sy - 44), 1)
        pygame.draw.polygon(surface, INK, [(sx - 7, sy), (sx + 7, sy), (sx + 5, sy - 18), (sx - 5, sy - 18)])
        # hogar de piedras
        for k in (-40, -34, -28):
            pygame.draw.rect(surface, STONE, (sx + k, sy - 4, 5, 4))
        if self.lit:
            f = int(math.sin(t * 13) * 2)
            pygame.draw.polygon(surface, CARMINE, [(sx - 40, sy - 4), (sx - 28, sy - 4), (sx - 34 + f, sy - 18)])
            pygame.draw.polygon(surface, GOLD, [(sx - 37, sy - 4), (sx - 31, sy - 4), (sx - 34 - f, sy - 14)])
        # viga con el quipu colgando
        pygame.draw.line(surface, (92, 64, 40), (sx + 26, sy - 46), (sx + 62, sy - 46), 2)
        pygame.draw.line(surface, (92, 64, 40), (sx + 28, sy - 46), (sx + 28, sy), 2)
        pygame.draw.line(surface, (92, 64, 40), (sx + 60, sy - 46), (sx + 60, sy), 2)
        for i in range(7):
            x = sx + 32 + i * 4
            ln = 14 + (i * 5) % 9
            pygame.draw.line(surface, OCHRE if i % 2 else (150, 130, 100), (x, sy - 45), (x, sy - 45 + ln), 1)
            surface.fill(BONE if not self.lit else (GOLD if i % 2 else (255, 236, 190)), (x - 1, sy - 45 + ln - 5, 3, 2))
        if self.lit:   # el nudo recién atado brilla
            k = max(0.0, 1.0 - self.t_lit / 1.2)
            if k > 0:
                pygame.draw.circle(surface, GOLD, (sx + 46, sy - 30), int(3 + 8 * k), 1)
