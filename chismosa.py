"""La chismosa: figura grande con abanico rojo junto al lugar de donde salen los chismes."""
import pygame
import fonts
from building import Building
from config import INK, RED, PAPER


class Chismosa(Building):
    def draw(self, screen, ox, oy, cell, t=0):
        x, y = self.pos(ox, oy, cell)
        base = y + cell
        pygame.draw.polygon(screen, (42, 38, 34), [(x - 10, base), (x + 10, base), (x + 5, base - 26), (x - 5, base - 26)])
        pygame.draw.circle(screen, (42, 38, 34), (x, base - 32), 7)
        fan = pygame.Rect(x + 4, base - 30, 22, 22)
        pygame.draw.arc(screen, RED, fan, 0.2, 2.4, 9)
        tag = fonts.ui(13, True).render('La chismosa', True, INK)
        bg = tag.get_rect(midbottom=(x, base - 42)).inflate(10, 4)
        pygame.draw.rect(screen, PAPER, bg, border_radius=4)
        screen.blit(tag, tag.get_rect(center=bg.center))
