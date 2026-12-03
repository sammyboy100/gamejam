"""Una zona rectangular del pueblo (zona de susurros, palacio, casa...)."""
import pygame


class Zone:
    def __init__(self, r, c, h, w):
        self.r, self.c, self.h, self.w = r, c, h, w

    @classmethod
    def from_list(cls, data):
        return cls(*data) if data else None

    def contains(self, r, c):
        return self.r <= r < self.r + self.h and self.c <= c < self.c + self.w

    def rect(self, ox, oy, cell):
        return pygame.Rect(ox + self.c * cell, oy + self.r * cell, self.w * cell, self.h * cell)

    def draw(self, screen, ox, oy, cell, color, alpha=40, border=True):
        rect = self.rect(ox, oy, cell)
        tint = pygame.Surface(rect.size, pygame.SRCALPHA)
        tint.fill((*color, alpha))
        screen.blit(tint, rect.topleft)
        if border:
            # borde punteado
            for x in range(rect.left, rect.right, 10):
                pygame.draw.line(screen, color, (x, rect.top), (min(x + 5, rect.right), rect.top), 2)
                pygame.draw.line(screen, color, (x, rect.bottom - 1), (min(x + 5, rect.right), rect.bottom - 1), 2)
            for y in range(rect.top, rect.bottom, 10):
                pygame.draw.line(screen, color, (rect.left, y), (rect.left, min(y + 5, rect.bottom)), 2)
                pygame.draw.line(screen, color, (rect.right - 1, y), (rect.right - 1, min(y + 5, rect.bottom)), 2)
