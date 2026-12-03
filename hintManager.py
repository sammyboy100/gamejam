"""Pistas progresivas: de lo general a la solución. Cada una cuesta tiempo."""
import math
import pygame
from config import RED, HINT_PENALTY


class HintManager:
    def __init__(self):
        self.hints = []
        self.shown = 0
        self.penalty = HINT_PENALTY
        self.allowed = True

    def load(self, hints):
        self.hints = hints
        self.shown = 0

    def can_reveal(self):
        return self.allowed and self.shown < len(self.hints)

    def reveal(self):
        """Muestra la siguiente pista. Devuelve los segundos de castigo."""
        if not self.can_reveal():
            return 0
        self.shown += 1
        return self.penalty

    def texts(self):
        return [h['text'] for h in self.hints[:self.shown]]

    def draw(self, screen, ox, oy, cell, t):
        for h in self.hints[:self.shown]:
            if h['band']:
                r0, r1, d0, d1 = h['band']
                tint = pygame.Surface((cell, cell), pygame.SRCALPHA)
                tint.fill((*RED, 46))
                for r in range(r0, r1 + 1):
                    for d in range(d0, d1 + 1):
                        c = r + d
                        if 0 <= c < 40:
                            screen.blit(tint, (ox + c * cell, oy + r * cell))
            pulse = 0.5 + 0.5 * math.sin(t * 5)
            col = (int(RED[0]), int(RED[1] + 60 * pulse), int(RED[2] + 40 * pulse))
            for r, c in h['ghost']:
                cx, cy = ox + c * cell + cell // 2, oy + r * cell + cell // 2
                s = cell // 2 - 2
                pygame.draw.polygon(screen, col, [(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], 3)
