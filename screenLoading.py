"""Pantalla de carga entre modos: el Juego de la Vida late de fondo mientras rotan mensajes."""
import pygame
import fonts
from config import WIDTH, HEIGHT, INK, PAPER, RED
from lifeLoader import LifeLoader
from screenBase import ScreenBase

MESSAGES = ['Sembrando rumores…', 'Contando vecinos…', 'Despertando al tigre…']
DURATION = 2.2


class ScreenLoading(ScreenBase):
    def __init__(self, screen, state, sounds):
        super().__init__(screen, state, sounds)
        self.card = pygame.Rect(WIDTH // 2 - 300, HEIGHT // 2 - 180, 600, 360)
        self.target = 'main'
        self.t = 0.0

    def enter(self):
        self.t = 0.0
        self.loader = LifeLoader(self.card.w - 20, self.card.h - 20, cell_size=14, cell_radius=3, density=0.28,
                                 fade_duration=0.92, max_opacity=0.32, step_interval=0.62, color=INK)

    def handle_event(self, event):
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN) and self.t > 0.3:
            self.go(self.target)

    def update(self, dt):
        self.t += dt
        self.loader.update(dt)
        if self.t >= DURATION:
            self.go(self.target)

    def draw(self):
        s = self.screen
        s.fill(INK)
        fade_out = max(0.0, min(1.0, (self.t - (DURATION - 0.45)) / 0.45))
        card = self.card.move(0, int(-8 * fade_out))
        pygame.draw.rect(s, (58, 42, 28), card.inflate(16, 16), border_radius=14)
        pygame.draw.rect(s, PAPER, card, border_radius=10)
        self.loader.draw(s, (card.x + 10, card.y + 10))
        plate = pygame.Surface((340, 150), pygame.SRCALPHA)
        pygame.draw.rect(plate, (*PAPER, 235), plate.get_rect(), border_radius=16)
        s.blit(plate, plate.get_rect(center=card.center))
        fonts.blit_center(s, fonts.brush(64).render('三人成虎', True, RED), (card.centerx, card.centery - 26))
        index = int(self.t / 0.75) % len(MESSAGES)
        local = (self.t % 0.75) / 0.3                      # el mensaje sube y aparece, como en la plantilla
        shown = min(1.0, local)
        msg = fonts.ui(20, True).render(MESSAGES[index], True, INK)
        msg.set_alpha(int(255 * shown))
        s.blit(msg, msg.get_rect(center=(card.centerx, card.centery + 36 + int(8 * (1 - shown)))))
        if fade_out:
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((27, 26, 23, int(255 * fade_out)))
            s.blit(veil, (0, 0))
