"""Textos que flotan: lo que murmuran los chasquis y los avisos del combate."""
import pygame
import fonts
from config import BONE


class WhisperText:
    def __init__(self):
        self.items = []

    def add(self, text, x, y, color=BONE, life=1.6, size=8, rise=14):
        self.items.append({'text': text, 'x': x, 'y': y, 'c': color, 'life': life, 't': 0.0, 'size': size, 'rise': rise})

    def update(self, dt):
        for w in self.items:
            w['t'] += dt
        self.items = [w for w in self.items if w['t'] < w['life']]

    def draw(self, surface, camera):
        for w in self.items:
            if w['t'] > w['life'] * 0.75 and int(w['t'] * 20) % 2:
                continue
            sx, sy = camera.to_screen(w['x'], w['y'] - w['rise'] * w['t'] / w['life'])
            fonts.text(surface, w['text'], w['c'], w['size'] + 3, (sx, sy), 'midbottom')
