"""Música andina sintetizada: zampoña (escala pentatónica), tinya y un bajo de pututu.
Cada pista es un bucle; se hace una sola vez al iniciar el juego."""
import os
import numpy as np
import pygame
from config import MUSIC_DIR
import soundManager as sm
from soundManager import _tone, _noise, mix

# Pentatónica menor andina (La): la do re mi sol
PENTA = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25]


def _place(buf, wave, start):
    i = int(start * sm.RATE)
    end = min(len(buf), i + len(wave))
    if i < len(buf):
        buf[i:end] += wave[:end - i]


def _loop(seconds):
    return np.zeros(int(sm.RATE * seconds))


def track(kind, seed=1):
    rng = np.random.default_rng(seed)
    if kind == 'ambient':          # viento y zampoña lejana
        dur = 24.0
        buf = _loop(dur)
        wind = np.convolve(rng.uniform(-1, 1, len(buf)), np.ones(400) / 400, mode='same') * 2.2
        buf += wind * (0.5 + 0.5 * np.sin(np.linspace(0, 4 * np.pi, len(buf))))
        t = 1.0
        while t < dur - 3:
            note = PENTA[rng.integers(2, 8)]
            _place(buf, _tone(note, 2.2, 'sine', 0.13, attack=0.3, release=1.5, breath=0.05, vibrato=0.006), t)
            t += rng.uniform(2.5, 4.5)
        _place(buf, _tone(110, dur - 1, 'saw', 0.03, attack=3, release=4), 0)
    elif kind == 'battle':         # tinya marcando, zampoña en preguntas y respuestas
        bpm = 112
        beat = 60 / bpm
        bars = 8
        dur = beat * 4 * bars
        buf = _loop(dur)
        drum = _tone(85, 0.22, 'sine', 0.6, release=0.2) + _noise(0.22, 0.12, low=True, release=0.08)
        for b in range(bars * 4):
            _place(buf, drum * (1.0 if b % 4 == 0 else 0.6), b * beat)
            if b % 2:
                _place(buf, _noise(0.05, 0.08, release=0.04), b * beat + beat / 2)
        phrase = [0, 2, 3, 4, 3, 2, 0, 1]
        for bar in range(bars):
            shift = [0, 0, 2, -1, 0, 0, 3, 1][bar]
            for k in range(4):
                idx = max(0, min(len(PENTA) - 1, phrase[(bar + k) % 8] + 2 + shift))
                _place(buf, _tone(PENTA[idx], beat * 0.9, 'sine', 0.12, attack=0.02, release=0.2, breath=0.06,
                                  vibrato=0.008), (bar * 4 + k) * beat)
            _place(buf, _tone(PENTA[0] / 2, beat * 4, 'saw', 0.05, attack=0.1, release=0.5), bar * 4 * beat)
    elif kind == 'boss':           # más rápido, disonante, con pututu
        bpm = 128
        beat = 60 / bpm
        bars = 8
        dur = beat * 4 * bars
        buf = _loop(dur)
        drum = _tone(70, 0.3, 'sine', 0.7, release=0.25) + _noise(0.3, 0.15, low=True)
        for b in range(bars * 8):
            if b % 8 in (0, 3, 6):
                _place(buf, drum, b * beat / 2)
        for bar in range(0, bars, 2):
            _place(buf, _tone(147, beat * 3, 'saw', 0.12, attack=0.2, release=0.5, breath=0.1, vibrato=0.01), bar * 4 * beat)
        for b in range(bars * 4):
            if rng.random() < 0.6:
                idx = rng.integers(3, 9)
                _place(buf, _tone(PENTA[idx] * (1.06 if rng.random() < 0.2 else 1), beat * 0.6, 'sine', 0.1,
                                  attack=0.01, release=0.15, breath=0.07), b * beat)
    else:                          # 'lament': final, lento
        dur = 20.0
        buf = _loop(dur)
        melody = [5, 4, 3, 2, 3, 2, 1, 0]
        for i, idx in enumerate(melody):
            _place(buf, _tone(PENTA[idx], 2.6, 'sine', 0.16, attack=0.3, release=1.8, breath=0.04, vibrato=0.01), 0.5 + i * 2.3)
        _place(buf, _tone(110, dur - 1, 'sine', 0.05, attack=3, release=5), 0)
    peak = np.max(np.abs(buf)) or 1
    buf = buf / peak * 0.55
    arr = (buf * 32767).astype(np.int16)
    return pygame.sndarray.make_sound(np.column_stack([arr, arr]).copy())


SYNTH = {'ambient': 3, 'battle': 4, 'boss': 5, 'lament': 6}
