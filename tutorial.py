"""Lógica del tutorial (sin dibujo): pasos guiados que enseñan las reglas de Conway."""
import json
import os
from board import Board, TRUTH
from config import DATA_DIR


class Tutorial:
    def __init__(self, path=os.path.join(DATA_DIR, 'tutorial.json')):
        with open(path, encoding='utf-8') as f:
            self.steps = json.load(f)
        self.index = 0
        self.board = Board()
        self.placed = set()
        self.reset_step()

    @property
    def step(self):
        return self.steps[self.index]

    def is_last(self):
        return self.index == len(self.steps) - 1

    def next(self):
        self.index += 1
        self.reset_step()

    def reset_step(self):
        st = self.step
        self.placed = set()
        self.board = Board()
        self.gens_left = 0
        self.load_start()

    def load_start(self):
        self.board.clear()
        self.board.clear_fixed()
        st = self.step
        self.board.place([tuple(c) for c in st.get('preset', [])], st.get('preset_color', 1))
        self.board.place(sorted(c for c in self.placed if c not in self.truth_cells()), 1)
        for r, c in self.placed & self.truth_cells():
            self.board.set_fixed(r, c, TRUTH)

    def ghost_cells(self):
        return {tuple(c) for c in self.step.get('ghost', [])}

    def truth_cells(self):
        return {tuple(c) for c in self.step.get('truth', [])}

    def toggle(self, r, c):
        """Solo se puede tocar donde está marcado: es un tutorial guiado."""
        cell = (r, c)
        if cell not in self.ghost_cells() | self.truth_cells():
            return False
        self.placed ^= {cell}
        self.load_start()
        return True

    def ready(self):
        return self.placed == self.ghost_cells() | self.truth_cells()

    def start(self):
        self.load_start()
        self.gens_left = self.step['gens']

    def advance(self):
        """Una generación. Devuelve None mientras corre y True/False al terminar."""
        if self.gens_left <= 0:
            return None
        before = self.board.grid > 0
        births = self.board.step()
        self.last_births = births
        self.last_deaths = before & (self.board.grid == 0)
        self.gens_left -= 1
        if self.gens_left == 0:
            return self.check()
        return None

    def check(self):
        chk, g = self.step['check'], self.board.grid
        if 'alive' in chk:
            return bool(g[tuple(chk['alive'])])
        if 'dead' in chk:
            return not g[tuple(chk['dead'])]
        if 'empty' in chk:
            return self.board.count() == 0
        if 'count' in chk:
            return self.board.count() == chk['count']
        if 'moved' in chk:
            rows = g.nonzero()[0]
            return self.board.count() == 5 and rows.mean() >= chk['moved']
        return False
