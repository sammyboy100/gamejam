"""Botón clicable con atajo de teclado."""
import pygame
import fonts
from config import INK, PAPER, RED


class Button:
    def __init__(self, rect, text, action, key_label='', primary=False):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action = action
        self.key_label = key_label
        self.primary = primary
        self.enabled = True
        self.visible = True

    def hit(self, pos):
        return self.visible and self.enabled and self.rect.collidepoint(pos)

    def draw(self, screen, dark_bg=True):
        if not self.visible:
            return
        hover = self.rect.collidepoint(pygame.mouse.get_pos()) and self.enabled
        if self.primary:
            bg, fg, border = RED, (255, 255, 255), RED
        elif dark_bg:
            bg, fg, border = ((60, 55, 48) if hover else INK), PAPER, PAPER
        else:
            bg, fg, border = ((230, 220, 196) if hover else PAPER), INK, INK
        surf = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        alpha = 255 if self.enabled else 90
        pygame.draw.rect(surf, (*bg, alpha), surf.get_rect(), border_radius=8)
        pygame.draw.rect(surf, (*border, alpha), surf.get_rect(), 2, border_radius=8)
        label = fonts.ui(16, True).render(self.text, True, fg)
        label.set_alpha(alpha)
        if self.key_label:
            k = fonts.ui(12, True).render(self.key_label, True, fg)
            k.set_alpha(int(alpha * 0.6))
            surf.blit(k, k.get_rect(midright=(self.rect.w - 8, self.rect.h // 2)))
            surf.blit(label, label.get_rect(midleft=(12, self.rect.h // 2)))
        else:
            surf.blit(label, label.get_rect(center=(self.rect.w // 2, self.rect.h // 2)))
        screen.blit(surf, self.rect.topleft)
