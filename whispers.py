"""El pueblo susurra: globos cortos sobre la gente que empieza a creer (o a olvidar) un rumor."""
import random
import numpy as np
import pygame
import fonts
from config import CELL, INK, PAPER, RED

PHRASES = {
    'rumor': ['¿Oíste…?', 'Dicen que…', '¡Un tigre!', 'Lo vi yo mismo', 'En el mercado…', '¡Es verdad!',
              'Me lo contaron', '¡Cuidado!', 'Un tigre enorme'],
    'truth': ['¡Es mentira!', 'Pang Cong es inocente', 'La verdad es…', 'No le crean', '¡Él no fue!'],
    'gossip': ['Es un ladrón', '¡Ladrón!', 'Robó algo…', 'Cuídense de él', 'Yo lo vi robar'],
    'doubt': ['¿Será?', 'No sé…', 'Hmm…', '¿Quién dijo?'],
    'forget': ['Bah, mentira', '¿Tigre? No…', 'Ya no sé', 'Puro chisme', 'Qué tontería'],
}


class Whisper:
    LIFE = 1.5

    def __init__(self, text, x, y, color, tail):
        self.text, self.x, self.y = text, x, y
        self.color = color
        self.tail = tail
        self.t = 0.0
        label = fonts.ui(13, True).render(text, True, (255, 255, 255) if color != PAPER else INK)
        self.surface = pygame.Surface((label.get_width() + 14, label.get_height() + 6), pygame.SRCALPHA)
        pygame.draw.rect(self.surface, color, self.surface.get_rect(), border_radius=7)
        if color == PAPER:
            pygame.draw.rect(self.surface, INK, self.surface.get_rect(), 1, border_radius=7)
        self.surface.blit(label, (7, 3))

    def update(self, dt):
        self.t += dt
        return self.t < self.LIFE

    def draw(self, screen, bounds):
        p = self.t / self.LIFE
        alpha = int(255 * min(1.0, self.t / 0.15) * (1 - max(0.0, (p - 0.65) / 0.35)))
        rect = self.surface.get_rect(midbottom=(self.x, int(self.y - 26 - 22 * p)))
        rect.clamp_ip(bounds)
        self.surface.set_alpha(alpha)
        screen.blit(self.surface, rect)
        if self.tail and alpha > 60:
            pygame.draw.line(screen, self.color, (rect.centerx, rect.bottom), (self.x, int(self.y - 18 - 10 * p)), 2)


class WhisperManager:
    """Elige pocas personas por generación para que el pueblo 'hable' sin llenar la pantalla."""

    def __init__(self, ox, oy, bounds, max_alive=6):
        self.ox, self.oy = ox, oy
        self.bounds = pygame.Rect(bounds)
        self.max_alive = max_alive
        self.items = []
        self.cooldown = 0.0
        self.rng = random.Random()

    def clear(self):
        self.items = []

    def spawn(self, r, c, kind, color):
        text = self.rng.choice(PHRASES[kind])
        x, y = self.ox + c * CELL + CELL // 2, self.oy + r * CELL + CELL // 2
        self.items.append(Whisper(text, x, y, color, tail=True))

    def on_generation(self, births, deaths, grid, kinds, colors):
        """births/deaths: máscaras. kinds: color->tipo de frase. colors: color->color del globo."""
        if self.cooldown > 0 or len(self.items) >= self.max_alive:
            return
        cells = list(zip(*np.nonzero(births)))
        if cells:
            r, c = self.rng.choice(cells)
            v = int(grid[r, c])
            if v in kinds:
                self.spawn(r, c, kinds[v], colors.get(v, RED))
                self.cooldown = 0.35
                return
        gone = list(zip(*np.nonzero(deaths)))
        if gone and self.rng.random() < 0.35:
            r, c = self.rng.choice(gone)
            self.spawn(r, c, 'forget', PAPER)
            self.cooldown = 0.35

    def update(self, dt):
        self.cooldown -= dt
        self.items = [w for w in self.items if w.update(dt)]

    def draw(self, screen):
        for w in self.items:
            w.draw(screen, self.bounds)
