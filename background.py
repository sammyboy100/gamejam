"""Fondo de tinta: papel, montañas, sol rojo y el marco de madera del tablero."""
import random
import pygame
from config import WIDTH, HEIGHT, INK, PAPER, PAPER_DARK, WOOD, RED, BOARD_X, BOARD_Y, BOARD_W, BOARD_H, CELL, COLS, ROWS


class Background:
    def __init__(self, with_board=True):
        self.image = pygame.Surface((WIDTH, HEIGHT))
        self.image.fill(INK)
        if with_board:
            self._draw_board()

    def _draw_board(self):
        img = self.image
        frame = pygame.Rect(BOARD_X - 10, BOARD_Y - 10, BOARD_W + 20, BOARD_H + 20)
        pygame.draw.rect(img, WOOD, frame, border_radius=6)
        pygame.draw.rect(img, (107, 74, 46), frame, 2, border_radius=6)
        paper = pygame.Surface((BOARD_W, BOARD_H))
        paper.fill(PAPER_DARK)
        rnd = random.Random(7)
        for _ in range(2500):   # fibras del papel de arroz
            x, y = rnd.randrange(BOARD_W), rnd.randrange(BOARD_H)
            shade = rnd.randrange(200, 222)
            pygame.draw.line(paper, (shade + 10, shade, shade - 25), (x, y), (x + rnd.randrange(2, 8), y))
        for c in range(COLS + 1):
            pygame.draw.line(paper, (205, 192, 162), (c * CELL, 0), (c * CELL, BOARD_H))
        for r in range(ROWS + 1):
            pygame.draw.line(paper, (205, 192, 162), (0, r * CELL), (BOARD_W, r * CELL))
        img.blit(paper, (BOARD_X, BOARD_Y))

    @staticmethod
    def scenery(surface, rect, seed=3):
        """Montañas de tinta y sol rojo (para menú y pantallas de historia)."""
        pygame.draw.rect(surface, PAPER, rect)
        pygame.draw.circle(surface, RED, (rect.right - 170, rect.top + 120), 56)
        rnd = random.Random(seed)
        for layer, (shade, base) in enumerate([((165, 157, 143), 0.62), ((120, 112, 100), 0.74), ((78, 72, 64), 0.86)]):
            pts = [(rect.left, rect.bottom)]
            x = rect.left
            while x <= rect.right + 40:
                y = rect.top + rect.height * base - rnd.randrange(20, 110 - layer * 20)
                pts.append((x, y))
                x += rnd.randrange(50, 120)
            pts.append((rect.right, rect.bottom))
            pygame.draw.polygon(surface, shade, pts)

    def draw(self, screen):
        screen.blit(self.image, (0, 0))
