"""Ranking: los tiempos más rápidos en terminar la historia, una tabla por dificultad.

Dos modos:
- 'entry': al ganar, escribes tu nombre; tu tiempo se guarda y se muestra tu tabla con tu fila marcada.
- 'view': desde el menú, para mirar las tablas ([A] [D] cambian de dificultad)."""
import pygame
import fonts
import ranking
import difficulty
from screenBase import ScreenBase
from config import LOW_W, LOW_H, BONE, OCHRE, GOLD, CARMINE_LIGHT, NIGHT

DIM = (150, 132, 112)


class ScreenRanking(ScreenBase):
    def __init__(self, window, state, sounds, music):
        super().__init__(window, state, sounds)
        self.music = music
        self.mode = 'view'
        self.t = 0.0
        self.name = ''
        self.req = None
        self.tab = 1
        self.mine = None

    # ------------------------------------------------------------------ entrar
    def enter_view(self):
        self.mode, self.t, self.mine = 'view', 0.0, None
        self.tab = next((i for i, lv in enumerate(difficulty.LEVELS) if lv['id'] == self.state.difficulty), 1)
        self._load()

    def enter_entry(self):
        self.mode, self.t, self.mine, self.name = 'entry', 0.0, None, ''
        self.tab = next((i for i, lv in enumerate(difficulty.LEVELS) if lv['id'] == self.state.difficulty), 1)
        self.req = None
        if hasattr(pygame.key, 'start_text_input'):
            pygame.key.start_text_input()

    def _dif(self):
        return difficulty.LEVELS[self.tab]['id']

    def _load(self):
        self.req = ranking.fetch(self._dif())

    # ------------------------------------------------------------------ teclas
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN or self.t < 0.4:
            return
        if self.mode == 'entry':
            self._type(event)
            return
        if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d) and self.mode == 'view':
            step = 1 if event.key in (pygame.K_RIGHT, pygame.K_d) else -1
            self.tab = (self.tab + step) % len(difficulty.LEVELS)
            self.mine = None
            self.sounds.play('text')
            self._load()
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE, pygame.K_j):
            self.go('credits' if self.mode == 'after' else 'title')

    def _type(self, event):
        if event.key == pygame.K_RETURN:
            self._send()
        elif event.key == pygame.K_ESCAPE:              # no quiere aparecer: sigue a los créditos
            self.go('credits')
        elif event.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]
        elif event.unicode and event.unicode.isprintable() and len(self.name) < ranking.NAME_MAX:
            self.name += event.unicode
            self.sounds.play('text')

    def _send(self):
        name = ranking.clean_name(self.name)
        self.mine = (name, round(self.state.time, 1))
        self.req = ranking.submit(name, self._dif(), self.state.time)
        self.mode = 'after'
        self.t = 0.0
        self.sounds.play('quipu')
        if hasattr(pygame.key, 'stop_text_input'):
            pygame.key.stop_text_input()

    def update(self, dt):
        self.t += dt
        if self.req is not None:
            self.req.poll()

    # ------------------------------------------------------------------ dibujo
    def draw(self, surface):
        surface.fill(NIGHT)
        fonts.text(surface, 'Ranking', BONE, 28, (LOW_W // 2, 24), 'center')
        if self.mode == 'entry':
            self._draw_entry(surface)
            return
        lv = difficulty.LEVELS[self.tab]
        arrows = '<  ' + lv['name'] + '  >' if self.mode == 'view' else lv['name']
        fonts.text(surface, arrows, GOLD, 14, (LOW_W // 2, 48), 'center')
        pygame.draw.line(surface, OCHRE, (LOW_W // 2 - 110, 60), (LOW_W // 2 + 110, 60), 1)
        if self.req is not None and not self.req.done:
            dots = '.' * (1 + int(self.t * 3) % 3)
            fonts.text(surface, 'consultando el quipu' + dots, DIM, 13, (LOW_W // 2, 120), 'center')
        else:
            rows, online = ranking.rows_from(self.req, self._dif())
            if not rows:
                fonts.text(surface, 'Nadie terminó todavía la historia en esta dificultad.', DIM, 12, (LOW_W // 2, 120), 'center')
            marked = False
            for i, r in enumerate(rows):
                y = 72 + i * 15
                me = (not marked and self.mine is not None and r.get('name') == self.mine[0]
                      and abs(float(r.get('time', 0)) - self.mine[1]) < 0.2)
                marked = marked or me
                c = GOLD if me else (BONE if i < 3 else DIM)
                fonts.text(surface, f'{i + 1}.', c, 12, (150, y), 'midright')
                fonts.text(surface, str(r.get('name', '?'))[:ranking.NAME_MAX], c, 12, (160, y), 'midleft')
                fonts.text(surface, ranking.fmt_time(float(r.get('time', 0))), c, 12, (330, y), 'midright')
            if self.mode == 'after' and self.mine and not marked:
                fonts.text(surface, f'Tu tiempo: {ranking.fmt_time(self.mine[1])} (fuera del top {ranking.TOP})',
                           GOLD, 11, (LOW_W // 2, 228), 'center')
            if not online:
                note = 'sin conexión: ranking de este equipo' if ranking.server_url() else 'ranking de este equipo'
                fonts.text(surface, note, (110, 96, 86), 9, (LOW_W // 2, 240), 'center')
        hint = '[A] [D] dificultad   [ENTER] volver' if self.mode == 'view' else '[ENTER] continuar'
        fonts.text(surface, hint, (150, 132, 116), 10, (LOW_W // 2, LOW_H - 6), 'midbottom')

    def _draw_entry(self, surface):
        lv = difficulty.LEVELS[self.tab]
        fonts.text(surface, f'Terminaste la historia en {ranking.fmt_time(self.state.time)}', GOLD, 15, (LOW_W // 2, 70), 'center')
        fonts.text(surface, f'dificultad: {lv["name"]}', DIM, 12, (LOW_W // 2, 90), 'center')
        fonts.text(surface, 'Escribe tu nombre para el ranking', BONE, 13, (LOW_W // 2, 128), 'center')
        box = pygame.Rect(0, 0, 200, 24)
        box.center = (LOW_W // 2, 156)
        pygame.draw.rect(surface, (20, 14, 16), box)
        pygame.draw.rect(surface, OCHRE, box, 1)
        cursor = '_' if int(self.t * 2) % 2 else ' '
        fonts.text(surface, self.name + cursor, BONE, 14, box.center, 'center', measure_text=self.name + '_')
        fonts.text(surface, '[ENTER] guardar   [ESC] no aparecer', (150, 132, 116), 10, (LOW_W // 2, LOW_H - 6), 'midbottom')
