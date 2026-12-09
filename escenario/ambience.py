"""Ambiente de una zona: niebla que se arrastra y rayos de luz (pixelfx), y la luz que entra por las ventanas
(una imagen de Flow sobre fondo negro, imagenes/fondos/<nombre>.png, que se suma a la escena y respira despacio).
Se dibujan sobre toda la pantalla, agrandados y con transparencia; como van a pocos cuadros por segundo,
se mezcla cada cuadro con el siguiente para que el movimiento sea suave."""
import math
import os
import pygame
from config import LOW_W, LOW_H, IMG_DIR
from effectSheet import EffectSheet

# capa -> (efecto, transparencia, color que la tiñe o None, delante de los personajes)
LAYERS = {
    'niebla': ('niebla', 120, None, True),
    'niebla_morada': ('niebla', 130, (190, 120, 220), True),
    'rayos': ('rayos_luz', 110, None, False),
}


class Ambience:
    def __init__(self, names):
        self.layers = []
        self._light_cache = {}
        self.lights = []                 # 'luz:z2_luz' -> imagen de Flow que ilumina la escena
        for name in names:
            if name.startswith('luz:'):
                path = os.path.join(IMG_DIR, 'fondos', name[4:] + '.png')
                if os.path.exists(path) and pygame.display.get_surface() is not None:
                    img = pygame.image.load(path).convert()
                    self.lights.append(pygame.transform.smoothscale(img, (LOW_W, LOW_H)))
                continue
            if name not in LAYERS:
                continue
            fx, alpha, tint, front = LAYERS[name]
            sheet = EffectSheet.get(fx)
            if sheet.available():
                self.layers.append((sheet, alpha, tint, front, {}))

    def draw(self, surface, t, front):
        if not front:
            k = 0.5 + 0.12 * math.sin(t * 0.6)            # la luz respira: sube y baja despacio, a media fuerza
            step = int(k * 32)                            # 8 niveles ya preparados: no se rehace la luz cada cuadro
            for n, img in enumerate(self.lights):
                key = (n, step)
                layer = self._light_cache.get(key)
                if layer is None:
                    layer = img.copy()
                    v = int(255 * step / 32)
                    layer.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
                    self._light_cache[key] = layer
                surface.blit(layer, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        for sheet, alpha, tint, is_front, cache in self.layers:
            if is_front != front:
                continue
            pos = t * sheet.fps
            i = int(pos) % len(sheet.frames)
            j = (i + 1) % len(sheet.frames)
            k = pos - int(pos)
            for idx, a in ((i, alpha * (1 - k)), (j, alpha * k)):
                img = cache.get(idx)
                if img is None:
                    img = pygame.transform.scale(sheet.full(idx), (LOW_W, LOW_H))
                    if tint:
                        img.fill(tint + (255,), special_flags=pygame.BLEND_RGBA_MULT)
                    if len(cache) > 8:           # la niebla va a 6 cuadros por segundo: basta con los últimos
                        cache.clear()
                    cache[idx] = img
                img.set_alpha(int(a))
                surface.blit(img, (0, 0))
