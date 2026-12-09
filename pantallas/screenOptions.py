"""Opciones: volumen de música y efectos, pantalla completa. Se guardan al salir."""
import pygame
import fonts
from screenBase import ScreenBase, toggle_fullscreen
from menuList import MenuList
from config import LOW_W, LOW_H, BONE, OCHRE, GOLD, CARMINE, NIGHT, STONE_DARK

ITEMS = [('music', 'Música', True), ('sfx', 'Efectos', True), ('fullscreen', 'Pantalla completa', True), ('back', 'Volver', True)]


class ScreenOptions(ScreenBase):
    def __init__(self, window, state, sounds, music, settings):
        super().__init__(window, state, sounds)
        self.settings = settings
        self.menu = MenuList(ITEMS, 120, 100, gap=30, size=17)
        self.t = 0.0

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        key = self.menu.current()[0]
        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
        elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d) and key in ('music', 'sfx'):
            step = 0.1 if event.key in (pygame.K_RIGHT, pygame.K_d) else -0.1
            self.settings[key] = round(min(1.0, max(0.0, self.settings[key] + step)), 1)
            self.sounds.set_volumes(self.settings['music'], self.settings['sfx'])
            self.sounds.play('whip')
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
            if key == 'fullscreen':
                self.settings['fullscreen'] = not self.settings['fullscreen']
                toggle_fullscreen()
            elif key == 'back':
                self._leave()
        elif event.key == pygame.K_ESCAPE:
            self._leave()

    def _leave(self):
        self.settings.save()
        self.go('title')

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        surface.fill(NIGHT)
        fonts.text(surface, 'Opciones', BONE, 30, (LOW_W // 2, 46), 'center')
        self.menu.draw(surface, self.t)
        for i, key in enumerate(('music', 'sfx')):
            y = 100 + i * 30
            x0, w = 270, 110
            pygame.draw.rect(surface, STONE_DARK, (x0, y - 3, w, 6))
            pygame.draw.rect(surface, CARMINE, (x0, y - 3, int(w * self.settings[key]), 6))
            for k in range(11):        # nudos del quipu como marcas
                pygame.draw.circle(surface, OCHRE, (x0 + k * w // 10, y), 1)
            fonts.text(surface, f'{int(self.settings[key] * 100)}%', BONE, 12, (x0 + w + 8, y), 'midleft')
        state = 'Sí' if self.settings['fullscreen'] else 'No'
        fonts.text(surface, state, GOLD, 17, (270, 160), 'midleft')
        fonts.text(surface, '[W] [S] elegir   [A] [D] ajustar   [ESC] volver', (150, 132, 116), 10, (LOW_W // 2, LOW_H - 10), 'center')
