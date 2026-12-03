"""Panel derecho del modo historia: objetivo, reloj de generaciones, contadores, botones y pistas."""
import pygame
import fonts
from button import Button
from config import PANEL_X, PANEL_W, BOARD_Y, PAPER, RED

BUTTONS_Y = BOARD_Y + 328
CARDS_Y = BOARD_Y + 264


class Panel:
    BUTTONS = [('run', 'Soltar el rumor', 'Espacio', True), ('back', '◀ Atrás', 'B', False),
               ('edit', 'Editar', 'E', False), ('clear', 'Borrar', 'C', False),
               ('fast', 'Rápido: no', 'F', False), ('hint', 'Pista', 'H', False),
               ('sound', 'Sonido: sí', 'M', False), ('menu', 'Menú', 'Esc', False)]

    def __init__(self):
        self.buttons = {}
        y = BUTTONS_Y
        half = (PANEL_W - 8) // 2
        for i, (key, text, k, primary) in enumerate(self.BUTTONS):
            if i == 0:
                rect = (PANEL_X, y, PANEL_W, 46)
                y += 54
            else:
                col = (i - 1) % 2
                rect = (PANEL_X + col * (half + 8), y, half, 40)
                if col == 1:
                    y += 46
            self.buttons[key] = Button(rect, text, key, k, primary)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.buttons.values():
                if b.hit(event.pos):
                    return b.action
            for i, rect in enumerate(getattr(self, 'card_rects', [])):
                if rect.collidepoint(event.pos):
                    return f'card{i}'
        return None

    def draw(self, screen, goal, stats, hints, dial=None, dial_label='', cards=(), selected=0):
        x, y, w = PANEL_X, BOARD_Y - 6, PANEL_W
        body = fonts.ui(16)
        for line in fonts.wrap(goal, body, w)[:6]:
            screen.blit(body.render(line, True, PAPER), (x, y))
            y += 21
        if dial:
            dial.draw(screen, x, BOARD_Y + 122, w, dial_label)
        small = fonts.ui(15)
        for i, (label, value) in enumerate(stats):
            t = small.render(f'{label}: ', True, (190, 180, 160))
            v = fonts.ui(17, True).render(str(value), True, PAPER)
            px = x + (i % 2) * (w // 2 + 4)
            py = BOARD_Y + 196 + (i // 2) * 22
            screen.blit(t, (px, py))
            screen.blit(v, (px + t.get_width(), py - 1))
        self.card_rects = []
        if cards:
            cw = (w - 6 * (len(cards) - 1)) // len(cards)
            for i, card in enumerate(cards):
                rect = pygame.Rect(x + i * (cw + 6), CARDS_Y, cw, 56)
                self.card_rects.append(rect)
                on = i == selected
                pygame.draw.rect(screen, PAPER if on else (45, 40, 35), rect, border_radius=8)
                pygame.draw.rect(screen, RED if on else (110, 100, 88), rect, 2, border_radius=8)
                ch = fonts.brush(26).render(card.char, True, RED if on else PAPER)
                screen.blit(ch, ch.get_rect(midtop=(rect.centerx, rect.top + 3)))
                name = fonts.ui(12, True).render(f'{i + 1} {card.name}', True, (27, 26, 23) if on else (200, 190, 170))
                screen.blit(name, name.get_rect(midbottom=(rect.centerx, rect.bottom - 4)))
        for b in self.buttons.values():
            b.draw(screen)
        y = BUTTONS_Y + 54 + 46 * 4 + 6
        tip_font = fonts.ui(14)
        for i, text in enumerate(hints):
            lines = fonts.wrap(f'Pista {i + 1}: {text}', tip_font, w - 12)
            box_h = len(lines) * 18 + 8
            if y + box_h > 712:
                break
            pygame.draw.rect(screen, (45, 40, 35), (x, y, w, box_h), border_radius=4)
            pygame.draw.rect(screen, RED, (x, y, 4, box_h))
            for j, line in enumerate(lines):
                screen.blit(tip_font.render(line, True, PAPER), (x + 10, y + 4 + j * 18))
            y += box_h + 6
