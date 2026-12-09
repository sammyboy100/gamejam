"""Un efecto que se está reproduciendo en el mundo: una chispa, un parry, el alma de una huaca que sube..."""
from effectSheet import EffectSheet


class PixelEffect:
    def __init__(self, name, x, y, flip=False, speed=1.0, duration=None, follow=None, layer='front', start=0.0):
        self.sheet = EffectSheet.get(name)
        self.x, self.y = x, y
        self.flip = flip
        self.speed = speed
        self.follow = follow             # si sigue a alguien (por ejemplo, Inkarry mientras se cura)
        self.offset = (x - follow.x, y - follow.y) if follow else (0, 0)
        self.layer = layer               # 'back': detrás de los personajes · 'front': delante
        self.start = start              # segundos del efecto que se saltan (por ejemplo, su propia preparación)
        self.t = 0.0
        self.duration = duration if duration is not None else max(0.0, self.sheet.duration() - start) / speed
        self.done = not self.sheet.available()

    def update(self, dt):
        self.t += dt
        if self.follow is not None:
            self.x, self.y = self.follow.x + self.offset[0], self.follow.y + self.offset[1]
        if self.t >= self.duration:
            self.done = True

    def draw(self, surface, camera):
        if self.done:
            return
        fade = 1.0
        natural = max(0.0, self.sheet.duration() - self.start) / self.speed
        if self.sheet.loop or self.duration < natural - 0.01:   # cortado a mano: se apaga suave al final
            fade = max(0.0, min(1.0, (self.duration - self.t) / 0.1))
        self.sheet.draw(surface, camera, self.x, self.y, self.start + self.t * self.speed, self.flip, int(255 * fade))
