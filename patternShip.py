"""Nave ligera (LWSS): viaja en línea recta, dos veces más rápido que el planeador."""
from pattern import Pattern


class Ship(Pattern):
    name = 'Nave'
    cost = 2
    BASE = ['.O..O', 'O....', 'O...O', 'OOOO.']   # así viaja hacia la izquierda

    def __init__(self, dc=-1, flip_rows=False):
        super().__init__(Pattern.from_text(self.BASE))
        self.dc = dc
        self.mirror(rows=flip_rows, cols=dc > 0)
