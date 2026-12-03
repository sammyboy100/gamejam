"""Cañón de planeadores de Gosper: la 'fábrica de chismes'. Lanza un planeador cada 30 generaciones."""
from pattern import Pattern


class GliderGun(Pattern):
    name = 'Cañón de chismes'
    BASE = ['........................O...........',
            '......................O.O...........',
            '............OO......OO............OO',
            '...........O...O....OO............OO',
            'OO........O.....O...OO..............',
            'OO........O...O.OO....O.O...........',
            '..........O.....O.......O...........',
            '...........O...O....................',
            '............OO......................']

    def __init__(self):
        super().__init__(Pattern.from_text(self.BASE))
