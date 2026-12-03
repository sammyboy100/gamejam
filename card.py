"""Cartas de figuras del modo historia: lo que el jugador coloca de un solo clic."""
from patternGlider import Glider

CARD_INFO = {
    'person': ('Persona', '人', 'Una sola persona. Para dibujar tus propias formas.'),
    'block': ('Bloque', '口', '4 personas en cuadrado: un rumor que nunca muere.'),
    'glider': ('Planeador', '行', '5 personas que caminan en diagonal.'),
    'truth': ('Desmentido', '真', 'Alguien que nunca cree nada. Frena los chismes.'),
}


class Card:
    def __init__(self, kind, glider_dir='dr'):
        self.kind = kind
        self.name, self.char, self.description = CARD_INFO[kind]
        self.glider = Glider(1, -1 if glider_dir == 'dl' else 1) if kind == 'glider' else None

    def cells(self, r, c):
        """Casillas de la figura con su centro aproximado en (r, c)."""
        if self.kind in ('person', 'truth'):
            return [(r, c)]
        if self.kind == 'block':
            return [(r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1)]
        return self.glider.at(r - 1, c - 1)

    def path(self, r, c, board, goal):
        """Guía del planeador: (puntos, estado) con estado 'hit' (llega), 'wall' (choca) o 'miss' (se pierde)."""
        if not self.glider or goal is None:
            return [], None
        y, x = r, c
        dr, dc = self.glider.dr, self.glider.dc
        points = []
        for _ in range(40):
            points.append((y, x))
            if goal.r - 1 <= y <= goal.r + goal.h and goal.c - 1 <= x <= goal.c + goal.w:
                return points, 'hit'
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if board.inside(y + a, x + b) and board.fixed[y + a, x + b] == 1:
                        return points, 'wall'
            y, x = y + dr, x + dc
            if not board.inside(y, x):
                return points, 'miss'
        return points, 'miss'
