"""Los dibujos del Falso Viracocha sin las cabezas que ya perdió.
Cada pose tiene marcadas sus tres cabezas (en píxeles del dibujo). Las que se cayeron se borran
y en su lugar queda el cuello cortado, oscuro y goteando."""
import pygame
from spriteSheet import SpriteSheet
from config import sprite_path

# pose -> (x inicial, x final, y arriba, y abajo) de la franja de las tres cabezas, de izquierda a derecha.
# Dentro de la franja solo se borra la piel y la barba: el oro de la aureola y del cuello se queda.
HEAD_BAND = {
    'flotando': (18, 37, 9, 24),
    'lluvia': (20, 38, 9, 24),
    'invocar': (31, 50, 9, 24),
    'apuntar': (14, 33, 9, 24),
    'golpe_suelo': (58, 80, 10, 26),
    'en_tierra': (54, 76, 10, 27),
    'muerte': (52, 76, 2, 26),
}
# orden en que caen: primero la de la izquierda, luego la de la derecha y al final la del centro
FALL_ORDER = (0, 2, 1)
STUMP = (70, 10, 16)
STUMP_LIGHT = (130, 24, 30)


_SEAMS = {}


def _seams(pose, raw):
    """Las dos columnas oscuras que separan las cabezas: se corta por ahí para que el borde se vea natural."""
    if pose not in _SEAMS:
        x0, x1, y0, y1 = HEAD_BAND[pose]
        w = x1 - x0

        def darkness(x):
            n = 0
            for y in range(y0, y1):
                c = raw.get_at((x, y))
                if c.a > 0 and max(c.r, c.g, c.b) < 80:
                    n += 1
            return n

        def best(a, b):
            cols = range(x0 + int(w * a), x0 + int(w * b) + 1)
            return max(cols, key=lambda x: (darkness(x), -abs(x - (x0 + w * (a + b) / 2))))
        _SEAMS[pose] = (best(0.24, 0.44), best(0.56, 0.76))
    return _SEAMS[pose]


def head_box(pose, slot, raw=None):
    """Rectángulo (en el dibujo) de la cabeza número slot (0 izquierda, 1 centro, 2 derecha).
    Las columnas oscuras entre cabezas se quedan: son el borde de la cabeza vecina."""
    if pose not in HEAD_BAND:
        return None
    x0, x1, y0, y1 = HEAD_BAND[pose]
    if raw is not None:
        s1, s2 = _seams(pose, raw)
    elif pose in _SEAMS:
        s1, s2 = _SEAMS[pose]
    else:
        s1, s2 = round(x0 + (x1 - x0) / 3), round(x0 + 2 * (x1 - x0) / 3)
    left, right = [(x0, s1), (s1 + 1, s2), (s2 + 1, x1)][slot]
    return pygame.Rect(left, y0, max(1, right - left), y1 - y0)


def _shadow(x, y, c=None):
    """La cabeza que se cayó deja su cáscara quemada: la misma forma, en ceniza oscura con brasas."""
    if c is None:
        return (30, 16, 26, 255)
    lum = (c.r * 3 + c.g * 4 + c.b) / 8
    if lum > 200 and (x * 7 + y * 3) % 5 == 0:
        return (200, 70, 40, 255)                 # una brasa que todavía brilla
    ramp = ((14, 8, 14), (28, 14, 24), (44, 22, 34), (64, 34, 44), (88, 50, 56))
    r, g, b = ramp[min(4, int(lum / 52))]
    return (r, g, b, 255)


def _is_gold(color):
    r, g, b = color[:3]
    hi, lo = max(r, g, b), min(r, g, b)
    return hi > 90 and (hi - lo) > 0.35 * hi and r >= b


def head_pixels(raw, pose, slot):
    """Solo los píxeles de la cabeza (sin el oro): sirve para la cabeza que cae."""
    box = head_box(pose, slot, raw)
    out = pygame.Surface(box.size, pygame.SRCALPHA)
    for y in range(box.h):
        for x in range(box.w):
            c = raw.get_at((box.x + x, box.y + y))
            if c.a > 0 and not _is_gold(c):
                out.set_at((x, y), c)
    return out


def cut_head(raw, pose, slot):
    """Borra una cabeza del dibujo y deja el cuello cortado donde estaba."""
    box = head_box(pose, slot, raw)
    if box is None:
        return
    w, h = raw.get_size()
    for y in range(box.top, box.bottom):
        for x in range(box.left, box.right):
            c = raw.get_at((x, y))
            if c.a > 0 and not _is_gold(c):
                raw.set_at((x, y), (0, 0, 0, 0) if pose == 'muerte' else _shadow(x, y, c))
    # el cuello: una franja oscura sobre lo que queda debajo de la cabeza, con un par de gotas
    for x in range(box.left + 1, box.right - 1):
        y = box.bottom
        if y < h and raw.get_at((x, y)).a > 0:
            raw.set_at((x, y - 1), STUMP_LIGHT if box.left + 2 <= x < box.right - 2 else STUMP)
            raw.set_at((x, y), STUMP)
    for x in (box.left + 2, box.centerx):
        if box.bottom + 1 < h and raw.get_at((x, box.bottom + 1)).a > 0:
            raw.set_at((x, box.bottom + 1), STUMP)


def cut_seams(raw, pose, lost):
    """Si ya no están las dos cabezas a los lados de una costura, la costura también se borra."""
    if pose not in HEAD_BAND:
        return
    x0, x1, y0, y1 = HEAD_BAND[pose]
    for seam, (a, b) in zip(_seams(pose, raw), ((0, 1), (1, 2))):
        if a in lost and b in lost:
            for y in range(y0, y1):
                c = raw.get_at((seam, y))
                if c.a > 0 and not _is_gold(c):
                    raw.set_at((seam, y), (0, 0, 0, 0) if pose == 'muerte' else _shadow(seam, y, c))
            if raw.get_at((seam, y1)).a > 0:
                raw.set_at((seam, y1 - 1), STUMP_LIGHT)
                raw.set_at((seam, y1), STUMP)


def clean_specks(raw, pose):
    """Quita los puntitos sueltos que quedan en el hueco (brillos dorados de la piel o la barba)."""
    if pose not in HEAD_BAND:
        return
    x0, x1, y0, y1 = HEAD_BAND[pose]
    w, h = raw.get_size()
    for _ in range(2):
        drop = []
        for y in range(y0, y1):
            for x in range(x0, x1):
                if raw.get_at((x, y)).a == 0:
                    continue
                n = sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                        if (dx or dy) and 0 <= x + dx < w and 0 <= y + dy < h and raw.get_at((x + dx, y + dy)).a > 0)
                if n <= 2:
                    drop.append((x, y))
        for xy in drop:
            raw.set_at(xy, (0, 0, 0, 0))


class HeadlessSheet(SpriteSheet):
    def __init__(self, name, lost_slots):
        super().__init__(name)
        self.lost = tuple(lost_slots)

    def _image(self, pose, flip, scale=1.0):
        key = (pose, flip, scale)
        if key not in self.cache:
            m = self.meta[pose]
            raw = pygame.image.load(sprite_path(m['file'])).convert_alpha()
            before = pygame.mask.from_surface(raw, 1)
            for slot in self.lost:
                cut_head(raw, pose, slot)
            cut_seams(raw, pose, self.lost)
            if pose == 'muerte':
                clean_specks(raw, pose)
            img = self._outlined(raw)
            # al morir las cabezas desaparecen del todo: sin contorno donde estaban
            after = pygame.mask.from_surface(raw, 1)
            w, h = raw.get_size()
            for y in range(h):
                for x in range(w):
                    if before.get_at((x, y)) and not after.get_at((x, y)):
                        img.set_at((x + 1, y + 1), (0, 0, 0, 0))
            if flip:
                img = pygame.transform.flip(img, True, False)
            if scale != 1.0:
                img = pygame.transform.scale(img, (round(img.get_width() * scale), round(img.get_height() * scale)))
            self.cache[key] = img
        return self.cache[key]
