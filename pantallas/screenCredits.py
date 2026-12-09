"""Créditos que suben despacio sobre la noche andina. El texto se edita en data/credits.json."""
import json
import os
import pygame
import fonts
from screenBase import ScreenBase
from config import LOW_W, LOW_H, BONE, OCHRE, GOLD, NIGHT, DATA_DIR

SPEED = 16


class ScreenCredits(ScreenBase):
    def __init__(self, window, state, sounds, music):
        super().__init__(window, state, sounds)
        self.music = music
        with open(os.path.join(DATA_DIR, 'credits.json'), encoding='utf-8') as f:
            self.lines = json.load(f)
        self.t = 0.0

    def enter(self):
        self.t = 0.0
        self.sounds.play_music(self.music.get('final', 'menu'))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
            self.go('title')

    def update(self, dt):
        self.t += dt
        keys = pygame.key.get_pressed()
        self.t += dt * (3 if keys[pygame.K_DOWN] or keys[pygame.K_s] else 0)
        if LOW_H - self.t * SPEED + self._height() < -20:
            self.go('title')

    def _height(self):
        return sum(self._size(kind) for kind, _ in self.lines)

    @staticmethod
    def _size(kind):
        return {'title': 50, 'sub': 22, 'head': 18, 'name': 15, 'gap': 14}[kind]

    def draw(self, surface):
        surface.fill(NIGHT)
        y = LOW_H - self.t * SPEED
        for kind, text in self.lines:
            h = self._size(kind)
            if -h < y < LOW_H + h and text:
                style = {'title': (GOLD, 44), 'sub': (OCHRE, 16), 'head': (OCHRE, 15), 'name': (BONE, 13)}[kind]
                fonts.text(surface, text, style[0], style[1], (LOW_W // 2, int(y)), 'midtop')
            y += h
        fonts.text(surface, '[S] acelerar   [ESC] volver', (130, 116, 104), 10, (LOW_W - 6, LOW_H - 3), 'bottomright')
