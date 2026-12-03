"""El pueblo como tablero del Juego de la Vida de Conway, con varios rumores (colores).

Reglas (B3/S23):
  - Nace un creyente si exactamente 3 vecinos creen algo  -> 三人成虎
  - Sigue creyendo con 2 o 3 vecinos creyentes
  - Olvida con menos de 2 (nadie se lo repite) o más de 3 (suena falso)
El recién nacido cree el rumor de la mayoría de sus 3 vecinos.
Si los 3 son de rumores distintos nace la DUDA (color 5).
"""
import numpy as np
from config import COLS, ROWS

DOUBT = 5
EMPTY_HOUSE = 1   # casa vacía: nunca cree nada
TRUTH = 2         # desmentido (真): nunca cree nada


class Board:
    def __init__(self, cols=COLS, rows=ROWS):
        self.cols = cols
        self.rows = rows
        self.grid = np.zeros((rows, cols), np.uint8)
        self.fixed = np.zeros((rows, cols), np.uint8)
        self.generation = 0
        self.history = []

    # ---------- edición ----------
    def clear(self):
        self.grid[:] = 0
        self.generation = 0
        self.history = []

    def clear_fixed(self, kind=None):
        if kind is None:
            self.fixed[:] = 0
        else:
            self.fixed[self.fixed == kind] = 0

    def inside(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def place(self, cells, color):
        """Coloca creyentes de un color. Devuelve las casillas que sí se ocuparon."""
        placed = []
        for r, c in cells:
            if self.inside(r, c) and not self.fixed[r, c]:
                self.grid[r, c] = color
                placed.append((r, c))
        return placed

    def set_fixed(self, r, c, kind):
        self.fixed[r, c] = kind
        if kind:
            self.grid[r, c] = 0

    def count_fixed(self, kind):
        return int(np.count_nonzero(self.fixed == kind))

    def copy(self):
        other = Board(self.cols, self.rows)
        other.grid = self.grid.copy()
        other.fixed = self.fixed.copy()
        other.generation = self.generation
        return other

    # ---------- simulación ----------
    @staticmethod
    def neighbours(mask):
        """Cuenta vecinos vivos (8 direcciones) sin envolver los bordes."""
        p = np.pad(mask.astype(np.uint8), 1)
        return (p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:] +
                p[1:-1, :-2] + p[1:-1, 2:] +
                p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:])

    def step(self):
        """Avanza una generación. Devuelve la máscara de nacimientos."""
        self.history.append(self.grid.copy())
        if len(self.history) > 400:
            self.history.pop(0)
        g = self.grid
        alive = g > 0
        total = self.neighbours(alive)
        survive = alive & ((total == 2) | (total == 3))
        birth = (~alive) & (total == 3) & (self.fixed == 0)
        color = np.full(g.shape, DOUBT, np.uint8)
        for k in range(1, 6):
            color[self.neighbours(g == k) >= 2] = k
        new = np.zeros_like(g)
        new[survive] = g[survive]
        new[birth] = color[birth]
        new[self.fixed > 0] = 0
        self.grid = new
        self.generation += 1
        return birth

    def back(self):
        if not self.history:
            return False
        self.grid = self.history.pop()
        self.generation -= 1
        return True

    # ---------- consultas ----------
    def count(self, color=None):
        if color is None:
            return int(np.count_nonzero(self.grid))
        return int(np.count_nonzero(self.grid == color))

    def colors_in(self, zone):
        sub = self.grid[zone.r:zone.r + zone.h, zone.c:zone.c + zone.w]
        return set(int(v) for v in np.unique(sub) if v)

    def take_zone(self, zone):
        """Devuelve los colores presentes en la zona y la vacía (el rey 'escuchó')."""
        colors = self.colors_in(zone)
        self.grid[zone.r:zone.r + zone.h, zone.c:zone.c + zone.w] = 0
        return colors

    def distance_to(self, color, zone):
        """Distancia (en casillas) del creyente de 'color' más cercano a la zona."""
        rs, cs = np.nonzero(self.grid == color)
        if len(rs) == 0:
            return 99
        dr = np.maximum(np.maximum(zone.r - rs, rs - (zone.r + zone.h - 1)), 0)
        dc = np.maximum(np.maximum(zone.c - cs, cs - (zone.c + zone.w - 1)), 0)
        return int(np.min(np.maximum(dr, dc)))
