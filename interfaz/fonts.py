"""Fuentes: gótica (como las crónicas coloniales) y pixel para la interfaz.
Se dibujan en la pantalla chica y se agrandan, así quedan pixeladas."""
import os
import pygame
from config import FONT_DIR

_cache = {}


def _font(file, size):
    key = (file, size)
    if key not in _cache:
        try:
            _cache[key] = pygame.font.Font(os.path.join(FONT_DIR, file), size)
        except (FileNotFoundError, OSError):
            _cache[key] = pygame.font.Font(None, size + 4)
    return _cache[key]


def gothic(size):
    return _font('PirataOne-Regular.ttf', size)


def pixel(size):
    return _font('PixelifySans.ttf', size)


def render(font, text, color, aa=False):
    """Sin antialias por defecto: bordes duros, estilo pixel."""
    return font.render(text, aa, color)


def wrap(text, font, width):
    lines, line = [], ''
    for word in text.split(' '):
        test = (line + ' ' + word).strip()
        if font.size(test)[0] <= width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def blit_center(surface, img, center):
    surface.blit(img, img.get_rect(center=center))


# ---------------------------------------------------------------------------------------------
# Texto nítido. El arte se dibuja a 480x270 y se agranda, pero el texto chico se rompe al agrandarlo.
# Por eso el texto menor a BIG se guarda en una cola y se dibuja al final, ya a la resolución real
# de la ventana, con un borde oscuro para que se lea sobre cualquier fondo.
BIG = 24
_queue = []
FILES = {'gothic': 'PirataOne-Regular.ttf', 'pixel': 'PixelifySans.ttf'}


def _anchor_rect(size, pos, anchor):
    r = pygame.Rect((0, 0), size)
    setattr(r, anchor, (int(round(pos[0])), int(round(pos[1]))))
    return r


_size_cache = {}


def measure(text, size, kind='gothic'):
    key = (text, size, kind)
    hit = _size_cache.get(key)
    if hit is None:
        font = gothic(size) if kind == 'gothic' else pixel(size)
        if len(_size_cache) > 2000:
            _size_cache.clear()
        hit = _size_cache[key] = font.size(text)
    return hit


def text(surface, txt, color, size, pos, anchor='topleft', kind='gothic', alpha=255, measure_text=None, outline=True):
    """Dibuja texto. Grande: pixelado en la pantalla chica. Chico: nítido a resolución real.
    measure_text: texto completo para ubicar una línea que se va escribiendo letra por letra."""
    full = measure_text if measure_text is not None else txt
    rect = _anchor_rect(measure(full, size, kind), pos, anchor)
    if not txt or alpha <= 0:
        return rect
    if size >= BIG:
        font = gothic(size) if kind == 'gothic' else pixel(size)
        img = font.render(txt, False, color)
        if alpha < 255:
            img.set_alpha(int(alpha))
        surface.blit(img, rect.topleft)
    else:
        _queue.append((txt, color, size, kind, pos, anchor, alpha, full, outline))
    return rect


def clear_queue():
    _queue.clear()


def flush(window, scale, offset):
    """Dibuja la cola de textos a la resolución real (la llama ScreenBase.present)."""
    for txt, color, size, kind, pos, anchor, alpha, full, outline in _queue:
        px = max(6, int(round(size * scale)))
        font = _font(FILES[kind], px)
        aa = kind == 'gothic'
        w, h = font.size(full)
        r = pygame.Rect(0, 0, w, h)
        setattr(r, anchor, (int(pos[0] * scale + offset[0]), int(pos[1] * scale + offset[1])))
        img, dark = _rendered(font, txt, aa, color, px, kind, outline)
        if outline:
            k = max(1, int(scale // 2))
            if alpha < 255:
                dark = dark.copy()
                dark.set_alpha(int(alpha))
            for dx, dy in ((-k, 0), (k, 0), (0, -k), (0, k), (k, k)):
                window.blit(dark, (r.x + dx, r.y + dy))
        if alpha < 255:
            img = img.copy()
            img.set_alpha(int(alpha))
        window.blit(img, r.topleft)
    _queue.clear()


_rendered_cache = {}


def _rendered(font, txt, aa, color, px, kind, outline):
    """Texto ya dibujado (y su sombra): el HUD repite los mismos textos cada cuadro y dibujarlos de nuevo
    con antialias era de lo más lento en la versión web."""
    key = (txt, tuple(color), px, kind, outline)
    hit = _rendered_cache.get(key)
    if hit is None:
        img = font.render(txt, aa, color)
        dark = font.render(txt, aa, (8, 5, 8)) if outline else None
        if len(_rendered_cache) > 400:
            _rendered_cache.clear()
        hit = _rendered_cache[key] = (img, dark)
    return hit
