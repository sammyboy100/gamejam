"""Menú principal de InCARRY: el rostro de Inkarry en la oscuridad, el título y las opciones."""
import math
import os
import random
import pygame
import fonts
from screenBase import ScreenBase
from background import Background
from camera import Camera
from menuList import MenuList
from config import LOW_W, LOW_H, BONE, OCHRE, CARMINE, GOLD, INK, IMG_DIR

ITEMS = [('continue', 'Continuar', False),
         ('start', 'Nueva historia', True),
         ('tutorial', 'Tutorial', True),
         ('multi', 'Multijugador', False),
         ('options', 'Opciones', True),
         ('credits', 'Créditos', True),
         ('quit', 'Salir', True)]


class ScreenTitle(ScreenBase):
    def __init__(self, window, state, sounds, music, settings=None):
        super().__init__(window, state, sounds)
        self.music = music
        self.settings = settings
        self.picking = False          # eligiendo dificultad para una historia nueva
        self.menu = MenuList(ITEMS, 52, 134, gap=17, size=16)
        self.t = 0.0
        self.toast = 0.0
        self.art = None
        path = os.path.join(IMG_DIR, 'cine', 'cine_08_titulo.png')
        if os.path.exists(path):
            self.art = pygame.image.load(path)
        self.bg = Background('camino', 1200)
        self.cam = Camera(1200)
        self.ash = [[random.uniform(0, LOW_W), random.uniform(0, LOW_H), random.uniform(5, 14)] for _ in range(50)]

    def enter(self):
        self.t = 0.0
        import savegame
        data = savegame.load()
        items = list(ITEMS)
        items[0] = ('continue', 'Continuar', bool(data))
        self.menu.items = items
        self.menu.index = 0 if data else 1
        self.continue_label = 'Continuar'
        if data:
            zones = ['Qhapaq Ñan', 'Templo del Sol', 'Cajamarca', 'Ukhu Pacha']
            z = data.get('zone', 0)
            self.continue_label = f"Continuar ({zones[z] if z < len(zones) else 'zona ' + str(z + 1)})"
        self.sounds.play_music(self.music.get('menu', 'ambient'))

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if self.picking:
            self._pick_key(event.key)
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
            self.sounds.play('text')
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
            self.sounds.play('text')
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j, pygame.K_z):
            key, _, enabled = self.menu.current()
            if not enabled:
                self.toast_msg = ('Aún no hay una partida guardada.' if key == 'continue'
                                  else 'El multijugador llegará en una próxima versión.')
                self.toast = 2.2
                self.sounds.play('parry')
                return
            if key == 'start':
                self._open_picker()
                return
            self.sounds.play('pututu' if key == 'continue' else 'tinya')
            self.go(None if key == 'quit' else key)
        elif event.key == pygame.K_ESCAPE:
            self.go(None)
        elif pygame.K_1 <= event.key <= pygame.K_9:     # atajo de pruebas: [1]…[5] van directo a un nivel
            self.sounds.play('pututu')
            self.go(f'jump_{event.key - pygame.K_1}')

    def _open_picker(self):
        import difficulty
        self.picking = True
        self.diff = MenuList([(lv['id'], lv['name'], True) for lv in difficulty.LEVELS], 62, 150, gap=19, size=15)
        current = self.settings['difficulty'] if self.settings is not None else difficulty.DEFAULT
        ids = [lv['id'] for lv in difficulty.LEVELS]
        self.diff.index = ids.index(current) if current in ids else 1
        self.sounds.play('tinya')

    def _pick_key(self, key):
        if key in (pygame.K_UP, pygame.K_w):
            self.diff.move(-1)
            self.sounds.play('text')
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.diff.move(1)
            self.sounds.play('text')
        elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j, pygame.K_z):
            if self.settings is not None:
                self.settings['difficulty'] = self.diff.current()[0]
                self.settings.save()
            self.picking = False
            self.sounds.play('pututu')
            self.go('start')
        elif key == pygame.K_ESCAPE:
            self.picking = False

    def _draw_picker(self, surface):
        import difficulty
        veil = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
        veil.fill((6, 4, 6, 200))
        surface.blit(veil, (0, 0))
        fonts.text(surface, 'Elige tu camino', GOLD, 24, (LOW_W // 2, 112), 'center')
        pygame.draw.line(surface, OCHRE, (LOW_W // 2 - 90, 128), (LOW_W // 2 + 90, 128), 1)
        self.diff.x = LOW_W // 2 - 80
        self.diff.draw(surface, self.t)
        lv = difficulty.BY_ID[self.diff.current()[0]]
        for i, line in enumerate(fonts.wrap(lv['desc'], fonts.gothic(11), 300)[:3]):
            fonts.text(surface, line, BONE, 11, (LOW_W // 2, 232 + i * 13), 'midtop')
        fonts.text(surface, '[W] [S] elegir   [ENTER] empezar   [ESC] volver', (150, 132, 116), 10, (10, LOW_H - 4), 'bottomleft')

    def update(self, dt):
        self.t += dt
        self.toast = max(0.0, self.toast - dt)
        self.cam.x = (self.t * 6) % 600
        for a in self.ash:
            a[1] += a[2] * dt
            a[0] += math.sin(self.t + a[2]) * 3 * dt
            if a[1] > LOW_H:
                a[0], a[1] = random.uniform(0, LOW_W), -2

    def draw(self, surface):
        if self.art:
            drift = int(math.sin(self.t * 0.15) * 20) + 32       # el rostro respira despacio
            surface.blit(self.art, (-drift, -18))
        else:
            self.bg.draw(surface, self.cam, self.t)
        if self.picking:                    # solo el selector sobre el rostro
            self._draw_picker(surface)
            return
        shade = pygame.Surface((260, LOW_H), pygame.SRCALPHA)   # oscurece la izquierda para el menú
        for x in range(260):
            pygame.draw.line(shade, (6, 4, 6, int(200 * (1 - x / 260))), (x, 0), (x, LOW_H))
        surface.blit(shade, (0, 0))
        for x, y, s in self.ash:
            surface.set_at((int(x), int(y)), (150, 110, 60) if s > 10 else (80, 62, 48))
        a = min(1.0, self.t / 1.5)
        title = fonts.render(fonts.gothic(56), 'InCarry', GOLD)
        glow = fonts.render(fonts.gothic(56), 'InCarry', CARMINE)
        for img in (glow, title):
            img.set_alpha(int(255 * a))
        surface.blit(glow, (38, 32))
        surface.blit(title, (36, 30))
        fonts.text(surface, 'Tres voces hacen un tigre.', BONE, 15, (44, 94), alpha=255 * a)
        pygame.draw.line(surface, OCHRE, (44, 115), (170, 115), 1)
        for x in (90, 106, 122):
            pygame.draw.polygon(surface, OCHRE, [(x, 112), (x + 3, 115), (x, 118), (x - 3, 115)])
        self.menu.draw(surface, self.t, {'multi': 'Multijugador (pronto)', 'continue': getattr(self, 'continue_label', 'Continuar')})
        if self.toast > 0:
            msg = getattr(self, 'toast_msg', 'El multijugador llegará en una próxima versión.')
            w, h = fonts.measure(msg, 12)
            box = pygame.Rect(0, 0, w + 16, h + 6)
            box.midbottom = (LOW_W // 2, LOW_H - 18)
            pygame.draw.rect(surface, INK, box)
            pygame.draw.rect(surface, OCHRE, box, 1)
            fonts.text(surface, msg, BONE, 12, box.center, 'center', outline=False)
        fonts.text(surface, '[W] [S] elegir   [ENTER] aceptar', (150, 132, 116), 10, (10, LOW_H - 4), 'bottomleft')
        fonts.text(surface, 'pruebas: [1] Qhapaq Ñan  [2] Templo  [3] Cajamarca  [4] Atardecer  [5] Fraile',
                   (110, 96, 86), 8, (LOW_W - 6, LOW_H - 4), 'bottomright')
