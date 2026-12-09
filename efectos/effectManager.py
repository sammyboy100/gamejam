"""Administra los efectos de pixel art del mundo (como el bulletManager del Galaga):
los crea, los actualiza, los dibuja en su capa y los borra cuando terminan.
También dibuja efectos fijos en bucle (braseros, antorchas, estrellas de aturdido)."""
from effectSheet import EffectSheet
from pixelEffect import PixelEffect


class EffectManager:
    def __init__(self):
        self.effects = []

    def play(self, name, x, y, **options):
        """Reproduce un efecto con su pivot en (x, y). Opciones: flip, speed, duration, follow, layer."""
        effect = PixelEffect(name, x, y, **options)
        if not effect.done:
            self.effects.append(effect)
        return effect

    def update(self, dt):
        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if not e.done]

    def draw(self, surface, camera, layer='front'):
        for e in self.effects:
            if e.layer == layer:
                e.draw(surface, camera)

    @staticmethod
    def draw_loop(surface, camera, name, x, y, t, flip=False):
        """Un efecto en bucle que no se crea ni se borra: se dibuja en el cuadro del segundo t."""
        EffectSheet.get(name).draw(surface, camera, x, y, t, flip)
