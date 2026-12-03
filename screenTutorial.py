"""Tutorial interactivo: aprende las reglas tocando casillas marcadas.
El paso del tiempo se ve: nubes que aceleran, un reloj de sol por generación y un cartel 'Generación N'."""
import math
import pygame
import fonts
from background import Background
from button import Button
from clouds import CloudLayer
from config import (BOARD_X, BOARD_Y, BOARD_W, BOARD_H, CELL, COLS, ROWS, STORY_COLORS, PANEL_X, PANEL_W,
                    INK, PAPER, RED, GOLD)
from overlay import Overlay
from screenBase import ScreenBase
from status import Status
from timeDial import TimeDial
from truthStone import TruthStone
from tutorial import Tutorial
from whispers import WhisperManager
from villager import VillagerRenderer
from zone import Zone

FOCUS = Zone(4, 12, 11, 16)
START_PAUSE = 1.2     # "El tiempo empieza a pasar…"
OBSERVE = 2.4         # tiempo para mirar el resultado antes del cartel


class ScreenTutorial(ScreenBase):
    def __init__(self, screen, state, sounds):
        super().__init__(screen, state, sounds)
        self.background = Background()
        self.renderer = VillagerRenderer(STORY_COLORS, COLS, ROWS)
        self.overlay = Overlay()
        self.status = Status()
        self.clouds = CloudLayer((BOARD_X, BOARD_Y, BOARD_W, BOARD_H), count=2, seed=4)
        self.dial = TimeDial()
        self.whispers = WhisperManager(BOARD_X, BOARD_Y, (BOARD_X, BOARD_Y, BOARD_W, BOARD_H))
        self.run_button = Button((PANEL_X, BOARD_Y + 330, PANEL_W, 50), 'Soltar el rumor', 'run', 'Espacio', True)
        self.skip_button = Button((PANEL_X, BOARD_Y + 390, PANEL_W, 42), 'Saltar tutorial', 'skip', 'Esc')
        self.now = 0.0

    def enter(self):
        self.sounds.theme('tutorial')
        self.tut = Tutorial()
        self.start_step()

    def start_step(self):
        self.phase = 'place'        # place -> starting -> running -> observe -> (cartel)
        self.timer = 0.0
        self.acc = 0.0
        self.result = None
        self.renderer.reset()
        self.dial = TimeDial()
        self.whispers.clear()
        self.overlay.hide()

    # ---------- entrada ----------
    def handle_event(self, event):
        if self.overlay.active:
            action = self.overlay.handle_event(event)
            if action == 'next':
                self.tut.next()
                self.start_step()
            elif action == 'retry':
                self.tut.reset_step()
                self.start_step()
            elif action in ('story', 'main'):
                if action == 'story':
                    self.state.reset()
                self.go('load>intro' if action == 'story' else 'main')
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.go('main')
            elif event.key == pygame.K_SPACE:
                self.try_run()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.run_button.hit(event.pos):
                self.try_run()
            elif self.skip_button.hit(event.pos):
                self.go('main')
            elif self.phase == 'place':
                c = (event.pos[0] - BOARD_X) // CELL
                r = (event.pos[1] - BOARD_Y) // CELL
                if 0 <= r < ROWS and 0 <= c < COLS:
                    if self.tut.toggle(r, c):
                        self.renderer.born[r, c] = self.now
                        self.sounds.play('truth' if (r, c) in self.tut.truth_cells() else 'place')
                    else:
                        self.sounds.play('error')

    def try_run(self):
        if self.phase == 'place' and self.tut.ready():
            self.tut.start()
            self.phase = 'starting'
            self.timer = 0.0
            self.acc = 0.0

    # ---------- lógica ----------
    def update(self, dt):
        self.now += dt
        speed = self.tut.step['speed']
        self.timer += dt
        if self.phase == 'starting' and self.timer >= START_PAUSE:
            self.phase = 'running'
            self.timer = 0.0
            self.acc = 0.0
        elif self.phase == 'running':
            self.acc += dt * speed
            while self.acc >= 1 and self.phase == 'running':
                self.acc -= 1
                result = self.tut.advance()
                self.dial.set_generation(self.tut.board.generation)
                self.renderer.mark_births(self.tut.last_births, self.now)
                self.whispers.cooldown = 0
                self.whispers.on_generation(self.tut.last_births, self.tut.last_deaths, self.tut.board.grid,
                                            {1: 'rumor', 2: 'gossip'}, {1: RED, 2: (42, 38, 34)})
                self.sounds.play('blips' if self.tut.last_births.any() else 'click')
                if result is not None:
                    self.result = result
                    self.phase = 'observe'
                    self.timer = 0.0
                    self.sounds.play('chime' if result else 'thud')
        elif self.phase == 'observe' and self.timer >= OBSERVE and not self.overlay.active:
            self.finish(self.result)
        self.clouds.update(dt, self.phase in ('starting', 'running'), speed)
        self.dial.update(dt, self.phase == 'running', speed)
        self.renderer.update(self.tut.board.grid, dt)
        self.whispers.update(dt)
        self.sounds.mood(0.7 if self.phase in ('starting', 'running') else 0.2, 0.0)

    def finish(self, ok):
        st = self.tut.step
        bottom = BOARD_Y + BOARD_H - 12
        if not ok:
            self.overlay.show(title='Casi', big='再', lines=['Algo no salió como se esperaba. Inténtalo otra vez.'],
                              buttons=[('Reintentar', 'retry')], dim=False, bottom=bottom)
        elif self.tut.is_last():
            self.overlay.show(title='¡Ya conoces las reglas del pueblo!', big='三人成虎',
                              lines=[st['ok'], 'Ahora ayuda a Pang Cong en el Modo Historia.'],
                              buttons=[('Jugar Modo Historia', 'story'), ('Menú', 'main')])
        else:
            self.overlay.show(title='¡Bien!', big='好', lines=[st['ok']], buttons=[('Siguiente paso', 'next')],
                              dim=False, bottom=bottom)

    # ---------- dibujo ----------
    def caption_point(self):
        st, g = self.tut.step, self.tut.board.grid
        if st.get('target'):
            r, c = st['target']
        elif g.any():
            rs, cs = g.nonzero()
            r, c = rs.mean(), cs.mean()
        else:
            r, c = FOCUS.r + FOCUS.h / 2, FOCUS.c + FOCUS.w / 2
        return int(BOARD_X + c * CELL + CELL / 2), int(BOARD_Y + r * CELL + CELL / 2)

    def draw_banner(self, s):
        """Cartel arriba del tablero que muestra el tiempo pasando."""
        st = self.tut.step
        if self.phase == 'starting':
            text = 'El tiempo empieza a pasar…'
            progress = self.timer / START_PAUSE
        elif self.phase == 'running':
            text = f'Generación {self.tut.board.generation + 1} de {st["gens"]}  ·  pasa el tiempo…'
            progress = self.acc
        else:
            return
        box = pygame.Rect(0, 0, 440, 58)
        box.midtop = (BOARD_X + BOARD_W // 2, BOARD_Y + 14)
        pygame.draw.rect(s, INK, box, border_radius=10)
        label = fonts.ui(20, True).render(text, True, PAPER)
        s.blit(label, label.get_rect(midtop=(box.centerx, box.top + 8)))
        bar = pygame.Rect(box.left + 20, box.bottom - 14, box.width - 40, 6)
        pygame.draw.rect(s, (80, 72, 62), bar, border_radius=3)
        pygame.draw.rect(s, GOLD, (bar.x, bar.y, int(bar.w * min(1, progress)), bar.h), border_radius=3)

    def draw_caption(self, s):
        if self.phase != 'observe':
            return
        x, y = self.caption_point()
        text = self.tut.step.get('caption', '') if self.result else 'Mmm… no pasó lo esperado'
        label = fonts.ui(19, True).render(text, True, (255, 255, 255))
        box = label.get_rect(midbottom=(x, y - 34)).inflate(22, 12)
        box.clamp_ip(pygame.Rect(BOARD_X + 6, BOARD_Y + 6, BOARD_W - 12, BOARD_H - 12))
        bob = int(3 * math.sin(self.now * 6))
        box.y += bob
        pygame.draw.rect(s, RED if self.result else INK, box, border_radius=8)
        s.blit(label, label.get_rect(center=box.center))
        pygame.draw.polygon(s, RED if self.result else INK, [(x - 8, box.bottom), (x + 8, box.bottom), (x, y - 18 + bob)])

    def draw(self):
        s, t = self.screen, self.tut
        st = t.step
        ox, oy = BOARD_X, BOARD_Y
        self.background.draw(s)
        FOCUS.draw(s, ox, oy, CELL, RED, 22)
        pulse = 0.5 + 0.5 * math.sin(self.now * 5)
        if self.phase == 'place':
            for r, c in t.ghost_cells() | t.truth_cells():
                if (r, c) in t.placed:
                    continue
                cx, cy = ox + c * CELL + CELL // 2, oy + r * CELL + CELL // 2
                k = CELL // 2 - 2
                col = (int(RED[0]), int(RED[1] + 70 * pulse), int(RED[2] + 50 * pulse))
                pygame.draw.polygon(s, col, [(cx, cy - k), (cx + k, cy), (cx, cy + k), (cx - k, cy)], 3)
        for r, c in zip(*t.board.fixed.nonzero()):
            TruthStone(r, c).draw(s, ox, oy, CELL)
        self.renderer.draw(s, t.board.grid, t.board.fixed, ox, oy, self.now)
        if st.get('target'):
            r, c = st['target']
            pygame.draw.circle(s, GOLD, (ox + c * CELL + CELL // 2, oy + r * CELL + CELL // 2),
                               CELL // 2 + 5 + int(3 * pulse * (self.phase == 'observe')), 3)
        self.clouds.draw(s)
        self.whispers.draw(s)
        self.draw_banner(s)
        self.draw_caption(s)
        self.status.draw(s, 'Tutorial · Las reglas del pueblo', None, '',
                         f'Paso {t.index + 1} de {len(t.steps)} · Toca solo las casillas marcadas')
        # panel derecho
        x, y, w = PANEL_X, BOARD_Y - 6, PANEL_W
        s.blit(fonts.ui(14, True).render(f'PASO {t.index + 1} DE {len(t.steps)}', True, (190, 180, 160)), (x, y))
        y += 24
        for line in fonts.wrap(st['title'], fonts.ui(20, True), w):
            s.blit(fonts.ui(20, True).render(line, True, PAPER), (x, y))
            y += 26
        y += 6
        for line in fonts.wrap(st['text'], fonts.ui(16), w):
            s.blit(fonts.ui(16).render(line, True, PAPER), (x, y))
            y += 21
        y += 10
        do_lines = fonts.wrap(st['do'], fonts.ui(15, True), w - 14)
        pygame.draw.rect(s, (45, 40, 35), (x, y, w, 8 + 20 * len(do_lines)), border_radius=4)
        pygame.draw.rect(s, RED, (x, y, 4, 8 + 20 * len(do_lines)))
        for line in do_lines:
            s.blit(fonts.ui(15, True).render(line, True, (255, 200, 190)), (x + 10, y + 4))
            y += 20
        y += 18
        self.dial.draw(s, x, y, w, 'generaciones = días')
        self.run_button.rect.top = y + 76
        self.skip_button.rect.top = self.run_button.rect.bottom + 10
        self.run_button.enabled = t.ready() and self.phase == 'place'
        self.run_button.text = {'place': 'Soltar el rumor', 'starting': 'Empezando…', 'running': 'Pasa el tiempo…',
                                'observe': 'Mira el resultado'}[self.phase]
        self.run_button.draw(s)
        self.skip_button.draw(s)
        for i in range(len(t.steps)):
            col = RED if i < t.index else (PAPER if i == t.index else (80, 74, 66))
            pygame.draw.circle(s, col, (x + 10 + i * 26, self.skip_button.rect.bottom + 26), 7)
        self.overlay.draw(s)
