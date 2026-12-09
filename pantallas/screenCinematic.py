"""Cinemáticas al estilo de los juegos góticos:
- 'epigraph': una cita en letra gótica sobre negro.
- 'scene': lámina a pantalla completa con paneo lento, o un video convertido en cuadros,
  con el texto escribiéndose abajo letra por letra. Puede llevar el título del juego.
- 'panel': lámina enmarcada (estilo crónica), la usan las cinemáticas de zona.
- 'dialog': encuentro en el camino: dos personajes frente a frente sobre el fondo del nivel,
  con el texto de quien habla en un recuadro arriba.
ENTER / J avanza · ESC salta toda la escena."""
import glob
import math
import os
import random
import pygame
import fonts
import cronica
from screenBase import ScreenBase
from stillCamera import StillCamera
from config import LOW_W, LOW_H, BONE, OCHRE, CARMINE, CARMINE_LIGHT, GOLD, INK, NIGHT, IMG_DIR
from config import sprite_path

CINE_DIR = os.path.join(IMG_DIR, 'cine')
FRAME = pygame.Rect(40, 14, 400, 180)
PANEL_TIME = 9.0
EPIGRAPH_TIME = 7.5
FADE = 1.1
CPS = 22          # letras por segundo (pausado, para leer con calma)
READ_TIME = 4.5   # segundos que el texto completo queda en pantalla
VIDEO_FPS = 12


def _load_alpha(path):
    try:
        return pygame.image.load(path).convert_alpha()
    except (pygame.error, FileNotFoundError):
        return None


def _load(path):
    try:
        return pygame.image.load(path).convert()
    except (pygame.error, FileNotFoundError):
        return None


class ScreenCinematic(ScreenBase):
    def __init__(self, window, state, sounds, music):
        super().__init__(window, state, sounds)
        self.music = music
        self.items = []
        self.then = 'title'
        self.ash = [[random.uniform(0, LOW_W), random.uniform(0, LOW_H), random.uniform(4, 14), random.random()]
                    for _ in range(40)]

    def play(self, items, then, track='ambient'):
        self.items, self.then = items, then
        self.index = 0
        self.cont = self.cont_next = False
        if track:
            self.sounds.play_music(self.music.get(track, 'ambient'))
        self._start_item()

    def _start_item(self):
        item = self.items[self.index]
        self.cont = bool(item.get('cont'))      # sigue la misma lámina: sin fundido de entrada
        self.t = FADE if self.cont else 0.0
        self.typed = 0
        kind = item['type']
        base = {'panel': PANEL_TIME, 'epigraph': EPIGRAPH_TIME, 'scene': item.get('time', 7.5) + 2.0, 'dialog': 6.0}[kind]
        self.duration = max(base, len(item.get('text', '')) / CPS + FADE + READ_TIME + (1.2 if kind == 'scene' else 0))
        nxt = self.items[self.index + 1] if self.index + 1 < len(self.items) else None
        self.cont_next = bool(nxt and nxt.get('cont'))      # la siguiente continúa: sin fundido de salida
        self.image, self.frames = None, []
        if kind == 'dialog':
            self._prepare_dialog(item)
        if kind == 'panel':
            self.image = cronica.get(item['image'])
        elif kind == 'scene':
            if item.get('video'):
                files = sorted(glob.glob(os.path.join(CINE_DIR, item['video'], '*.png')))
                self.frames = [f for f in (_load(p) for p in files) if f]
            if not self.frames:
                self.image = _load(os.path.join(CINE_DIR, item['image'] + '.png'))
            if not self.frames and self.image is None and item.get('respaldo'):    # la escena nueva aún no llega
                self.image = _load(os.path.join(CINE_DIR, item['respaldo'] + '.png'))
        if kind == 'epigraph' or item.get('bell'):
            self.sounds.play('bell')
        if item.get('stinger'):
            self.sounds.stinger(item['stinger'])
        if item.get('track'):
            self.sounds.play_music(self.music.get(item['track'], 'ambient'))

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.go(self.then)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j, pygame.K_z):
            text = self.items[self.index].get('text', '')
            if self.typed < len(text):
                self.typed = len(text)
                self.t = max(self.t, len(text) / CPS + FADE)
            else:
                self.t = max(self.t, self.duration if self.cont_next else self.duration - FADE)

    def update(self, dt):
        self.t += dt
        item = self.items[self.index]
        text = item.get('text', '')
        delay = FADE + (1.2 if item['type'] == 'scene' and not self.cont else 0)
        new_typed = min(len(text), int(max(0.0, self.t - delay) * CPS))
        self.typed = max(self.typed, new_typed)
        for a in self.ash:
            a[1] += a[2] * dt
            a[0] += math.sin(self.t + a[3] * 6) * 4 * dt
            if a[1] > LOW_H:
                a[0], a[1] = random.uniform(0, LOW_W), -2
        if self.t >= self.duration:
            self.index += 1
            if self.index >= len(self.items):
                self.go(self.then)
            else:
                self._start_item()

    def _fade(self):
        if self.t < FADE:
            return self.t / FADE
        if self.t > self.duration - FADE and not self.cont_next:
            return max(0.0, (self.duration - self.t) / FADE)
        return 1.0

    def draw(self, surface):
        surface.fill(INK)
        item = self.items[min(self.index, len(self.items) - 1)]
        self.text_alpha = 255 * self._fade()       # el texto nítido se desvanece junto con la imagen
        getattr(self, '_draw_' + item['type'])(surface, item)
        a = self._fade()
        if a < 1:
            if item['type'] == 'scene':
                self._ash_wipe(surface, 1 - a)
            else:
                veil = pygame.Surface((LOW_W, LOW_H))
                veil.fill(INK)
                veil.set_alpha(int(255 * (1 - a)))
                surface.blit(veil, (0, 0))
        if item.get('flash') and 1.4 < self.t < 2.6:    # destello: carmín el pacto, dorado el Inca
            k = math.sin((self.t - 1.4) / 1.2 * math.pi)
            r, g, b = (200, 20, 40) if item['flash'] == 'crimson' else (230, 170, 60)
            glow = pygame.Surface((LOW_W, LOW_H))
            glow.fill((int(r * k * 0.35), int(g * k * 0.35), int(b * k * 0.35)))
            surface.blit(glow, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        fonts.text(surface, '[ENTER] continuar   [ESC] saltar', (110, 98, 90), 9, (LOW_W - 6, 4), 'topright', outline=False)

    def _ash_wipe(self, surface, k):
        """Transición: una cortina de ceniza negra y brasas que cruza la pantalla."""
        k = max(0.0, min(1.0, k))
        edge = int((LOW_W + 80) * k)
        entering = self.t < FADE
        rnd = random.Random(self.index * 7)
        for y in range(0, LOW_H, 3):
            wobble = int(math.sin(y * 0.11 + self.index) * 14 + rnd.uniform(-10, 10))
            if entering:          # al entrar, la ceniza se retira hacia la derecha
                x0 = LOW_W - edge + wobble
                pygame.draw.rect(surface, INK, (max(0, x0), y, LOW_W, 3))
                if 0 < x0 < LOW_W:
                    surface.set_at((x0, y), (190, 90, 40))
            else:                 # al salir, la ceniza cubre desde la izquierda
                x1 = edge - 80 + wobble
                pygame.draw.rect(surface, INK, (0, y, max(0, x1), 3))
                if 0 < x1 < LOW_W:
                    surface.set_at((x1, y), (220, 120, 50))
                    if rnd.random() < 0.3:
                        surface.set_at((min(LOW_W - 1, x1 + 3), y + 1), (150, 60, 30))

    # ---------------------------------------------------------------- escena a pantalla completa
    def _draw_scene(self, surface, item):
        k = min(1.0, self.t / self.duration)
        k = k * k * (3 - 2 * k)
        if self.frames:
            n = len(self.frames)
            i = int(self.t * VIDEO_FPS)
            if item.get('loop') == 'pingpong':
                i = i % (2 * n - 2)
                i = i if i < n else 2 * n - 2 - i
            else:
                i = min(i, n - 1)
            surface.blit(self.frames[i], (0, 0))
        elif self.image:
            img = self.image
            x0, y0, x1, y1 = item.get('pan', [0, 0.5, 1, 0.5])
            mx, my = img.get_width() - LOW_W, img.get_height() - LOW_H
            surface.blit(img, (-int((x0 + (x1 - x0) * k) * mx), -int((y0 + (y1 - y0) * k) * my)))
        else:
            surface.fill(NIGHT)
        for x, y, _, s in self.ash:       # ceniza que cae, como en las crónicas quemadas
            surface.set_at((int(x), int(y)), (120, 96, 70) if s > 0.5 else (70, 56, 46))
        # sombra abajo para que el texto se lea
        shade = pygame.Surface((LOW_W, 70), pygame.SRCALPHA)
        for yy in range(70):
            pygame.draw.line(shade, (8, 6, 8, int(230 * yy / 70)), (0, yy), (LOW_W, yy))
        surface.blit(shade, (0, LOW_H - 70))
        if item.get('title'):
            self._draw_title(surface)
        text = item.get('text', '')
        if text:
            font = fonts.gothic(16)
            lines = fonts.wrap(text, font, 430)
            shown = self.typed
            top = LOW_H - 18 - len(lines) * 18
            for j, line in enumerate(lines):
                visible = line[:max(0, shown)]
                shown -= len(line) + 1
                fonts.text(surface, visible, BONE, 16, (LOW_W // 2, top + j * 18), 'midtop',
                           alpha=self.text_alpha, measure_text=line)

    def _draw_title(self, surface):
        a = max(0.0, min(1.0, (self.t - 1.0) / 1.6))
        if a <= 0:
            return
        title = fonts.render(fonts.gothic(64), 'InCarry', GOLD)
        glow = fonts.render(fonts.gothic(64), 'InCarry', CARMINE)
        for img in (glow, title):
            img.set_alpha(int(255 * a))
        pos = (36, 70)
        surface.blit(glow, (pos[0] + 2, pos[1] + 2))
        surface.blit(title, pos)
        fonts.text(surface, 'Tres voces hacen un tigre.', BONE, 18, (44, 146),
                   alpha=min(self.text_alpha, 255 * max(0.0, min(1.0, (self.t - 2.4) / 1.2))))

    # ---------------------------------------------------------------- diálogo en el camino
    NAMES = {'inkarry': 'Inkarry', 'rumi': 'Rumiñahui', 'quisquis': 'Quisquis'}

    def _prepare_dialog(self, item):
        from background import Background
        from spriteSheet import SpriteSheet
        kind = item.get('bg', 'camino')
        if getattr(self, 'dialog_bg_kind', None) != kind:
            self.dialog_bg = Background(kind, 4000)
            self.dialog_bg_kind = kind
        if not hasattr(self, 'dialog_sheets'):
            self.dialog_sheets = {}
        if not hasattr(self, 'dialog_portraits'):
            self.dialog_portraits = {}
        for who in (item.get('left', 'inkarry'), item.get('right', 'rumi')):
            if who not in self.dialog_sheets:
                self.dialog_sheets[who] = SpriteSheet(who)
                path = sprite_path(who + '_dialogo.png')   # retrato nítido a tamaño real
                self.dialog_portraits[who] = _load_alpha(path)
        if not item.get('cont'):
            self.dialog_clock = 0.0

    def _dialog_portrait(self, who):
        """Retrato de busto del que habla (imagenes/ui/dialogo_<nombre>.png); None si no hay."""
        cache = self.__dict__.setdefault('_portraits', {})
        if who not in cache:
            cache[who] = _load(os.path.join(IMG_DIR, 'ui', f'dialogo_{who}.png'))
        return cache[who]

    def _stage_sprite(self, who):
        """Figura de cuerpo entero para el encuentro, con más detalle que en el juego: el dibujo grande
        (<nombre>_dialogo.png) si existe; si no, la pose quieta ampliada con Scale2x, que suaviza los
        bordes sin perder el pixel. Todos miran a la derecha."""
        cache = self.__dict__.setdefault('_stage', {})
        if who not in cache:
            img = _load_alpha(sprite_path(who + '_dialogo.png'))
            if img is None:
                base = _load_alpha(sprite_path(who + '_quieto.png'))
                img = pygame.transform.scale2x(base) if base is not None else None
            cache[who] = img
        return cache[who]

    def _draw_dialog(self, surface, item):
        """Encuentro en el camino: los dos frente a frente, nítidos (pixel x2), y un cuadro con el retrato
        del que habla. El que escucha queda en penumbra."""
        self.dialog_clock = getattr(self, 'dialog_clock', 0.0) + 1 / 60
        cam = StillCamera(600 + self.dialog_clock * 6)
        self.dialog_bg.draw(surface, cam, self.dialog_clock)
        veil = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
        veil.fill((8, 6, 10, 120))
        surface.blit(veil, (0, 0))
        for x, y, _, s in self.ash:
            surface.set_at((int(x), int(y)), (120, 96, 70) if s > 0.5 else (70, 56, 46))
        speaker = item.get('speaker')
        from config import GROUND
        left, right = item.get('left', 'inkarry'), item.get('right', 'rumi')
        for who, x, face in ((left, 178, 1), (right, 302, -1)):
            talking = who == speaker or not speaker
            layer = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
            img = self._stage_sprite(who)
            if img is None:
                continue
            if face < 0:
                img = pygame.transform.flip(img, True, False)
            layer.blit(img, (x - img.get_width() // 2, GROUND - img.get_height() + 1))
            if not talking:                      # en penumbra, no transparente
                layer.fill((105, 100, 110), special_flags=pygame.BLEND_RGB_MULT)
            surface.blit(layer, (0, 0))
        # cuadro de diálogo
        box = pygame.Rect(20, 24, LOW_W - 40, 72)       # debajo de la ayuda [ENTER]/[ESC]
        shade = pygame.Surface(box.size, pygame.SRCALPHA)
        shade.fill((10, 6, 8, 225))
        surface.blit(shade, box.topleft)
        pygame.draw.rect(surface, OCHRE, box, 1)
        pygame.draw.rect(surface, (70, 50, 30), box.inflate(-4, -4), 1)
        portrait = self._dialog_portrait(speaker) if speaker else None
        tx, tw = box.x + 10, box.w - 20
        if portrait:
            on_left = speaker == left
            px = box.x + 8 if on_left else box.right - 8 - portrait.get_width()
            py = box.y + (box.h - portrait.get_height()) // 2
            surface.blit(portrait, (px, py))
            pygame.draw.rect(surface, OCHRE, (px - 1, py - 1, portrait.get_width() + 2, portrait.get_height() + 2), 1)
            if on_left:
                tx = px + portrait.get_width() + 10
            tw = box.w - portrait.get_width() - 28
        y0 = box.y + 9
        if speaker:
            fonts.text(surface, self.NAMES.get(speaker, speaker), GOLD, 14, (tx, box.y + 5), alpha=self.text_alpha)
            y0 = box.y + 23
        text = item.get('text', '')
        lines = fonts.wrap(text, fonts.gothic(13), tw)
        shown = self.typed
        for j, line in enumerate(lines[:3]):
            visible = line[:max(0, shown)]
            shown -= len(line) + 1
            fonts.text(surface, visible, BONE if speaker else (200, 180, 150), 13, (tx, y0 + j * 15),
                       alpha=self.text_alpha, measure_text=line)

    # ---------------------------------------------------------------- lámina enmarcada
    def _draw_panel(self, surface, item):
        img = self.image
        x0, y0, x1, y1 = item.get('pan', [0, 0, 1, 1])
        k = min(1.0, self.t / self.duration)
        k = k * k * (3 - 2 * k)
        max_x, max_y = img.get_width() - FRAME.w, img.get_height() - FRAME.h
        ox = int((x0 + (x1 - x0) * k) * max_x)
        oy = int((y0 + (y1 - y0) * k) * max_y)
        surface.blit(img, FRAME.topleft, pygame.Rect(ox, oy, FRAME.w, FRAME.h))
        pygame.draw.rect(surface, OCHRE, FRAME.inflate(6, 6), 1)
        pygame.draw.rect(surface, INK, FRAME.inflate(2, 2), 2)
        for cx, cy in (FRAME.topleft, FRAME.topright, FRAME.bottomleft, FRAME.bottomright):
            pygame.draw.polygon(surface, OCHRE, [(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)])
        font = fonts.gothic(14)
        lines = fonts.wrap(item['text'][:self.typed], font, 400)
        for i, line in enumerate(lines[:3]):
            fonts.text(surface, line, BONE, 14, (40, 204 + i * 17), alpha=self.text_alpha)
        if cronica.is_real(item['image']) and self.t > 1.0:
            fonts.text(surface, 'Guamán Poma de Ayala, 1615', (150, 126, 100), 9, (FRAME.right - 2, FRAME.bottom - 2),
                       'bottomright', alpha=self.text_alpha)

    # ---------------------------------------------------------------- epígrafe
    def _draw_epigraph(self, surface, item):
        surface.fill(NIGHT)
        font = fonts.gothic(20)
        lines = fonts.wrap(item['text'], font, 380)
        top = LOW_H // 2 - len(lines) * 13 - 10
        shown = self.typed
        for i, line in enumerate(lines):
            visible = line[:max(0, shown)]
            shown -= len(line) + 1
            fonts.text(surface, visible, BONE, 20, (LOW_W // 2, top + i * 26), 'midtop',
                       alpha=self.text_alpha, measure_text=line)
        if self.typed >= len(item['text']):
            a = min(1.0, (self.t - len(item['text']) / CPS - FADE) / 1.0)
            if a > 0:
                fonts.text(surface, '— ' + item.get('author', ''), CARMINE_LIGHT, 14,
                           (LOW_W // 2, top + len(lines) * 26 + 12), 'midtop', alpha=min(self.text_alpha, 255 * a))
