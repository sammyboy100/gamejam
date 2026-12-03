"""Jugador del Modo Versus: un rumor de color que lanza figuras desde su esquina."""
import math
import pygame
from config import VERSUS_COLORS, VERSUS_NAMES, CELL
from patternGlider import Glider
from patternShip import Ship
from zone import Zone

KING = Zone(10, 18, 4, 4)
MAX_ENERGY = 4
RECHARGE = 1.8       # segundos por punto de energía


def dist_to_king(r, c):
    return max(max(10 - r, r - 13, 0), max(18 - c, c - 21, 0))


class Player:
    SETUP = {   # cuadrante (fila, col) y dirección hacia el rey
        1: ((0, 0), (1, 1)), 2: ((0, 20), (1, -1)), 3: ((12, 0), (-1, 1)), 4: ((12, 20), (-1, -1))}
    KEYS = {
        1: {'up': [pygame.K_w], 'down': [pygame.K_s], 'left': [pygame.K_a], 'right': [pygame.K_d], 'stamp': [pygame.K_q], 'cycle': [pygame.K_e]},
        2: {'up': [pygame.K_UP], 'down': [pygame.K_DOWN], 'left': [pygame.K_LEFT], 'right': [pygame.K_RIGHT], 'stamp': [pygame.K_RETURN], 'cycle': [pygame.K_RSHIFT]},
        3: {'up': [pygame.K_i], 'down': [pygame.K_k], 'left': [pygame.K_j], 'right': [pygame.K_l], 'stamp': [pygame.K_u], 'cycle': [pygame.K_o]},
        4: {'up': [pygame.K_t, pygame.K_KP8], 'down': [pygame.K_g, pygame.K_KP5, pygame.K_KP2], 'left': [pygame.K_f, pygame.K_KP4],
            'right': [pygame.K_h, pygame.K_KP6], 'stamp': [pygame.K_r, pygame.K_KP0], 'cycle': [pygame.K_y, pygame.K_KP_PLUS]}}
    HELP = {1: 'W A S D · Q lanza · E cambia · o el mouse', 2: 'Flechas · Enter lanza · Shift der. cambia',
            3: 'I J K L · U lanza · O cambia', 4: 'T F G H · R lanza · Y cambia'}
    is_cpu = False

    def __init__(self, number):
        self.number = number
        self.name = VERSUS_NAMES[number]
        self.color = VERSUS_COLORS[number]
        (self.qr, self.qc), (self.dr, self.dc) = self.SETUP[number]
        self.patterns = [Glider(self.dr, self.dc), Ship(self.dc, flip_rows=self.dr < 0)]
        self.pattern_i = 0
        self.score = 0
        self.energy = 2.0
        self.cool = 0.0
        self.repeat = 0.0
        self.r = self.qr + (2 if self.dr > 0 else 7)
        self.c = self.qc + (3 if self.dc > 0 else 14)

    @property
    def pattern(self):
        return self.patterns[self.pattern_i]

    # ---------- reglas de colocación ----------
    def valid(self, r, c, pattern=None):
        p = pattern or self.pattern
        for a in range(p.height):
            for b in range(p.width):
                rr, cc = r + a, c + b
                if not (self.qr <= rr < self.qr + 12 and self.qc <= cc < self.qc + 20) or dist_to_king(rr, cc) < 5:
                    return False
        return True

    def path(self, r, c, pattern=None):
        """Puntos de la guía y si la figura llega al rey."""
        p = pattern or self.pattern
        if isinstance(p, Glider):
            pts = []
            for y, x in p.path(r, c):
                pts.append((y, x))
                if 9 <= y <= 14 and 17 <= x <= 22:
                    return pts, True
                if not (0 <= y < 24 and 0 <= x < 40):
                    break
            return pts, False
        hit = (6 <= r <= 8) if self.dr > 0 else (12 <= r <= 14)
        pts, x = [], c + 2
        for _ in range(34):
            pts.append((r + 1.5, x))
            if hit and 18 <= x <= 21:
                break
            x += self.dc
            if not 0 <= x < 40:
                break
        return pts, hit

    def clamp(self):
        p = self.pattern
        self.r = max(self.qr, min(self.qr + 12 - p.height, self.r))
        self.c = max(self.qc, min(self.qc + 20 - p.width, self.c))

    def cycle(self):
        self.pattern_i = (self.pattern_i + 1) % len(self.patterns)
        self.clamp()

    def stamp(self, board):
        p = self.pattern
        if self.energy < p.cost or not self.valid(self.r, self.c):
            return False
        self.energy -= p.cost
        board.place(p.at(self.r, self.c), self.number)
        return True

    # ---------- turno ----------
    def action_for(self, key):
        for action, keys in self.KEYS[self.number].items():
            if key in keys:
                return action
        return None

    def update(self, dt, board):
        self.energy = min(MAX_ENERGY, self.energy + dt / RECHARGE)
        self.cool = max(0.0, self.cool - dt)
        self.repeat -= dt
        if self.repeat <= 0:   # movimiento con teclas mantenidas, como el Player del Galaga
            keys = pygame.key.get_pressed()
            k = self.KEYS[self.number]
            moved = False
            for action, (ddr, ddc) in (('up', (-1, 0)), ('down', (1, 0)), ('left', (0, -1)), ('right', (0, 1))):
                if any(keys[x] for x in k[action]):
                    self.r += ddr
                    self.c += ddc
                    moved = True
            if moved:
                self.clamp()
                self.repeat = 0.09

    def draw_cursor(self, screen, ox, oy, t):
        p = self.pattern
        ok = self.valid(self.r, self.c)
        affordable = self.energy >= p.cost
        pts, hit = self.path(self.r, self.c)
        if ok:
            for i, (y, x) in enumerate(pts):
                if i % 2:
                    pygame.draw.circle(screen, self.color if hit else (190, 180, 160),
                                       (int(ox + x * CELL + CELL / 2), int(oy + y * CELL + CELL / 2)), 4 if hit else 3)
        pulse = 0.6 + 0.4 * math.sin(t * 6)
        cell_s = pygame.Surface((CELL - 4, CELL - 4), pygame.SRCALPHA)
        cell_s.fill((*self.color, int(200 * pulse) if ok and affordable else 60))
        for a, b in p.at(self.r, self.c):
            screen.blit(cell_s, (ox + b * CELL + 2, oy + a * CELL + 2))
        frame = pygame.Rect(ox + self.c * CELL - 3, oy + self.r * CELL - 3, p.width * CELL + 6, p.height * CELL + 6)
        pygame.draw.rect(screen, self.color, frame, 2, border_radius=4)
