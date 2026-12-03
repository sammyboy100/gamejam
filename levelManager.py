"""Carga los actos desde data/levels.json y lleva cuál es el actual."""
import json
import os
from config import DATA_DIR
from level import Level


class LevelManager:
    def __init__(self, path=os.path.join(DATA_DIR, 'levels.json')):
        with open(path, encoding='utf-8') as f:
            self.levels = [Level(i, d) for i, d in enumerate(json.load(f))]
        self.index = 0

    def current(self):
        return self.levels[self.index]

    def is_last(self):
        return self.index == len(self.levels) - 1

    def next(self):
        if not self.is_last():
            self.index += 1
        return self.current()

    def reset(self):
        self.index = 0

    def __len__(self):
        return len(self.levels)
