"""Base de todas las pantallas: el mismo ciclo loop() que usa ScreenGame en el Galaga."""
import pygame
from config import FPS


class ScreenBase:
    def __init__(self, screen, state, sounds):
        self.screen = screen
        self.state = state          # GameState compartido
        self.sounds = sounds        # SoundManager compartido
        self.clock = pygame.time.Clock()
        self.next_screen = None
        self.finished = False

    def enter(self):
        """Se llama cada vez que se entra a la pantalla."""

    def go(self, name):
        self.next_screen = name
        self.finished = True

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self):
        pass

    def loop(self):
        self.finished = False
        self.next_screen = None
        while not self.finished:
            dt = min(0.05, self.clock.tick(FPS) / 1000)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                self.handle_event(event)
            self.update(dt)
            self.sounds.update(dt)
            self.draw()
            pygame.display.update()
        return self.next_screen
