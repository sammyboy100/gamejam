"""Textos que flotan: lo que murmuran los chasquis y los avisos del combate."""
import pygame
import fonts
from config import BONE


MAX_ITEMS = 4          # nunca más de 4 textos flotando a la vez: más que eso marea
SHOUT_GAP = 3.0        # los gritos de los enemigos: como mucho uno cada 3 segundos


class WhisperText:
    def __init__(self):
        self.items = []
        self.shout_cd = 0.0

    def add(self, text, x, y, color=BONE, life=1.6, size=8, rise=14, shout=False):
        if shout:                                  # gritos y murmullos de enemigos: de a uno y con pausa
            if self.shout_cd > 0 or any(w.get('shout') for w in self.items):
                return
            self.shout_cd = SHOUT_GAP
        if any(w['text'] == text for w in self.items):     # el mismo texto ya está en pantalla
            return
        self.items.append({'text': text, 'x': x, 'y': y, 'c': color, 'life': life, 't': 0.0, 'size': size,
                           'rise': rise, 'shout': shout})
        while len(self.items) > MAX_ITEMS:         # se va primero el grito más viejo; si no hay, el texto más viejo
            old = next((w for w in self.items if w.get('shout')), self.items[0])
            self.items.remove(old)

    def update(self, dt):
        self.shout_cd = max(0.0, self.shout_cd - dt)
        for w in self.items:
            w['t'] += dt
        self.items = [w for w in self.items if w['t'] < w['life']]

    def draw(self, surface, camera):
        for w in self.items:
            if w['t'] > w['life'] * 0.75 and int(w['t'] * 20) % 2:
                continue
            sx, sy = camera.to_screen(w['x'], w['y'] - w['rise'] * w['t'] / w['life'])
            fonts.text(surface, w['text'], w['c'], w['size'] + 3, (sx, sy), 'midbottom')
