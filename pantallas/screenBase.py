"""Base de las pantallas: se dibuja en la pantalla chica (480x270) y se agranda al final."""
import asyncio
import sys
import pygame
import fonts
from config import FPS, LOW_W, LOW_H


_windowed_size = None


def window_size():
    """Ventana al mayor tamaño entero que entra en el monitor (x3 en Full HD)."""
    if sys.platform == 'emscripten':          # versión web (pygbag): tamaño fijo x2
        return LOW_W * 2, LOW_H * 2
    try:
        dw, dh = pygame.display.get_desktop_sizes()[0]
    except (pygame.error, IndexError):
        dw, dh = LOW_W * 2, LOW_H * 2
    scale = max(1, min((dw - 60) // LOW_W, (dh - 110) // LOW_H))
    return LOW_W * scale, LOW_H * scale


def is_fullscreen():
    surf = pygame.display.get_surface()
    return bool(surf and surf.get_flags() & pygame.FULLSCREEN)


def toggle_fullscreen():
    if is_fullscreen():
        pygame.display.set_mode(window_size())
    else:
        pygame.display.set_mode((0, 0), pygame.FULLSCREEN)


class ScreenBase:
    def __init__(self, window, state, sounds):
        self.window = window
        self.low = pygame.Surface((LOW_W, LOW_H))
        self.state = state
        self.sounds = sounds
        self.clock = pygame.time.Clock()
        self.next_screen = None
        self.finished = False

    def enter(self):
        pass

    def go(self, name):
        self.next_screen = name
        self.finished = True

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass

    def present(self):
        """Agranda la pantalla chica al mayor múltiplo entero que entra (pixeles nítidos),
        la centra, y encima dibuja el texto a resolución real."""
        window = pygame.display.get_surface()
        ww, wh = window.get_size()
        scale = max(1, min(ww // LOW_W, wh // LOW_H))
        size = (LOW_W * scale, LOW_H * scale)
        offset = ((ww - size[0]) // 2, (wh - size[1]) // 2)
        if offset != (0, 0):
            window.fill((0, 0, 0))
        if scale == 1:
            window.blit(self.low, offset)
        else:
            window.blit(pygame.transform.scale(self.low, size), offset)
        fonts.flush(window, scale, offset)
        pygame.display.update()

    async def loop(self):
        self.finished = False
        self.next_screen = None
        while not self.finished:
            dt = min(0.033, self.clock.tick(FPS) / 1000)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                    toggle_fullscreen()
                self.handle_event(event)
            self.update(dt)
            self.sounds.update(dt)
            self.draw(self.low)
            self.present()
            await asyncio.sleep(0)       # cede el control al navegador (necesario en la versión web)
        return self.next_screen
