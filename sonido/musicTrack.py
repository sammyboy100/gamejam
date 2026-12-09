"""Una pista de música en bucle que sube y baja de volumen suavemente."""
import pygame


class MusicTrack:
    """Una pista en bucle con fundido de volumen."""
    def __init__(self, sound, volume=0.7):
        self.sound = sound
        self.volume = volume
        self.channel = None
        self.level = 0.0
        self.target = volume

    def start(self, channel_id=15, volume=None):
        self.channel = pygame.mixer.Channel(channel_id)
        self.channel.play(self.sound, loops=-1)
        self.level = 0.0
        self.target = self.volume if volume is None else volume
        self.channel.set_volume(0)

    def stop(self, fade_ms=900):
        if self.channel:
            self.channel.fadeout(fade_ms)
            self.channel = None

    def update(self, dt, duck=1.0):
        if self.channel:
            self.level += (self.target - self.level) * min(1, dt * 1.5)
            self.channel.set_volume(self.level * duck)


class StreamTrack:
    """Lo mismo que MusicTrack, pero leyendo el archivo de a poco con pygame.mixer.music.
    Se usa en el navegador: allí decodificar una pista de 3 minutos entera congelaba el juego
    varios segundos al entrar a cada nivel. Solo suena una a la vez."""
    current = None

    def __init__(self, path, volume=0.7):
        self.path = path
        self.volume = volume
        self.channel = None          # compatibilidad con MusicLibrary.release
        self.level = 0.0
        self.target = volume

    def start(self, channel_id=15, volume=None):
        self.target = self.volume if volume is None else volume
        self.level = 0.0
        try:
            pygame.mixer.music.load(self.path)
            pygame.mixer.music.set_volume(0)
            pygame.mixer.music.play(-1)
            StreamTrack.current = self
        except pygame.error:
            StreamTrack.current = None

    def stop(self, fade_ms=900):
        if StreamTrack.current is self:
            pygame.mixer.music.fadeout(fade_ms)
            StreamTrack.current = None

    def update(self, dt, duck=1.0):
        if StreamTrack.current is self:
            self.level += (self.target - self.level) * min(1, dt * 1.5)
            pygame.mixer.music.set_volume(self.level * duck)
