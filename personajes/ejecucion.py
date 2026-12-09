"""Ejecución ("penitencia"): Inkarry ata al enemigo aturdido con las cuerdas del quipu y lo anuda hasta la muerte.
Dura menos de un segundo: lanzar las cuerdas, apretar los nudos y el golpe final."""
import math
import random
from config import GOLD, BONE, OCHRE, CARMINE, CARMINE_LIGHT, INK
import pygame

LASH = 0.28         # las cuerdas llegan al enemigo
TIGHTEN = 0.58      # aprietan los nudos
TOTAL = 0.95        # termina todo
CORDS = (BONE, OCHRE, CARMINE, BONE)


class EjecucionFx:
    def __init__(self, enemy, player):
        self.e, self.p = enemy, player
        self.t = 0.0
        self.killed = False

    def done(self):
        return self.t >= TOTAL

    def update(self, dt, world):
        self.t += dt
        p, e = self.p, self.e
        if not e.alive:
            self.t = TOTAL
            return
        e.vx = 0
        if hasattr(e, 'state') and e.state != 'stagger':
            e.set_state('stagger', 1.0)
        if self.t >= TIGHTEN and not self.killed:
            self.killed = True
            world.finish_execution(e)

    def draw(self, surface, camera, t):
        p, e = self.p, self.e
        if self.killed and not e.alive:
            self._ring(surface, camera)
            return
        hx, hy = camera.to_screen(p.x + p.face * 18, p.y - 34)
        ex, ey = camera.to_screen(e.x, e.y - e.h * 0.55)
        reach = min(1.0, self.t / LASH)
        tight = max(0.0, min(1.0, (self.t - LASH) / (TIGHTEN - LASH)))
        for i, col in enumerate(CORDS):
            pts = []
            for k in range(9):
                u = k / 8 * reach
                x = hx + (ex - hx) * u
                y = hy + (ey - hy) * u
                wave = math.sin(self.t * 24 + k * 1.1 + i * 1.7) * (5 - tight * 4) * (1 - abs(2 * u - 1) * 0.3)
                pts.append((x, y + wave + (i - 1.5) * 2))
            if len(pts) > 1:
                pygame.draw.lines(surface, col, False, pts, 2)
            for k in (3, 6):
                pygame.draw.rect(surface, INK, (int(pts[k][0]) - 1, int(pts[k][1]) - 1, 2, 2))
        if reach >= 1.0:           # las cuerdas dan vueltas y se aprietan alrededor del cuerpo
            for i, col in enumerate(CORDS):
                for turn in range(3):
                    r = (e.w * 0.9) * (1.0 - 0.55 * tight)
                    yy = ey + (turn - 1) * 11 + (i - 1.5) * 2
                    pygame.draw.ellipse(surface, col, (int(ex - r), int(yy - 3), int(r * 2), 6), 1)
            if tight > 0.6 and int(self.t * 30) % 2:
                pygame.draw.circle(surface, GOLD, (int(ex), int(ey)), int(3 + tight * 6), 1)

    def _ring(self, surface, camera):
        k = (self.t - TIGHTEN) / (TOTAL - TIGHTEN)
        ex, ey = camera.to_screen(self.e.x, self.e.y - self.e.h * 0.55)
        r = int(8 + 46 * k)
        if k < 1:
            pygame.draw.circle(surface, GOLD, (int(ex), int(ey)), r, max(1, int(4 * (1 - k))))
            pygame.draw.circle(surface, BONE, (int(ex), int(ey)), max(1, r // 2), 1)
