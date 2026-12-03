"""La chismosa del acto final: suelta un chisme (planeador) cada cierto número de generaciones."""
from patternGlider import Glider
from zone import Zone


class RumorSpawner:
    def __init__(self, origin, every, color=2):
        self.origin = origin
        self.every = every
        self.color = color
        self.pattern = Glider(1, 1)
        self.zone = Zone(origin[0], origin[1], 3, 3)

    def update(self, board):
        if board.generation % self.every == 0:
            board.place(self.pattern.at(*self.origin), self.color)
