"""Planeador (glider): 5 personas que viajan en diagonal, una casilla cada 4 generaciones."""
from pattern import Pattern


class Glider(Pattern):
    name = 'Planeador'
    cost = 1
    BASE = [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]   # viaja hacia abajo a la derecha

    def __init__(self, dr=1, dc=1):
        super().__init__(self.BASE)
        self.dr, self.dc = dr, dc
        self.mirror(rows=dr < 0, cols=dc < 0)

    def path(self, r, c, steps=34):
        """Recorrido aproximado del centro del planeador."""
        y, x = r + 1, c + 1
        points = []
        for _ in range(steps):
            points.append((y, x))
            y += self.dr
            x += self.dc
        return points
