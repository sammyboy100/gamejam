"""Instrumentos sintetizados con numpy (sin archivos de audio): guzheng, flauta dizi, erhu y tambores taiko."""
import numpy as np

# Escala pentatónica china (gong) en Re: Re Mi Fa# La Si
PENTA = [293.66, 329.63, 369.99, 440.00, 493.88]


def note(degree, octave=0):
    """Grado de la escala pentatónica (puede pasar de 4) y octava relativa."""
    o, d = divmod(degree, 5)
    return PENTA[d] * 2 ** (o + octave)


def guzheng(freq, dur, rate):
    t = np.arange(int(dur * rate)) / rate
    wave = (np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 3)
            + 0.2 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 6))
    bend = 1 + 0.004 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t * 2)   # pequeño vibrato al final
    wave = np.sin(2 * np.pi * freq * np.cumsum(bend) / rate) * 0.6 + wave * 0.4
    attack = np.minimum(1, t / 0.004)
    return wave * attack * np.exp(-t * 2.6)


def dizi(freq, dur, rate):
    t = np.arange(int(dur * rate)) / rate
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 3)
    phase = 2 * np.pi * freq * np.cumsum(vib) / rate
    wave = np.sin(phase) + 0.25 * np.sin(2 * phase) + 0.08 * np.sin(3 * phase)
    breath = np.convolve(np.random.default_rng(1).standard_normal(len(t)), np.ones(30) / 30, 'same') * 0.15
    env = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.12)
    return (wave + breath) * np.clip(env, 0, 1) * 0.7


def erhu_drone(freq, dur, rate):
    t = np.arange(int(dur * rate)) / rate
    vib = 1 + 0.004 * np.sin(2 * np.pi * 4 * t)
    phase = freq * np.cumsum(vib) / rate
    saw = 2 * (phase % 1) - 1
    soft = np.convolve(saw, np.ones(24) / 24, 'same')
    env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return soft * np.clip(env, 0, 1) * 0.5


def taiko(dur, rate, pitch=70, hard=1.0):
    t = np.arange(int(dur * rate)) / rate
    f = pitch * (1 + 1.5 * np.exp(-t * 30))
    body = np.sin(2 * np.pi * np.cumsum(f) / rate) * np.exp(-t * 7)
    hit = np.random.default_rng(int(pitch)).standard_normal(len(t)) * np.exp(-t * 60) * 0.4 * hard
    return (body + hit) * 0.9


def woodblock(dur, rate):
    t = np.arange(int(dur * rate)) / rate
    return np.sin(2 * np.pi * 900 * t) * np.exp(-t * 45) * 0.5


class Track:
    """Un bucle de duración fija. Las notas que pasan del final se envuelven al inicio (bucle sin cortes)."""

    def __init__(self, bpm, beats, rate):
        self.rate = rate
        self.beat = 60.0 / bpm
        self.length = int(beats * self.beat * rate)
        self.buf = np.zeros(self.length)

    def add(self, beat, wave, gain=1.0):
        start = int(beat * self.beat * self.rate) % self.length
        wave = wave[:self.length] * gain
        end = start + len(wave)
        if end <= self.length:
            self.buf[start:end] += wave
        else:
            k = self.length - start
            self.buf[start:] += wave[:k]
            self.buf[:len(wave) - k] += wave[k:]

    def samples(self, peak=0.8):
        m = np.abs(self.buf).max()
        return self.buf / m * peak if m > 0 else self.buf
