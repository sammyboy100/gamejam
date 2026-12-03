"""El palacio del rey (王宫): la meta de los rumores."""
import pygame
from building import Building
from config import INK, RED, RED_DARK


class Palace(Building):
    def __init__(self, zone, need=1):
        super().__init__(zone.r + zone.h - 3, zone.c + zone.w - 5)
        self.flash = 0.0
        self.need = need          # cuántas veces tiene que oír el rey
        self.heard = 0

    def draw(self, screen, ox, oy, cell):
        x, y = self.pos(ox, oy, cell)
        w = cell * 4
        pygame.draw.rect(screen, RED_DARK, (x, y + cell * 2, w, cell // 2 + 4), border_radius=2)
        for i in range(4):
            px = x + 8 + i * (w - 16) // 3
            pygame.draw.rect(screen, RED, (px - 3, y + cell - 2, 6, cell + 8))
        roof = [(x - 10, y + cell), (x + 10, y + 4), (x + w - 10, y + 4), (x + w + 10, y + cell)]
        pygame.draw.polygon(screen, INK, roof)
        pygame.draw.polygon(screen, INK, [(x + 6, y + 6), (x + w // 2, y - cell // 2 - 4), (x + w - 6, y + 6)])
        if self.flash > 0:
            glow = pygame.Surface((w + 40, cell * 3 + 20), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (255, 240, 200, int(180 * self.flash)), glow.get_rect(), 6)
            screen.blit(glow, (x - 20, y - 10))
        self.label(screen, '王宫', (x + w // 2, y - cell - 4), RED, 34)
        if self.need > 1:   # el oído del rey: 一 二 三
            for i, ch in enumerate('一二三'[:self.need]):
                bx = x + w // 2 + (i - 1) * 34
                box = pygame.Rect(0, 0, 30, 30)
                box.center = (bx, y - cell * 2 - 14)
                pygame.draw.rect(screen, RED if i < self.heard else (250, 244, 230), box, border_radius=15)
                pygame.draw.rect(screen, RED, box, 2, border_radius=15)
                self.label(screen, ch, box.center, (255, 255, 255) if i < self.heard else RED, 22)

    def update(self, dt):
        self.flash = max(0.0, self.flash - dt * 0.8)
