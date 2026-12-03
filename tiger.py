"""El final: un tigre (虎) hecho de bloques que sube desde el suelo."""
import random
import pygame
import fonts
from config import INK, RED


class Tiger:
    SIZE = 44

    def __init__(self, center, block=10, color=RED):
        self.center = center
        self.block = block
        self.t = 0.0
        glyph = fonts.brush(int(self.SIZE * 0.95)).render('虎', True, (0, 0, 0))
        canvas = pygame.Surface((self.SIZE, self.SIZE), pygame.SRCALPHA)
        canvas.blit(glyph, glyph.get_rect(center=(self.SIZE // 2, self.SIZE // 2 + 2)))
        rnd = random.Random(1)
        self.blocks = []
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if canvas.get_at((c, r)).a > 120:
                    col = color if rnd.random() < 0.85 else INK
                    delay = rnd.random() * 0.9 + (self.SIZE - r) / self.SIZE * 0.6
                    self.blocks.append((c, r, col, delay))

    def update(self, dt):
        self.t += dt

    def done(self):
        return self.t > 2.4

    def draw(self, screen):
        cx, cy = self.center
        b = self.block
        top = cy - self.SIZE * b // 2
        left = cx - self.SIZE * b // 2
        for c, r, col, delay in self.blocks:
            p = max(0.0, min(1.0, (self.t - delay) / 0.7))
            if p <= 0:
                continue
            e = 1 - (1 - p) ** 3
            y = top + r * b + (1 - e) * 320
            s = max(1, int(b * e))
            rect = pygame.Rect(left + c * b + (b - s) // 2, int(y), s, s)
            pygame.draw.rect(screen, col, rect)
            if s > 4:
                pygame.draw.line(screen, tuple(min(255, v + 50) for v in col), rect.topleft, rect.topright)
