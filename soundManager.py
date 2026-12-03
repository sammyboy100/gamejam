"""Sonidos sintetizados con numpy (no necesitan archivos) y música de fondo en music/."""
import os
import numpy as np
import pygame
from config import MUSIC_DIR
from musicManager import MusicManager

RATE = 22050


class SoundManager:
    def __init__(self):
        self.enabled = True
        self.ok = False
        self.themes = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(RATE, -16, 1)
            freq, _, channels = pygame.mixer.get_init()
            self.rate, self.channels = freq, channels
            self.ok = True
        except pygame.error:
            return
        try:
            self.themes = MusicManager(self.rate, self.channels)
        except pygame.error:
            self.themes = None
        scale = [523, 587, 659, 784, 880]
        self.blips = [self._tone([f], 0.16, 0.18, 'tri') for f in scale]
        self.place = self._tone([660], 0.12, 0.15, 'tri')
        self.truth = self._tone([330], 0.3, 0.25, 'square')
        self.chime = self._tone([523, 659, 784], 0.5, 0.25, 'sine', arpeggio=0.08)
        self.gong = self._tone([110, 165, 220, 331], 2.6, 0.45, 'sine')
        self.drum = self._tone([72, 48], 0.3, 0.5, 'sine')
        self.thud = self._tone([90, 60], 0.7, 0.4, 'saw')
        self.click = self._tone([300], 0.06, 0.12, 'square')
        self.error = self._tone([140], 0.12, 0.2, 'square')

    def _tone(self, freqs, dur, vol, wave, arpeggio=0.0):
        n = int(self.rate * (dur + arpeggio * len(freqs)))
        t = np.arange(n) / self.rate
        out = np.zeros(n)
        for i, f in enumerate(freqs):
            tt = t - i * arpeggio
            on = tt >= 0
            if wave == 'square':
                w = np.sign(np.sin(2 * np.pi * f * tt))
            elif wave == 'saw':
                w = 2 * ((f * tt) % 1) - 1
            elif wave == 'tri':
                w = 2 * np.abs(2 * ((f * tt) % 1) - 1) - 1
            else:
                w = np.sin(2 * np.pi * f * tt)
            out += np.where(on, w * np.exp(-np.maximum(tt, 0) * (4.0 / dur)), 0) / (i + 1)
        out = out / max(1e-6, np.abs(out).max()) * vol
        data = (out * 32767).astype(np.int16)
        if self.channels == 2:
            data = np.column_stack([data, data])
        return pygame.sndarray.make_sound(np.ascontiguousarray(data))

    def play(self, name, index=None):
        if not (self.ok and self.enabled):
            return
        snd = getattr(self, name, None)
        if name == 'blips':
            snd = self.blips[index if index is not None else np.random.randint(5)]
        if snd:
            snd.play()

    # ---------- música adaptativa por acto ----------
    def theme(self, name):
        if self.themes:
            self.themes.muted = not self.enabled
            self.themes.play(name)

    def mood(self, intensity, tension=0.0):
        if self.themes:
            self.themes.mood(intensity, tension)

    def update(self, dt):
        if self.themes:
            self.themes.muted = not self.enabled
            self.themes.update(dt)

    def ambient(self):
        """Vuelve a la música tranquila del menú."""
        if self.themes and self.themes.theme:
            self.themes.stop()
        if self.ok and not pygame.mixer.music.get_busy():
            self.music()

    def music(self, filename='ambient.wav', volume=0.35):
        if not self.ok:
            return
        path = os.path.join(MUSIC_DIR, filename)
        if os.path.exists(path):
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(volume if self.enabled else 0)
            pygame.mixer.music.play(-1)

    def toggle(self):
        self.enabled = not self.enabled
        if self.ok:
            pygame.mixer.music.set_volume(0.35 if self.enabled else 0)
        return self.enabled
