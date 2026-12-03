"""Marcador del Modo Versus: llegadas al rey (一 二 三) y energía de cada rumor."""
import pygame
import fonts
from config import INK, PAPER, WIDTH
from player import MAX_ENERGY


class Score:
    def draw(self, screen, players, y=20):
        n = len(players)
        w = min(300, (WIDTH - 40 - 10 * (n - 1)) // n)
        x = (WIDTH - (w * n + 10 * (n - 1))) // 2
        for p in players:
            card = pygame.Rect(x, y, w, 52)
            pygame.draw.rect(screen, PAPER, card, border_radius=8)
            pygame.draw.rect(screen, p.color, (card.x, card.y, 8, card.h), border_top_left_radius=8, border_bottom_left_radius=8)
            name = p.name + ('  CPU' if p.is_cpu else '')
            screen.blit(fonts.ui(17, True).render(name, True, INK), (card.x + 16, card.y + 6))
            for i in range(MAX_ENERGY):
                col = p.color if i < int(p.energy) else (210, 200, 180)
                pygame.draw.rect(screen, col, (card.x + 16 + i * 12, card.y + 32, 9, 12), border_radius=2)
            for i, ch in enumerate('一二三'):
                box = pygame.Rect(card.right - 40 - (2 - i) * 34, card.y + 10, 30, 30)
                if i < p.score:
                    pygame.draw.rect(screen, p.color, box, border_radius=5)
                    fonts.blit_center(screen, fonts.brush(24).render(ch, True, (255, 255, 255)), box.center)
                else:
                    pygame.draw.rect(screen, p.color, box, 2, border_radius=5)
            x += w + 10
