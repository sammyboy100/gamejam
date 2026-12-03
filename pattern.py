"""Patrones de Conway: figuras de personas que se colocan juntas."""


class Pattern:
    name = 'Patrón'
    cost = 1

    def __init__(self, cells):
        self.cells = [tuple(c) for c in cells]

    @staticmethod
    def from_text(lines, alive='O'):
        return [(r, c) for r, row in enumerate(lines) for c, ch in enumerate(row) if ch == alive]

    @property
    def height(self):
        return max(r for r, _ in self.cells) + 1

    @property
    def width(self):
        return max(c for _, c in self.cells) + 1

    def mirror(self, rows=False, cols=False):
        h, w = self.height, self.width
        self.cells = [((h - 1 - r) if rows else r, (w - 1 - c) if cols else c) for r, c in self.cells]
        return self

    def at(self, r, c):
        """Casillas del patrón con su esquina superior izquierda en (r, c)."""
        return [(r + a, c + b) for a, b in self.cells]
