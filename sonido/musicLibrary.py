"""Biblioteca de música: archivos de music/ o, si faltan, pistas sintetizadas."""
import os
import sys
import pygame
from config import MUSIC_DIR
from musicSynth import track, SYNTH
from musicTrack import MusicTrack, StreamTrack
from adaptiveMusic import AdaptiveMusic


class MusicLibrary:
    """Busca la música en la carpeta music/ (menu.ogg, zona1_calma.ogg…). Si falta, usa la sintetizada.
    Carga cada pista recién cuando se necesita, para no llenar la memoria."""
    def __init__(self, sounds):
        self.ok = sounds.ok
        self.cache = {}
        self.files = {}
        if os.path.isdir(MUSIC_DIR):
            for file in os.listdir(MUSIC_DIR):
                name, ext = os.path.splitext(file)
                if ext.lower() in ('.ogg', '.wav', '.mp3'):
                    self.files.setdefault(name, os.path.join(MUSIC_DIR, file))

    def has(self, name):
        return name in self.files or name in SYNTH

    def get(self, name, fallback=None):
        if not self.ok:
            return None
        for key in (name, fallback):
            if key is None:
                continue
            if key in self.cache:
                return self.cache[key]
            sound = None
            if key in self.files and sys.platform == 'emscripten':     # en la web: se lee de a poco
                self.cache[key] = StreamTrack(self.files[key])
                return self.cache[key]
            if key in self.files:
                try:
                    sound = pygame.mixer.Sound(self.files[key])
                except pygame.error:
                    sound = None
            elif key in SYNTH:
                sound = track(key, seed=SYNTH[key])
            if sound:
                self.cache[key] = MusicTrack(sound)
                return self.cache[key]
        return None

    def adaptive(self, calm, fight, calm_fallback='ambient', fight_fallback='battle'):
        c = self.get(calm, calm_fallback)
        f = self.get(fight, fight_fallback) if fight else None
        return AdaptiveMusic(c, f) if c else None

    def release(self, keep=()):
        """Libera de la memoria las pistas que ya no suenan."""
        for name in list(self.cache):
            t = self.cache[name]
            if name not in keep and (t.channel is None or not t.channel.get_busy()):
                del self.cache[name]
