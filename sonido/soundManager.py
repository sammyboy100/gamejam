"""Sonidos sintetizados con numpy: zampoña, tinya (tambor), pututu (caracola) y golpes."""
import os
import numpy as np
import pygame
from config import MUSIC_DIR

RATE = 44100   # se ajusta a la frecuencia real del mixer en SoundManager()


def _env(n, attack=0.01, release=0.2):
    t = np.linspace(0, n / RATE, n, endpoint=False)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    r = np.clip((n / RATE - t) / max(release, 1e-4), 0, 1)
    return a * r, t


def mix(*waves):
    """Suma ondas de distinto largo (rellena con silencio)."""
    n = max(len(w) for w in waves)
    out = np.zeros(n)
    for w in waves:
        out[:len(w)] += w
    return out


MUSIC_MIX = 0.45   # la música va de fondo, por debajo de los efectos y la ambientación


def _sound(wave, volume=0.5):
    data = np.clip(wave * volume, -1, 1)
    arr = (data * 32767).astype(np.int16)
    return pygame.sndarray.make_sound(np.column_stack([arr, arr]).copy())


def _tone(freq, dur, kind='sine', vol=0.4, attack=0.01, release=0.2, breath=0.0, vibrato=0.0):
    n = int(RATE * dur)
    env, t = _env(n, attack, release)
    f = freq * (1 + vibrato * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / RATE
    if kind == 'sine':
        w = np.sin(ph) + 0.3 * np.sin(2 * ph)
    elif kind == 'square':
        w = np.sign(np.sin(ph)) * 0.5
    else:
        w = 2 * ((ph / (2 * np.pi)) % 1) - 1
    if breath:
        w = w + breath * np.random.uniform(-1, 1, n)
    return w * env * vol


def _noise(dur, vol=0.5, low=False, release=0.1):
    n = int(RATE * dur)
    env, _ = _env(n, 0.001, release)
    w = np.random.uniform(-1, 1, n)
    if low:
        w = np.convolve(w, np.ones(12) / 12, mode='same') * 3
    return w * env * vol


class SoundManager:
    def __init__(self):
        self.ok = pygame.mixer.get_init() is not None
        self.sounds = {}
        self.music = None
        self.music_volume = 0.6
        self.sfx_volume = 0.9
        if not self.ok:
            return
        global RATE
        RATE = pygame.mixer.get_init()[0]
        pygame.mixer.set_num_channels(16)
        pygame.mixer.set_reserved(3)          # 13: efectos de música · 14 y 15: capas de música
        self.stinger_channel = pygame.mixer.Channel(13)
        self.duck = 0.0
        self.stingers = {}
        for name in ('general', 'transformacion', 'muerte', 'tigre', 'rugido'):
            for ext in ('.ogg', '.wav', '.mp3'):
                path = os.path.join(MUSIC_DIR, name + ext)
                if os.path.exists(path):
                    try:
                        self.stingers[name] = pygame.mixer.Sound(path)
                    except pygame.error:
                        pass
                    break
        s = self.sounds
        s['whip'] = _sound(mix(_noise(0.09, 0.4, release=0.08), _tone(900, 0.06, 'saw', 0.15, release=0.05)))
        s['hit'] = _sound(mix(_noise(0.08, 0.6, low=True), _tone(110, 0.12, 'sine', 0.6, release=0.1)))
        s['hurt'] = _sound(mix(_tone(160, 0.3, 'saw', 0.4, release=0.25), _noise(0.2, 0.3, low=True)))
        s['jump'] = _sound(_tone(330, 0.08, 'sine', 0.25, release=0.06))
        s['dash'] = _sound(_noise(0.16, 0.3, release=0.15))
        s['throw'] = _sound(_tone(520, 0.25, 'sine', 0.25, release=0.2, vibrato=0.05))
        s['parry'] = _sound(mix(_tone(1320, 0.18, 'sine', 0.35, release=0.15), _tone(1980, 0.1, 'sine', 0.2)))
        s['kill'] = _sound(mix(_noise(0.25, 0.5, low=True, release=0.22), _tone(80, 0.3, 'sine', 0.6, release=0.28)))
        # pututu: la caracola andina, un sonido grave y ronco que anuncia
        # (antes era una onda de sierra con soplido blanco: sonaba áspera y fuerte; ahora es suave y cálida)
        s['pututu'] = _sound(mix(_tone(147, 1.1, 'sine', 0.22, attack=0.18, release=0.55, vibrato=0.006),
                                 _tone(294, 1.0, 'sine', 0.05, attack=0.25, release=0.5),
                                 _noise(1.0, 0.03, low=True, release=0.5)))
        s['roar'] = _sound(mix(_noise(0.7, 0.6, low=True, release=0.5), _tone(70, 0.7, 'saw', 0.4, release=0.5)))
        s['tinya'] = _sound(mix(_tone(90, 0.25, 'sine', 0.7, release=0.22), _noise(0.04, 0.3, low=True)))
        s['text'] = _sound(_noise(0.012, 0.12))
        # quipu: un nudo que se suelta, cuerda pulsada corta y suave (antes sonaba la campana larga)
        s['quipu'] = _sound(mix(_noise(0.02, 0.25, low=True, release=0.015),
                                _tone(587, 0.22, 'sine', 0.22, attack=0.004, release=0.2),
                                np.concatenate([np.zeros(int(RATE * 0.07)),
                                                _tone(880, 0.26, 'sine', 0.16, attack=0.004, release=0.24)])))
        # cruzar al Ukhu Pacha: un soplo grave que se abre, sin campana
        s['cruzar'] = _sound(mix(_noise(0.45, 0.35, low=True, release=0.3) * np.linspace(0.3, 1, int(RATE * 0.45)),
                                 _tone(196, 0.45, 'sine', 0.18, attack=0.12, release=0.3, vibrato=0.02)))
        # la jaula del Inca se rompe: crujido de metal y un brillo corto
        s['quiebre'] = _sound(mix(_noise(0.18, 0.55, release=0.15),
                                  _tone(1047, 0.35, 'sine', 0.12, attack=0.003, release=0.3),
                                  np.concatenate([np.zeros(int(RATE * 0.06)),
                                                  _tone(1568, 0.3, 'sine', 0.08, attack=0.003, release=0.28)])))
        # campana: más corta y suave (para parry, tambo, coca y cinemáticas)
        s['bell'] = _sound(mix(_tone(392, 1.0, 'sine', 0.2, attack=0.005, release=0.9), _tone(784, 0.6, 'sine', 0.08, release=0.55)))

    def set_volumes(self, music, sfx):
        self.music_volume, self.sfx_volume = music, sfx
        if not self.ok:
            return
        for snd in self.sounds.values():
            snd.set_volume(sfx)
        for snd in self.stingers.values():
            snd.set_volume(music * MUSIC_MIX)

    def play(self, name):
        if self.ok and name in self.sounds:
            self.sounds[name].play()

    def stinger(self, name, fallback=None):
        """Efecto musical corto (rescate, transformación, muerte). Baja la música mientras suena."""
        if not self.ok:
            return
        snd = self.stingers.get(name)
        if snd:
            self.stinger_channel.play(snd)
            self.duck = snd.get_length()
        elif fallback:
            self.play(fallback)

    def play_music(self, music):
        if not self.ok or music is self.music:
            return
        if self.music:
            self.music.stop()
        self.music = music
        if music:
            music.start()

    def update(self, dt):
        self.duck = max(0.0, self.duck - dt)
        if self.music:
            self.music.update(dt, (0.35 if self.duck > 0 else 1.0) * self.music_volume * MUSIC_MIX)
