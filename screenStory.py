"""Pantallas de historia: la fábula al inicio y el epílogo al final."""
import pygame
from background import Background
from config import WIDTH, HEIGHT
from overlay import Overlay
from screenBase import ScreenBase


class ScreenStory(ScreenBase):
    def __init__(self, screen, state, sounds, pages, next_screen):
        super().__init__(screen, state, sounds)
        self.pages = pages
        self.after = next_screen
        self.page = 0
        self.overlay = Overlay()
        self.bg = pygame.Surface((WIDTH, HEIGHT))
        Background.scenery(self.bg, self.bg.get_rect(), seed=11)

    def enter(self):
        self.sounds.ambient()
        self.page = 0
        self.show_page()

    def show_page(self):
        p = self.pages[self.page]
        last = self.page == len(self.pages) - 1
        self.overlay.show(title=p.get('title', ''), big=p.get('big', ''), lines=p.get('lines', []),
                          say=p.get('say', []), dim=False,
                          buttons=[('Empezar' if last and self.after == 'game' else 'Siguiente', 'next'),
                                   ('Menú', 'menu')])

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.go('main')
            return
        action = self.overlay.handle_event(event)
        if action == 'menu':
            self.go('main')
        elif action == 'next':
            self.sounds.play('click')
            self.page += 1
            if self.page >= len(self.pages):
                self.go(self.after)
            else:
                self.show_page()

    def draw(self):
        self.screen.blit(self.bg, (0, 0))
        self.overlay.draw(self.screen)
