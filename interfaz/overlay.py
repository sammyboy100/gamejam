"""Rótulos con identidad, al estilo de los juegos góticos: título de zona, presentación del jefe,
aviso de otorongo y la pantalla de muerte WAÑUY."""
import pygame
import fonts
from config import LOW_W, LOW_H, BONE, CARMINE, CARMINE_LIGHT, OCHRE, INK, GOLD


def _alpha_for(t, total, fade_in=0.8, fade_out=0.8):
    if t < fade_in:
        return t / fade_in
    if t > total - fade_out:
        return max(0.0, (total - t) / fade_out)
    return 1.0


def _ornament(surface, cx, y, w, color, a):
    """Línea con rombos: un motivo de tocapu andino."""
    s = pygame.Surface((w, 7), pygame.SRCALPHA)
    pygame.draw.line(s, color, (0, 3), (w, 3), 1)
    for x in (w // 2 - 12, w // 2, w // 2 + 12):
        pygame.draw.polygon(s, color, [(x, 0), (x + 3, 3), (x, 6), (x - 3, 3)])
    s.set_alpha(int(255 * a))
    surface.blit(s, (cx - w // 2, y))


class Overlay:
    def __init__(self):
        self.kind = None
        self.t = 0.0
        self.total = 0.0
        self.lines = ()

    def show(self, kind, *lines):
        durations = {'zone': 5.0, 'boss': 3.6, 'banner': 2.6, 'death': 3.4, 'quipu': 1e9}     # el quipu espera a que el jugador termine de leer
        self.kind, self.lines, self.t, self.total = kind, lines, 0.0, durations[kind]

    def active(self):
        return self.kind is not None

    def modal(self):
        """El quipu pausa el juego hasta que el jugador lo cierre."""
        return self.kind == 'quipu'

    def can_close(self):
        return self.modal() and self.t > 0.6

    def close(self):
        self.kind = None

    def blocks_input(self):
        return self.kind in ('death',)

    def update(self, dt):
        if self.kind:
            self.t += dt
            if self.t >= self.total:
                self.kind = None

    def draw(self, surface):
        if not self.kind:
            return
        getattr(self, '_draw_' + self.kind)(surface)

    def _draw_zone(self, surface):
        a = _alpha_for(self.t, self.total, 1.0, 1.2)
        band = pygame.Surface((LOW_W, 94), pygame.SRCALPHA)
        band.fill((10, 8, 10, int(200 * a)))
        surface.blit(band, (0, 88))
        fonts.text(surface, self.lines[0], BONE, 30, (LOW_W // 2, 116), 'center', alpha=255 * a)
        _ornament(surface, LOW_W // 2, 134, int(200 * min(1, self.t / 1.4)), OCHRE, a)
        fonts.text(surface, self.lines[1], OCHRE, 15, (LOW_W // 2, 150), 'center', alpha=255 * a)
        if len(self.lines) > 2 and self.lines[2]:
            fonts.text(surface, self.lines[2], GOLD, 13, (LOW_W // 2, 170), 'center', alpha=255 * a)

    def _draw_boss(self, surface):
        k = min(1.0, self.t / 0.5) if self.t < self.total - 0.5 else max(0.0, (self.total - self.t) / 0.5)
        bar = int(34 * k)                              # bandas de cine
        pygame.draw.rect(surface, INK, (0, 0, LOW_W, bar))
        pygame.draw.rect(surface, INK, (0, LOW_H - bar, LOW_W, bar))
        if self.t > 0.6:
            a = _alpha_for(self.t - 0.6, self.total - 0.6, 0.5, 0.6)
            slide = int((1 - min(1, (self.t - 0.6) / 0.6)) * 40)
            name = fonts.text(surface, self.lines[0], BONE, 24, (30 + slide, LOW_H - 60), 'midleft', alpha=255 * a)
            fonts.text(surface, self.lines[1], CARMINE_LIGHT, 14, (34 + slide, LOW_H - 40), 'midleft', alpha=255 * a)
            _ornament(surface, 30 + name.w // 2 + slide, LOW_H - 49, name.w, CARMINE, a)

    def _draw_quipu(self, surface):
        """Texto de un quipu de memoria: lo que contaron las cuerdas."""
        a = min(1.0, self.t / 0.35)
        dim = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
        dim.fill((6, 4, 6, int(170 * a)))
        surface.blit(dim, (0, 0))
        lines = fonts.wrap(self.lines[1], fonts.gothic(13), 300)[:5]
        camino = self.lines[2] if len(self.lines) > 2 and self.lines[2] else ''
        path = fonts.wrap(camino, fonts.gothic(12), 290)[:2] if camino else []
        box = pygame.Rect(0, 0, 340, 92 + len(lines) * 15 + (len(path) * 14 + 8 if path else 0))
        box.center = (LOW_W // 2, LOW_H // 2 - 6)
        paper = pygame.Surface(box.size, pygame.SRCALPHA)
        paper.fill((22, 15, 12, int(235 * a)))
        surface.blit(paper, box.topleft)
        pygame.draw.rect(surface, OCHRE, box, 1)
        pygame.draw.rect(surface, (90, 64, 36), box.inflate(-6, -6), 1)
        from quipu import _sprite
        img = _sprite()
        top = box.y + 10
        if img:
            icon = img.copy()
            icon.set_alpha(int(255 * a))
            surface.blit(icon, (box.centerx - icon.get_width() // 2, top))
            top += icon.get_height() + 4
        fonts.text(surface, self.lines[0], GOLD, 15, (box.centerx, top), 'midtop', alpha=255 * a)
        _ornament(surface, box.centerx, top + 22, 120, OCHRE, a)
        for i, line in enumerate(lines):
            fonts.text(surface, line, BONE, 13, (box.centerx, top + 30 + i * 15), 'midtop', alpha=255 * a)
        y = top + 30 + len(lines) * 15 + 6
        for i, line in enumerate(path):          # el consejo del camino, en ocre
            fonts.text(surface, line, OCHRE, 12, (box.centerx, y + i * 14), 'midtop', alpha=255 * a)
        if self.can_close() and int(self.t * 2.5) % 3:
            fonts.text(surface, '[ENTER] continuar', (200, 180, 150), 10, (box.centerx, box.bottom - 6), 'midbottom')

    def _draw_banner(self, surface):
        a = _alpha_for(self.t, self.total, 0.3, 0.8)
        fonts.text(surface, self.lines[0], CARMINE_LIGHT, 20, (LOW_W // 2, 70), 'center', alpha=255 * a)
        _ornament(surface, LOW_W // 2, 84, 160, CARMINE, a)

    def _draw_death(self, surface):
        k = min(1.0, self.t / 0.9)
        veil = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
        veil.fill((60, 4, 12, int(170 * k)))
        surface.blit(veil, (0, 0))
        pygame.draw.rect(surface, INK, (0, LOW_H // 2 - 30, LOW_W, 60))
        if self.t > 0.5:
            a = _alpha_for(self.t - 0.5, self.total - 0.5, 0.6, 0.6)
            fonts.clear_queue()           # el velo de la muerte tapa todo lo demás
            fonts.text(surface, 'Wañuy', CARMINE_LIGHT, 40, (LOW_W // 2, LOW_H // 2 - 6), 'center', alpha=255 * a)
            fonts.text(surface, self.lines[0] if self.lines else 'el nudo se deshizo', BONE, 13,
                       (LOW_W // 2, LOW_H // 2 + 18), 'center', alpha=255 * a)
