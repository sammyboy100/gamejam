"""Fondo de una zona pintado por capas con paralaje (dibujos de Flow)."""
import json
import os
import pygame
from config import IMG_DIR, LOW_W, LOW_H, GROUND
from config import sprite_path

FONDOS_DIR = os.path.join(IMG_DIR, 'fondos')
# zona -> capas de atrás hacia adelante: (archivo, velocidad de paralaje, desplazamiento vertical)
LAYERS = {
    'camino': ('z1', [('z1_cielo', 0.03, 0), ('z1_lejos', 0.12, 4), ('z1_medio', 0.35, 58), ('z1_cerca', 0.65, 22)]),
    'huaca': ('z2', [('z2_fondo', 0.08, 0), ('z2_medio', 0.35, 30), ('z2_cerca', 0.65, 20)]),
    'ocaso': ('z4', [('z4_cielo', 0.03, 0), ('z4_siluetas', 0.25, 20)]),       # fondo de Flow (cuando llegue)
    'ocaso_tmp': ('z1', [('z1_cielo', 0.03, 0), ('z1_lejos', 0.12, 4), ('z1_medio', 0.35, 58), ('z1_cerca', 0.65, 22)]),
    'cajamarca': ('z3', [('z3_cielo', 0.03, 0), ('z3_lejos', 0.12, 6), ('z3_medio', 0.35, 42), ('z3_cerca', 0.65, 22)]),
}
# cuanto más cerca está una capa de fondo, más oscura: los personajes resaltan (como en los juegos góticos)
# velas encendidas sobre los dibujos del fondo: capa -> puntos (x, y) en el dibujo donde va la mecha
CANDLES = {
    'z2_cerca': [(24, 117), (37, 115), (50, 94), (64, 108), (77, 116)],   # el candelabro del Templo del Sol
}
# atardecer provisional (con los dibujos de la zona 1) hasta tener el fondo de Flow
TINTS = {
    'ocaso_tmp': {'cielo': (255, 150, 90), 'lejos': (200, 110, 80), 'medio': (60, 34, 44),
                  'cerca': (24, 14, 20), 'suelo': (26, 16, 22)},
}
SHADE = {'cielo': 0.9, 'fondo': 0.6, 'lejos': 0.8, 'medio': 0.62, 'cerca': 0.4, 'suelo': 0.95
}


class LayeredBackground:
    """Fondo pintado por capas (dibujos de Flow). Cada capa avanza a su velocidad y se repite
    alternando una copia espejada, así la unión entre repeticiones nunca se nota."""
    def __init__(self, kind):
        prefix, layers = LAYERS[kind]
        self.tint = TINTS.get(kind, {})
        meta = json.load(open(os.path.join(FONDOS_DIR, 'fondos.json'), encoding='utf-8'))
        self.layers = [(self._pair(name, self.tint), speed, dy) for name, speed, dy in layers]
        self.candles = [CANDLES.get(name, []) for name, _, _ in layers]
        self.ground = self._pair(prefix + '_suelo', self.tint)
        self.ground_dy = GROUND - meta[prefix + '_suelo']['surface']
        fog = pygame.Surface((LOW_W, 90), pygame.SRCALPHA)
        for y in range(90):            # neblina entre capas: da profundidad
            pygame.draw.line(fog, (20, 14, 18, int(110 * (y / 90))), (0, y), (LOW_W, y))
        self.fog = fog
        self.inquisidor = None
        if kind in ('camino', 'cajamarca') and os.path.exists(sprite_path('inquisidor_quieto.png')):
            from inquisidor import InquisidorCielo
            self.inquisidor = InquisidorCielo()      # vigila desde las nubes

    @staticmethod
    def _pair(name, tint=None):
        img = pygame.image.load(os.path.join(FONDOS_DIR, name + '.png')).convert_alpha()
        part = name.split('_')[1]
        if tint and part in tint:                      # teñido de atardecer: el cielo arde, lo demás es silueta
            img.fill(tint[part], special_flags=pygame.BLEND_RGB_MULT)
            if part in ('cielo', 'lejos'):
                img.fill(tuple(c // 5 for c in tint[part]), special_flags=pygame.BLEND_RGB_ADD)
        else:
            k = int(255 * SHADE.get(part, 1.0))
            img.fill((k, k, k), special_flags=pygame.BLEND_RGB_MULT)
        return img, pygame.transform.flip(img, True, False)

    @staticmethod
    def _draw_candles(surface, pair, offset, dy, points, t):
        """Llamas (efecto 'vela') sobre las velas del dibujo, en cada repetición visible de la capa."""
        from effectSheet import EffectSheet
        flame = EffectSheet.get('vela')
        if not flame.available():
            return
        w = pair[0].get_width()
        start = int(offset // w)
        x = start * w - offset
        i = start
        while x < LOW_W + 20:
            for k, (px, py) in enumerate(points):
                lx = px if i % 2 == 0 else w - 1 - px      # las repeticiones impares están espejadas
                flame.draw_screen(surface, int(x + lx), py + dy, t + k * 0.9 + i * 0.37)
            x += w
            i += 1

    @staticmethod
    def available(kind):
        if kind not in LAYERS:
            return False
        prefix, layers = LAYERS[kind]
        names = [n for n, _, _ in layers] + [prefix + '_suelo']
        return all(os.path.exists(os.path.join(FONDOS_DIR, n + '.png')) for n in names)

    @staticmethod
    def _tile(surface, pair, offset, dy):
        w = pair[0].get_width()
        start = int(offset // w)
        x = start * w - offset
        i = start
        while x < LOW_W:
            surface.blit(pair[i % 2], (int(x), dy))
            x += w
            i += 1

    def draw(self, surface, camera, t):
        for i, (pair, speed, dy) in enumerate(self.layers):
            self._tile(surface, pair, camera.x * speed, dy)
            if self.candles[i]:
                self._draw_candles(surface, pair, camera.x * speed, dy, self.candles[i], t)
            if i == 0 and self.inquisidor:
                self.inquisidor.draw(surface, camera, t)
            if i == 1:
                surface.blit(self.fog, (0, GROUND - 100))
        self._tile(surface, self.ground, camera.x + camera.offset[0], self.ground_dy + camera.offset[1])
