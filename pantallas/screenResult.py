"""Resultados. En la victoria: el final alcanzado, huacas, quipus, tiempo y muertes.
En la derrota: reintentar el nivel donde caíste (elegido por defecto) o volver al menú."""
import pygame
import fonts
from screenBase import ScreenBase
from menuList import MenuList
from config import LOW_W, LOW_H, BONE, OCHRE, CARMINE, CARMINE_LIGHT, GOLD, NIGHT

ENDINGS = {'final': ('Kutimusaq', 'el alma del Inca volvió a la tierra; la conquista recién empieza')}


class ScreenResult(ScreenBase):
    def __init__(self, window, state, sounds, music):
        super().__init__(window, state, sounds)
        self.music = music
        self.t = 0.0
        self.menu = MenuList([('retry', 'Reintentar el nivel', True), ('title', 'Volver al menú', True)],
                             LOW_W // 2, 196, gap=20, size=16, align='center')

    def enter(self):
        self.t = 0.0
        self.menu.index = 0
        self.sounds.play_music(self.music.get('final', 'menu'))

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN or self.t < 1.2:
            return
        if not self.state.won:
            if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.menu.move(1)
                self.sounds.play('text')
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
                self.go(self.menu.current()[0])
            elif event.key == pygame.K_ESCAPE:
                self.go('title')
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE, pygame.K_j):
            self.go('name_entry')             # tu nombre para el ranking, y después los créditos

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        surface.fill(NIGHT)
        st = self.state
        m, s = divmod(int(st.time), 60)
        if st.won:
            name, sub = ENDINGS[st.ending()]
            fonts.text(surface, f'Final: {name}', GOLD, 32, (LOW_W // 2, 46), 'center')
            fonts.text(surface, sub, BONE, 14, (LOW_W // 2, 72), 'center')
            rows = [('Huacas purificadas', str(st.purified)), ('Huacas destruidas', str(st.destroyed)),
                    ('Quipus encontrados', f'{st.quipus}/{max(st.quipus_total, st.quipus)}'),
                    ('Tiempo', f'{m}:{s:02d}'), ('Muertes', str(st.deaths))]
        else:
            fonts.text(surface, 'Inkarry volvió a caer', CARMINE_LIGHT, 32, (LOW_W // 2, 56), 'center')
            fonts.text(surface, 'pero lo enterrado vuelve a crecer', BONE, 14, (LOW_W // 2, 84), 'center')
            rows = [('Tiempo', f'{m}:{s:02d}'), ('Voces reunidas', f'{st.voices}/3')]
        for i, (k, v) in enumerate(rows):
            if self.t > 0.5 + i * 0.3:
                fonts.text(surface, k, OCHRE, 15, (140, 100 + i * 19))
                fonts.text(surface, v, BONE, 15, (340, 100 + i * 19), 'topright')
        if not st.won and self.t > 1.2:
            self.menu.draw(surface, self.t)
        elif st.won and self.t > 2.0 and int(self.t * 2) % 2:
            fonts.text(surface, 'ENTER para continuar', BONE, 13, (LOW_W // 2, 232), 'center')
        fonts.text(surface, 'InCarry, hecho con PyGame para la Game Jam 2026', (130, 116, 104), 10, (LOW_W // 2, LOW_H - 4), 'midbottom')
