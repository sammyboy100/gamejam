"""Modo Historia: los 5 actos de Pang Cong."""
import math
import pygame
import fonts
from act import Act, MINE, GOSSIP
from background import Background
from board import EMPTY_HOUSE, TRUTH
from chismosa import Chismosa
from clouds import CloudLayer
from tigerShadow import TigerShadow
from whispers import WhisperManager
from timeDial import TimeDial
from config import (WIDTH, HEIGHT, BOARD_X, BOARD_Y, BOARD_W, BOARD_H, CELL, COLS, ROWS,
                    STORY_COLORS, INK, PAPER, RED, RED_DARK, GREY)
from emptyHouse import EmptyHouse
from gameState import GameState
from hintManager import HintManager
from home import Home
from levelManager import LevelManager
from overlay import Overlay
from palace import Palace
from panel import Panel
from screenBase import ScreenBase
from status import Status
from tiger import Tiger
from truthStone import TruthStone
from villager import VillagerRenderer
from zone import Zone

NUMBERS = ['一', '二', '三', '四', '五']


class ScreenGame(ScreenBase):
    def __init__(self, screen, state, sounds):
        super().__init__(screen, state, sounds)
        self.levels = LevelManager()
        self.background = Background()
        self.renderer = VillagerRenderer(STORY_COLORS, COLS, ROWS)
        self.hints = HintManager()
        self.overlay = Overlay()
        self.panel = Panel()
        self.status = Status()
        self.act = None
        self.now = 0.0
        self.clouds = CloudLayer((BOARD_X, BOARD_Y, BOARD_W, BOARD_H), count=2, seed=9)
        self.dial = TimeDial()
        self.whispers = WhisperManager(BOARD_X, BOARD_Y, (BOARD_X, BOARD_Y, BOARD_W, BOARD_H))
        self.shadow = TigerShadow((BOARD_X + BOARD_W // 2, BOARD_Y + BOARD_H // 2))

    # ---------- flujo de actos ----------
    def enter(self):
        self.levels.reset()
        self.load_level(0)

    def load_level(self, index):
        self.levels.index = index
        lv = self.levels.current()
        diff = self.state.difficulty
        self.act = Act(lv, diff)
        self.hints.load(lv.hints)
        self.hints.penalty = diff.hint_penalty
        self.hints.allowed = diff.hints
        self.renderer.reset()
        self.dial = TimeDial()
        self.whispers.clear()
        self.shadow.set_color(INK if lv.type == 'defend' else RED_DARK)
        self.shadow.strength = 0.0
        self.sounds.theme(f'act{index + 1}')
        self.palace = Palace(lv.goal_zone, lv.need) if lv.goal_zone else None
        self.home = Home(lv.home_zone) if lv.home_zone else None
        if lv.spawner:
            o = lv.spawner['origin']
            self.chismosa = Chismosa(o[0] + 1, o[1] - 1)
        elif lv.gun:
            self.chismosa = Chismosa(2, 18)
        else:
            self.chismosa = None
        self.phase = 'intro'
        self.running = False
        self.fast = False
        self.acc = 0.0
        self.fails = 0
        self.tiger = None
        self.toast, self.toast_t = '', 0.0
        self.danger = False
        self.drum_t = 0.0
        self.hover = None
        self.calm = 0.0
        self.start_clock = self.state.clock
        self.state.reached_act = index
        how = ('Haz clic en el pueblo para poner un desmentido (真). Se gasta: vuelve a ponerlo a tiempo.'
               if lv.type == 'defend' else
               'Elige una carta (teclas 1-4) y haz clic en la zona roja. Clic derecho quita una figura.')
        if self.act.live and lv.type != 'defend':
            how += ' Con la simulación corriendo puedes lanzar más figuras usando energía.'
        self.overlay.show(title=lv.name, big=NUMBERS[index], say=[lv.story], lines=[self.act.goal_text(), how],
                          buttons=[('Entendido', 'go')])
        self.refresh_buttons()

    def start_run(self):
        if self.phase != 'plan' or not self.act.ready():
            return
        self.act.start()
        self.renderer.born[:] = -9
        self.phase = 'run'
        self.running = True
        self.acc = 0.0
        self.calm = 0.0

    def edit(self):
        self.running = False
        self.phase = 'plan'
        self.tiger = None
        self.danger = False
        self.whispers.clear()
        self.act.load_start()
        self.overlay.hide()

    def give_hint(self):
        penalty = self.hints.reveal()
        if penalty:
            self.state.clock = max(1, self.state.clock - penalty)
            self.sounds.play('click')

    def win(self, msg):
        self.running = False
        self.phase = 'finale'
        idx = self.levels.index
        stars = GameState.stars_for(self.hints.shown, self.fails)
        self.state.stats[idx] = {'time': max(0, self.start_clock - self.state.clock), 'tries': self.fails + 1,
                                 'hints': self.hints.shown, 'stars': stars}
        self.sounds.play('gong')
        self.tiger = Tiger((BOARD_X + BOARD_W // 2, BOARD_Y + BOARD_H // 2 - 20))
        self.pending = (msg, stars)

    def show_win(self):
        msg, stars = self.pending
        if self.levels.is_last():
            self.overlay.show(title='¡Cambiaste la historia!', big='王', lines=[msg], stars=stars,
                              buttons=[('Ver el final', 'epilogue')])
        else:
            extra = 'Resuélvelo sin pistas y al primer intento para ganar 3 estrellas.' if stars < 3 else '¡Perfecto!'
            self.overlay.show(title='¡Acto superado!', big='虎', lines=[msg, extra], stars=stars,
                              buttons=[('Siguiente acto', 'next')])
        self.phase = 'result'

    def fail(self, msg):
        self.running = False
        self.phase = 'result'
        self.fails += 1
        self.danger = False
        self.sounds.play('thud')
        buttons = [('Volver a intentar', 'retry')]
        if self.hints.can_reveal():
            buttons.append((f'Con una pista (−{self.hints.penalty} s)' if self.hints.penalty else 'Con una pista', 'hint'))
        buttons.append(('◀ Retroceder 20 gen.', 'rewind'))
        point = self.act.fail_point
        lines = [msg] + ([f'Mira la marca en el pueblo: {self.act.fail_hint.lower()}.'] if point else [])
        if point and point[0] >= ROWS // 2:
            self.overlay.show(title='Inténtalo otra vez', big='败', lines=lines, buttons=buttons, dim=False,
                              top=BOARD_Y + 10)
        else:
            self.overlay.show(title='Inténtalo otra vez', big='败', lines=lines, buttons=buttons, dim=False,
                              bottom=BOARD_Y + BOARD_H - 10)

    def time_up(self):
        self.running = False
        self.phase = 'result'
        self.state.timed_out = True
        self.sounds.play('thud')
        self.overlay.show(title='Se acabó el tiempo', big='败',
                          lines=[f'El rumor no alcanzó a llegar al rey. Te quedaste en el acto {self.levels.index + 1}.'],
                          buttons=[('Ver resultados', 'result'), ('Menú', 'menu')])

    # ---------- entrada ----------
    def do(self, action):
        if action == 'go':
            self.overlay.hide()
            self.phase = 'plan'
        elif action == 'next':
            self.load_level(self.levels.index + 1)
        elif action == 'retry':
            self.edit()
        elif action == 'hint':
            self.edit()
            self.give_hint()
        elif action == 'rewind':
            self.overlay.hide()
            for _ in range(20):
                self.act.board.back()
            self.act.fail_point = None
            self.phase = 'run'
            self.running = False
            self.toast, self.toast_t = 'En pausa 20 generaciones antes. Espacio para seguir mirando.', 3.0
        elif action in ('epilogue', 'result', 'main'):
            self.go(action)
        elif action == 'menu':
            self.go('main')
        elif self.overlay.active or self.phase == 'finale':
            return
        elif action == 'run':
            if self.phase == 'plan':
                self.start_run()
            elif self.phase == 'run':
                self.running = not self.running
        elif action == 'back' and self.phase == 'run' and not self.running:
            self.act.board.back()
        elif action == 'back' and self.phase == 'plan':
            self.act.undo()
        elif action.startswith('card'):
            if self.act.select_card(int(action[4:])):
                self.sounds.play('click')
        elif action == 'edit' and self.phase == 'run':
            self.edit()
        elif action == 'clear' and self.phase == 'plan':
            self.act.clear_all()
        elif action == 'fast':
            self.fast = not self.fast
        elif action == 'hint':
            self.give_hint()
        elif action == 'sound':
            self.sounds.toggle()
        self.refresh_buttons()

    KEYS = {pygame.K_SPACE: 'run', pygame.K_b: 'back', pygame.K_z: 'back', pygame.K_e: 'edit', pygame.K_c: 'clear',
            pygame.K_f: 'fast', pygame.K_h: 'hint', pygame.K_m: 'sound', pygame.K_ESCAPE: 'menu',
            pygame.K_1: 'card0', pygame.K_2: 'card1', pygame.K_3: 'card2', pygame.K_4: 'card3'}

    def handle_event(self, event):
        if self.overlay.active:
            action = self.overlay.handle_event(event)
            if action:
                self.sounds.play('click')
                self.do(action)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.go('main')
            return
        if event.type == pygame.KEYDOWN and event.key in self.KEYS:
            self.do(self.KEYS[event.key])
            return
        action = self.panel.handle_event(event)
        if action:
            self.do(action)
            return
        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            c = (event.pos[0] - BOARD_X) // CELL
            r = (event.pos[1] - BOARD_Y) // CELL
            inside = 0 <= r < ROWS and 0 <= c < COLS
            self.hover = (r, c) if inside else None
            if event.type == pygame.MOUSEBUTTONDOWN and inside:
                if event.button == 1:
                    self.click_cell(r, c)
                elif event.button == 3 and self.phase == 'plan':
                    if self.act.remove_at(r, c):
                        self.sounds.play('click')

    def click_cell(self, r, c):
        """Clic izquierdo: coloca la carta elegida. Antes de soltar es gratis (gasta susurros);
        con la simulación corriendo gasta energía."""
        act = self.act
        if self.phase == 'plan':
            if act.card.kind == 'person' and (r, c) in act.seeds:
                act.remove_at(r, c)
                self.sounds.play('click')
            elif act.card.kind == 'truth' and (r, c) in act.plan_truths:
                act.remove_at(r, c)
                self.sounds.play('click')
            elif act.place(r, c):
                for cell in act.card.cells(r, c):
                    if act.board.inside(*cell):
                        self.renderer.born[cell] = self.now
                self.sounds.play('truth' if act.card.kind == 'truth' else 'place')
            else:
                self.sounds.play('error')
        elif self.phase == 'run' and act.live:
            if act.place(r, c, live=True):
                self.sounds.play('truth' if act.card.kind == 'truth' else 'place')
                self.calm = 0.0
            else:
                self.sounds.play('error')
                if act.energy < 1:
                    self.toast, self.toast_t = 'Sin energía: se recarga con las generaciones', 1.6
        self.refresh_buttons()

    # ---------- lógica ----------
    def update(self, dt):
        self.now += dt
        lv = self.levels.current()
        if self.phase in ('plan', 'run') and not self.overlay.active:
            self.state.clock -= dt
            if self.state.clock <= 0:
                self.state.clock = 0
                self.time_up()
        if self.running:
            self.calm += dt
            auto = 1.0
            if lv.type in ('survive', 'reach', 'reach3') and not self.danger:
                auto = 1 + min(1.5, max(0.0, self.calm - 3) / 2)     # tras 3 s sin novedades, hasta ×2.5
            self.auto = auto
            self.acc += dt * lv.speed * self.state.difficulty.speed_mult * auto * (3 if self.fast else 1)
            steps = 0
            while self.acc >= 1 and self.running and steps < 6:
                self.acc -= 1
                steps += 1
                result = self.act.step()
                self.handle_step_events()
                if result:
                    (self.win if result[0] == 'win' else self.fail)(result[1])
        self.dial.set_generation(self.act.board.generation)
        self.update_mood(lv)
        self.whispers.update(dt)
        self.shadow.update(dt)
        if self.palace:
            self.palace.heard = self.act.arrivals()
        self.dial.update(dt, self.running)
        self.clouds.update(dt, self.running, lv.speed / 6)
        self.renderer.update(self.act.board.grid, dt)
        if self.palace:
            self.palace.update(dt)
        if self.tiger:
            self.tiger.update(dt)
            if self.phase == 'finale' and self.tiger.done():
                self.show_win()
        self.toast_t -= dt
        self.drum_t -= dt
        if self.danger and self.running and self.drum_t <= 0:
            self.sounds.play('drum')
            self.drum_t = 0.45
        self.refresh_buttons()

    def update_mood(self, lv):
        """Qué tan fuerte es la mentira ahora: mueve la sombra del tigre y la música."""
        b, act = self.act.board, self.act
        mine, gossip = b.count(MINE), b.count(GOSSIP)
        if lv.type == 'defend':
            strength = min(1.0, max(0, gossip - 36) / 50)      # el tigre de la chismosa (sin contar su cañón)
        elif lv.type in ('reach3', 'final'):
            strength = act.arrivals() / lv.need * 0.75 + min(0.25, mine / 60)
        elif lv.type == 'survive':
            strength = min(1.0, mine / 8) * (0.3 + 0.7 * b.generation / act.gens)
        else:
            strength = min(1.0, mine / 12) * 0.5 + (0.5 if self.phase == 'finale' else 0)
        if self.tiger:
            strength = 0.0      # el tigre de bloques toma su lugar
        self.shadow.set_target(strength)
        intensity = (0.25 + 0.75 * strength) if self.running else 0.1
        tension = 1.0 if self.danger else (0.35 if self.running and lv.type in ('defend', 'final') else 0.0)
        self.sounds.mood(intensity, tension)

    def handle_step_events(self):
        if self.act.last_births is not None:
            self.renderer.mark_births(self.act.last_births, self.now)
            lv = self.levels.current()
            kinds = {1: 'truth' if lv.type == 'final' else 'rumor', 2: 'gossip', 5: 'doubt'}
            colors = {1: RED, 2: (42, 38, 34), 5: GREY}
            self.whispers.on_generation(self.act.last_births, self.act.last_deaths, self.act.board.grid, kinds, colors)
        self.danger = False
        for kind, value in self.act.events:
            if kind == 'births':
                self.sounds.play('blips')
            elif kind == 'arrival':
                self.sounds.play('chime')
                if self.palace:
                    self.palace.flash = 1.0
                self.toast, self.toast_t = f'El rey lo escuchó: {NUMBERS[value - 1]}', 2.0
            elif kind == 'danger':
                self.danger = value < 7
            elif kind == 'truth_gone':
                self.sounds.play('error')
                self.toast, self.toast_t = '¡Un desmentido se gastó! Pon otro (1 de energía)', 2.0
                self.calm = 0.0
            elif kind == 'energy':
                self.sounds.play('click')
        if any(k == 'arrival' for k, _ in self.act.events):
            self.calm = 0.0

    def refresh_buttons(self):
        lv, b = self.levels.current(), self.panel.buttons
        if self.phase == 'run':
            b['run'].text = 'Pausa' if self.running else 'Seguir'
        else:
            b['run'].text = {'defend': 'Que empiece la chismosa', 'final': 'Soltar la verdad'}.get(lv.type, 'Soltar el rumor')
        b['run'].enabled = self.phase == 'run' or (self.phase == 'plan' and self.act.ready())
        if self.phase == 'plan':
            b['back'].text, b['back'].enabled = '↶ Deshacer', bool(self.act.placements)
        else:
            b['back'].text = '◀ Atrás'
            b['back'].enabled = self.phase == 'run' and not self.running and bool(self.act.board.history)
        b['edit'].enabled = self.phase == 'run'
        b['clear'].enabled = self.phase == 'plan'
        b['fast'].text = 'Rápido: sí' if self.fast else 'Rápido: no'
        b['hint'].enabled = self.hints.can_reveal()
        pen = self.hints.penalty
        b['hint'].text = ((f'Pista (−{pen} s)' if pen else 'Pista gratis') if self.hints.can_reveal()
                          else ('Sin pistas' if not self.hints.allowed else 'Sin más pistas'))
        b['sound'].text = 'Sonido: sí' if self.sounds.enabled else 'Sonido: no'

    # ---------- dibujo ----------
    def draw_hover(self, s, ox, oy):
        """La carta elegida bajo el mouse: verde si se puede poner, gris si no; el planeador muestra su guía."""
        act = self.act
        if not self.hover or self.overlay.active or self.phase not in ('plan', 'run'):
            return
        live = self.phase == 'run'
        if live and not act.live:
            return
        r, c = self.hover
        card = act.card
        cells = [cell for cell in card.cells(r, c) if act.board.inside(*cell)]
        ok = len(cells) == len(card.cells(r, c)) and act.can_place(card, cells, live)
        if card.glider and ok:
            points, state = act.guide(r, c)
            col = {'hit': (212, 160, 23), 'wall': (120, 110, 95), 'miss': (150, 140, 125)}[state]
            for i, (y, x) in enumerate(points):
                pygame.draw.circle(s, col, (int(ox + x * CELL + CELL / 2), int(oy + y * CELL + CELL / 2)), 5 if state == 'hit' else 4)
            if points:
                y, x = points[-1]
                end = (int(ox + x * CELL + CELL / 2), int(oy + y * CELL + CELL / 2))
                label = {'hit': '¡Llega al palacio!', 'wall': 'Se deshace aquí', 'miss': 'Se pierde: no llega'}[state]
                t = fonts.ui(15, True).render(label, True, (255, 255, 255))
                box = t.get_rect(midbottom=(end[0], end[1] - 14)).inflate(14, 6)
                box.clamp_ip(pygame.Rect(ox, oy, BOARD_W, BOARD_H))
                pygame.draw.rect(s, RED if state == 'hit' else INK, box, border_radius=6)
                s.blit(t, t.get_rect(center=box.center))
                if state == 'wall':
                    pygame.draw.line(s, RED, (end[0] - 8, end[1] - 8), (end[0] + 8, end[1] + 8), 3)
                    pygame.draw.line(s, RED, (end[0] + 8, end[1] - 8), (end[0] - 8, end[1] + 8), 3)
        tint = pygame.Surface((CELL - 4, CELL - 4), pygame.SRCALPHA)
        tint.fill((61, 139, 79, 150) if ok else (120, 110, 95, 90))
        for a, b in cells:
            s.blit(tint, (ox + b * CELL + 2, oy + a * CELL + 2))

    def draw_fail_mark(self, s, ox, oy):
        """Tras perder: un círculo que late donde se rompió, con su explicación."""
        p = self.act.fail_point
        if not p or self.phase != 'result' or not self.overlay.active:
            return
        r, c = p
        cx, cy = int(ox + c * CELL + CELL / 2), int(oy + r * CELL + CELL / 2)
        pulse = 0.5 + 0.5 * math.sin(self.now * 5)
        pygame.draw.circle(s, RED, (cx, cy), int(26 + 8 * pulse), 4)
        pygame.draw.circle(s, RED, (cx, cy), 6)
        t = fonts.ui(16, True).render(self.act.fail_hint, True, (255, 255, 255))
        box = t.get_rect(midleft=(cx + 40, cy)).inflate(16, 8)
        if box.right > ox + BOARD_W:
            box = t.get_rect(midright=(cx - 40, cy)).inflate(16, 8)
        pygame.draw.rect(s, RED, box, border_radius=6)
        s.blit(t, t.get_rect(center=box.center))

    def draw_preview(self, s, ox, oy):
        """Fácil/Medio: anillos donde alguien va a creer y una × donde alguien va a olvidar."""
        births, deaths = self.act.preview()
        for r, c in zip(*births.nonzero()):
            cx, cy = ox + c * CELL + CELL // 2, oy + r * CELL + CELL // 2
            pygame.draw.circle(s, RED, (cx, cy + 4), 7, 2)
        for r, c in zip(*deaths.nonzero()):
            cx, cy = ox + c * CELL + CELL // 2, oy + r * CELL + CELL - 4
            pygame.draw.line(s, INK, (cx - 4, cy - 4), (cx + 4, cy + 4), 2)
            pygame.draw.line(s, INK, (cx + 4, cy - 4), (cx - 4, cy + 4), 2)

    def draw(self):
        s, lv, act = self.screen, self.levels.current(), self.act
        board = act.board
        self.background.draw(s)
        ox, oy = BOARD_X, BOARD_Y
        if lv.gun:
            Zone(0, 0, 11, 38).draw(s, ox, oy, CELL, INK, 22, border=False)
        if act.spawner:
            act.spawner.zone.draw(s, ox, oy, CELL, INK, 40)
        if lv.goal_zone:
            lv.goal_zone.draw(s, ox, oy, CELL, RED, 34)
        if lv.home_zone:
            lv.home_zone.draw(s, ox, oy, CELL, INK, 30)
        if self.phase in ('plan', 'intro') and lv.zone:
            lv.zone.draw(s, ox, oy, CELL, RED, 40)
            s.blit(fonts.ui(14, True).render('Susurra aquí', True, RED), (ox + lv.zone.c * CELL + 2, oy + lv.zone.r * CELL - 18 if lv.zone.r else oy + 2))
        self.shadow.draw(s)
        self.hints.draw(s, ox, oy, CELL, self.now)
        for r, c in zip(*board.fixed.nonzero()):
            (EmptyHouse if board.fixed[r, c] == EMPTY_HOUSE else TruthStone)(r, c).draw(s, ox, oy, CELL)
        for (r, c), born in act.truth_age.items():      # cuánto le queda a cada desmentido
            left = act.truth_left_life((r, c))
            rect = pygame.Rect(ox + c * CELL - 4, oy + r * CELL - 8, CELL + 8, CELL + 8)
            pygame.draw.arc(s, RED if left < 0.3 else (212, 160, 23), rect, 1.57, 1.57 + 6.283 * left, 3)
        self.renderer.draw(s, board.grid, board.fixed, ox, oy, self.now)
        self.draw_hover(s, ox, oy)
        if self.state.difficulty.preview and (self.phase == 'plan' or (self.phase == 'run' and not self.running)):
            self.draw_preview(s, ox, oy)
        if self.home:
            self.home.draw(s, ox, oy, CELL)
        if self.palace:
            self.palace.draw(s, ox, oy, CELL)
        if self.chismosa:
            self.chismosa.draw(s, ox, oy, CELL, self.now)
        self.clouds.draw(s)
        self.whispers.draw(s)
        if self.tiger:
            veil = pygame.Surface((BOARD_W, BOARD_H), pygame.SRCALPHA)
            veil.fill((239, 230, 210, min(170, int(self.tiger.t * 160))))
            s.blit(veil, (ox, oy))
            self.tiger.draw(s)
        self.draw_fail_mark(s, ox, oy)
        if self.toast_t > 0:
            t = fonts.ui(22, True).render(self.toast, True, (255, 255, 255))
            box = t.get_rect(midtop=(ox + BOARD_W // 2, oy + 12)).inflate(26, 12)
            pygame.draw.rect(s, RED, box, border_radius=8)
            s.blit(t, t.get_rect(center=box.center))
        if self.danger and lv.danger:
            t = fonts.ui(17, True).render(lv.danger, True, (255, 255, 255))
            box = t.get_rect(topright=(ox + BOARD_W - 12, oy + 10)).inflate(18, 8)
            pygame.draw.rect(s, RED, box, border_radius=6)
            s.blit(t, t.get_rect(center=box.center))
        tag = 'Elige carta (1-4) y haz clic · clic derecho quita' if self.phase == 'plan' else (('Avance rápido ⏩' if getattr(self, 'auto', 1) > 1.3 else 'Simulando…') if self.running else 'En pausa')
        if self.phase == 'plan' and lv.type == 'defend':
            tag = 'Pon un desmentido (真) en el camino de los chismes'
        stars = '  '.join('★' * v['stars'] for v in self.state.stats.values())
        diff = self.state.difficulty
        self.status.draw(s, f'{lv.name}', self.state.clock, stars, f'{diff.char} {diff.name} · {tag} · {lv.tip}')
        stats = []
        if act.live:
            stats.append(('Energía', '●' * act.energy + '○' * (act.energy_max - act.energy)))
        if act.max_seeds:
            stats.append(('Susurros', act.seeds_left()))
        if act.blocks:
            stats.append(('Desmentidos', act.truths_left()))
        if act.detector:
            stats.append(('Llegadas', f'{act.arrivals()} / {lv.need}'))
        stats.append(('Creyentes', board.count(MINE)))
        self.panel.draw(s, self.act.goal_text(), stats, self.hints.texts(), self.dial, f'de {act.gens} generaciones',
                        act.cards, act.card_index)
        self.overlay.draw(s)
