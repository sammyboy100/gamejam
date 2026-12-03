"""Música adaptativa: cada acto tiene su tema con 3 capas (base, melodía, tensión).
La melodía sube con los creyentes y la tensión (tambores) con el peligro."""
import numpy as np
import pygame
from musicSynth import Track, note, guzheng, dizi, erhu_drone, taiko, woodblock

LAYERS = ('base', 'melody', 'tension')


def compose(theme, rate):
    """Devuelve {capa: muestras} para un tema. Todo se genera con una semilla fija: suena siempre igual."""
    rng = np.random.default_rng(sum(map(ord, theme)))
    cfg = {'act1': (68, 'guzheng', 'calm'), 'act2': (88, 'dizi', 'walk'), 'act3': (80, 'voices', 'calm'),
           'act4': (100, 'guzheng', 'drums'), 'act5': (96, 'dizi', 'drums'), 'versus': (112, 'dizi', 'drums'),
           'tutorial': (64, 'guzheng', 'calm')}[theme]
    bpm, lead, mood = cfg
    beats = 32
    base, mel, ten = Track(bpm, beats, rate), Track(bpm, beats, rate), Track(bpm, beats, rate)
    b = base.beat
    # ---- base: drone de erhu + pulso de guzheng en la tónica y la quinta
    for bar in range(8):
        root = [0, 0, 3, 2, 0, 3, 4, 0][bar]
        base.add(bar * 4, erhu_drone(note(root, -2), 4 * b + 0.3, rate), 0.35)
        for k, deg in enumerate([root, root + 3, root + 5, root + 3]):
            if mood == 'calm' and k % 2:
                continue
            base.add(bar * 4 + k, guzheng(note(deg, -1), 1.6, rate), 0.45)
    # ---- melodía: frase pentatónica que camina (paso a paso, a veces salta)
    deg = 5
    beat = 0.0
    while beat < beats:
        dur = float(rng.choice([0.5, 1, 1, 1.5, 2]) if lead == 'dizi' else rng.choice([0.5, 0.5, 1, 1]))
        deg = int(np.clip(deg + rng.choice([-2, -1, -1, 1, 1, 2, 0]), 2, 10))
        if lead == 'dizi':
            mel.add(beat, dizi(note(deg), dur * b * 0.95, rate), 0.55)
        elif lead == 'voices':   # tres voces en canon: cada una entra un compás después
            for v, off in enumerate((0, 4, 8)):
                mel.add(beat + off, guzheng(note(deg + v * 2, 0), 1.4, rate), 0.35)
        else:
            mel.add(beat, guzheng(note(deg), 1.8, rate), 0.5)
        beat += dur
    # ---- tensión: tambores taiko (latido suave en lo tranquilo, patrón fuerte en lo demás)
    for bar in range(8):
        if mood == 'calm':
            ten.add(bar * 4, taiko(0.6, rate, 60, 0.4), 0.7)
            ten.add(bar * 4 + 0.5, taiko(0.6, rate, 58, 0.3), 0.5)
        else:
            for k in (0, 1.5, 2, 3, 3.5):
                ten.add(bar * 4 + k, taiko(0.5, rate, 75 if k in (0, 2) else 95, 1.0), 0.8 if k in (0, 2) else 0.5)
            for k in range(8):
                ten.add(bar * 4 + k / 2, woodblock(0.12, rate), 0.25)
    return {'base': base.samples(0.5), 'melody': mel.samples(0.55), 'tension': ten.samples(0.6)}


class MusicManager:
    def __init__(self, rate, channels):
        self.rate, self.nch = rate, channels
        self.cache = {}
        self.theme = None
        pygame.mixer.set_num_channels(max(16, pygame.mixer.get_num_channels()))
        pygame.mixer.set_reserved(3)
        self.channels = [pygame.mixer.Channel(i) for i in range(3)]
        self.volume = {k: 0.0 for k in LAYERS}
        self.target = {'base': 0.6, 'melody': 0.0, 'tension': 0.0}
        self.muted = False

    def _sounds(self, theme):
        if theme not in self.cache:
            layers = compose(theme, self.rate)
            out = {}
            for k, data in layers.items():
                pcm = (data * 32767).astype(np.int16)
                if self.nch == 2:
                    pcm = np.column_stack([pcm, pcm])
                out[k] = pygame.sndarray.make_sound(np.ascontiguousarray(pcm))
            self.cache[theme] = out
        return self.cache[theme]

    def play(self, theme):
        if theme == self.theme:
            return
        self.theme = theme
        pygame.mixer.music.fadeout(800)
        sounds = self._sounds(theme)
        for ch, k in zip(self.channels, LAYERS):
            ch.play(sounds[k], loops=-1, fade_ms=900)
            ch.set_volume(0.0)
            self.volume[k] = 0.0

    def stop(self):
        if self.theme:
            for ch in self.channels:
                ch.fadeout(700)
        self.theme = None

    def mood(self, intensity, tension):
        """intensity y tension entre 0 y 1."""
        self.target = {'base': 0.6, 'melody': 0.15 + 0.6 * max(0.0, min(1.0, intensity)),
                       'tension': 0.75 * max(0.0, min(1.0, tension))}

    def update(self, dt):
        if not self.theme:
            return
        for ch, k in zip(self.channels, LAYERS):
            goal = 0.0 if self.muted else self.target[k]
            self.volume[k] += (goal - self.volume[k]) * min(1.0, dt * 1.5)
            ch.set_volume(self.volume[k])
