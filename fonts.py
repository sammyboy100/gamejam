"""Carga de fuentes con caché: pincel chino para los caracteres, sans para la interfaz."""
import os
import pygame
from config import FONT_DIR

_cache = {}
BRUSH_FILE = os.path.join(FONT_DIR, 'MaShanZheng-Regular.ttf')


def brush(size):
    key = ('brush', size)
    if key not in _cache:
        try:
            _cache[key] = pygame.font.Font(BRUSH_FILE, size)
        except (FileNotFoundError, OSError):
            _cache[key] = pygame.font.Font(None, size)
    return _cache[key]


_glyphs = {}


def has_glyph(font, ch):
    """True si la fuente tiene el carácter (lo compara con el cuadradito de 'no encontrado')."""
    key = (id(font), ch)
    if key not in _glyphs:
        missing = pygame.image.tobytes(font.render('\U0010FFFD', True, (0, 0, 0)), 'RGBA')
        _glyphs[key] = pygame.image.tobytes(font.render(ch, True, (0, 0, 0)), 'RGBA') != missing
    return _glyphs[key]


class MixedFont:
    """Fuente de interfaz que usa el pincel para los caracteres chinos y una fuente de
    símbolos para ★ ● ◀ si la principal no los tiene. Misma API que pygame.font.Font."""

    def __init__(self, size, bold=False):
        self.chain = [pygame.font.SysFont('segoeui,arial,dejavusans,freesans', size, bold=bold),
                      brush(int(size * 1.15)),
                      pygame.font.SysFont('segoeuisymbol,seguisym,dejavusans,freesans,arial', size, bold=bold)]

    def _font_for(self, ch):
        if ch.isspace() or ch.isascii():
            return self.chain[0]
        for f in self.chain:
            if has_glyph(f, ch):
                return f
        return self.chain[0]

    def _runs(self, text):
        runs = []
        for ch in text:
            f = self._font_for(ch)
            if runs and runs[-1][0] is f:
                runs[-1][1] += ch
            else:
                runs.append([f, ch])
        return runs

    def get_height(self):
        return self.chain[0].get_height()

    def size(self, text):
        return sum(f.size(t)[0] for f, t in self._runs(text)), self.get_height()

    def render(self, text, antialias=True, color=(0, 0, 0)):
        parts = [f.render(t, antialias, color) for f, t in self._runs(text)] or [self.chain[0].render('', antialias, color)]
        h = max(self.get_height(), max(p.get_height() for p in parts))
        surf = pygame.Surface((max(1, sum(p.get_width() for p in parts)), h), pygame.SRCALPHA)
        x = 0
        for p in parts:
            surf.blit(p, (x, (h - p.get_height()) // 2))
            x += p.get_width()
        return surf


def ui(size, bold=False):
    key = ('ui', size, bold)
    if key not in _cache:
        _cache[key] = MixedFont(size, bold)
    return _cache[key]


def wrap(text, font, width):
    """Corta un texto en líneas que entren en 'width' píxeles."""
    lines = []
    for paragraph in text.split('\n'):
        words = paragraph.split(' ')
        line = ''
        for word in words:
            test = (line + ' ' + word).strip()
            if font.size(test)[0] <= width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = word
        lines.append(line)
    return lines


def blit_center(screen, surface, center):
    screen.blit(surface, surface.get_rect(center=center))
