"""Cartel central (inicio de acto, victoria, derrota, historia) con botones."""
import pygame
import fonts
from button import Button
from config import WIDTH, HEIGHT, INK, PAPER, RED, GOLD


class Overlay:
    def __init__(self):
        self.active = False
        self.big = ''
        self.title = ''
        self.lines = []
        self.say = []
        self.stars = None
        self.buttons = []
        self.big_color = RED
        self.dim = True
        self.bottom = None
        self.top = None

    def show(self, title='', lines=(), say=(), big='', buttons=(), stars=None, big_color=RED, dim=True,
             bottom=None, top=None):
        """buttons: lista de (texto, acción). El primero es el principal (Enter).
        bottom: si se da, el cartel queda pequeño abajo (con su borde inferior en esa 'y') y no tapa el tablero."""
        self.active = True
        self.bottom = bottom
        self.top = top
        self.big, self.title = big, title
        self.lines, self.say = list(lines), list(say)
        self.stars, self.big_color, self.dim = stars, big_color, dim
        self.buttons = []
        total_w = sum(max(180, fonts.ui(16, True).size(t)[0] + 40) for t, _ in buttons) + 14 * (len(buttons) - 1)
        x = WIDTH // 2 - total_w // 2
        for i, (text, action) in enumerate(buttons):
            w = max(180, fonts.ui(16, True).size(text)[0] + 40)
            btn = Button((x, 0, w, 46), text, action, primary=i == 0)
            btn.base_x = x
            self.buttons.append(btn)
            x += w + 14

    def hide(self):
        self.active = False

    def handle_event(self, event):
        """Devuelve la acción elegida o None."""
        if not self.active:
            return None
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) and self.buttons:
            return self.buttons[0].action
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.buttons:
                if b.hit(event.pos):
                    return b.action
        return None

    def draw(self, screen):
        if not self.active:
            return
        if self.dim:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((27, 26, 23, 150))
            screen.blit(shade, (0, 0))
        width = 760
        parts = []
        if self.big:
            size = (96 if len(self.big) <= 2 else 84) if self.bottom is None and self.top is None else 54
            parts.append(fonts.brush(size).render(self.big, True, self.big_color))
        if self.title:
            parts.append(fonts.ui(30, True).render(self.title, True, INK))
        if self.stars is not None:
            parts.append(fonts.ui(30, True).render('★' * self.stars + '☆' * (3 - self.stars), True, GOLD))
        italic = fonts.ui(19, True)
        for text in self.say:      # primero el diálogo de la fábula, después la explicación
            for line in fonts.wrap(text, italic, width - 80):
                parts.append(italic.render(line, True, (90, 70, 55)))
        body = fonts.ui(19)
        for text in self.lines:
            for line in fonts.wrap(text, body, width - 80):
                parts.append(body.render(line, True, INK))
        height = sum(p.get_height() + 8 for p in parts) + (80 if self.buttons else 30) + 30
        box = pygame.Rect(0, 0, width, height)
        box.center = (WIDTH // 2, HEIGHT // 2)
        if self.bottom is not None:
            box.width = 900
            box.midbottom = (502, self.bottom)
        elif self.top is not None:
            box.width = 900
            box.midtop = (502, self.top)
        pygame.draw.rect(screen, (58, 42, 28), box.inflate(16, 16), border_radius=10)
        pygame.draw.rect(screen, PAPER, box, border_radius=8)
        y = box.top + 24
        for p in parts:
            screen.blit(p, p.get_rect(midtop=(box.centerx, y)))
            y += p.get_height() + 8
        shift = box.centerx - WIDTH // 2
        for b in self.buttons:
            b.rect.top = y + 14
            b.rect.x = b.base_x + shift
            b.draw(screen, dark_bg=False)
