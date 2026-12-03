"""Modo Versus · El Mercado: 2 a 4 rumores (personas o CPU). El primero que llega 3 veces al rey gana."""
import random
import pygame
import fonts
from background import Background
from board import Board
from button import Button
from config import (WIDTH, HEIGHT, BOARD_X, BOARD_Y, BOARD_W, BOARD_H, CELL, COLS, ROWS, INK, PAPER, RED,
                    VERSUS_COLORS, VERSUS_TIME)
from overlay import Overlay
from player import Player, KING
from playerCpu import PlayerCpu
from score import Score
from screenBase import ScreenBase
from tiger import Tiger
from tigerShadow import TigerShadow
from whispers import WhisperManager
from villager import VillagerRenderer
from zone import Zone

SPEED = 8                      # generaciones por segundo
CLEAR_AREA = Zone(7, 15, 10, 10)
KINDS = ['Humano', 'CPU', '—']


class ScreenVersus(ScreenBase):
    def __init__(self, screen, state, sounds):
        super().__init__(screen, state, sounds)
        self.background = Background()
        self.renderer = VillagerRenderer(VERSUS_COLORS, COLS, ROWS)
        self.overlay = Overlay()
        self.score = Score()
        self.slots = ['Humano', 'CPU', '—', '—']
        self.slot_buttons = [Button((WIDTH // 2 - 470 + i * 240, 400, 220, 48), '', i) for i in range(4)]
        self.start_button = Button((WIDTH // 2 - 150, 560, 300, 56), 'Empezar partida', 'start', 'Enter', True)
        self.back_button = Button((WIDTH // 2 - 150, 630, 300, 44), 'Menú principal', 'menu', 'Esc')
        self.board = Board()
        self.players = []
        self.now = 0.0
        self.whispers = WhisperManager(BOARD_X, BOARD_Y, (BOARD_X, BOARD_Y, BOARD_W, BOARD_H), max_alive=8)
        self.shadow = TigerShadow((BOARD_X + BOARD_W // 2, BOARD_Y + BOARD_H // 2))
        self.leader = None

    def enter(self):
        self.phase = 'setup'
        self.overlay.hide()
        self.sounds.ambient()

    def start_match(self):
        self.board = Board()
        self.renderer.reset()
        self.players = []
        for i, kind in enumerate(self.slots):
            if kind == 'Humano':
                self.players.append(Player(i + 1))
            elif kind == 'CPU':
                self.players.append(PlayerCpu(i + 1))
        self.time_left = VERSUS_TIME
        self.acc = 0.0
        self.tiger = None
        self.winner = None
        self.toast, self.toast_t = '', 0.0
        self.phase = 'play'
        self.overlay.hide()
        self.whispers.clear()
        self.shadow.strength = 0.0
        self.leader = None
        self.sounds.theme('versus')

    def human(self, number):
        for p in self.players:
            if p.number == number and not p.is_cpu:
                return p
        return None

    # ---------- entrada ----------
    def handle_event(self, event):
        if self.phase == 'setup':
            return self.handle_setup(event)
        if self.overlay.active:
            action = self.overlay.handle_event(event)
            if action == 'again':
                self.start_match()
            elif action == 'setup':
                self.enter()
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.enter()
                return
            for p in self.players:
                if p.is_cpu:
                    continue
                act = p.action_for(event.key)
                if act == 'stamp':
                    self.sounds.play('place' if p.stamp(self.board) else 'error')
                elif act == 'cycle':
                    p.cycle()
                    self.sounds.play('click')
                elif act in ('up', 'down', 'left', 'right'):
                    d = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}[act]
                    p.r += d[0]
                    p.c += d[1]
                    p.clamp()
                    p.repeat = 0.28
        p1 = self.human(1)
        if p1 and self.phase == 'play':
            if event.type == pygame.MOUSEMOTION or event.type == pygame.MOUSEBUTTONDOWN:
                c = (event.pos[0] - BOARD_X) // CELL
                r = (event.pos[1] - BOARD_Y) // CELL
                if 0 <= r < ROWS and 0 <= c < COLS:
                    p1.r = r - p1.pattern.height // 2
                    p1.c = c - p1.pattern.width // 2
                    p1.clamp()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.sounds.play('place' if p1.stamp(self.board) else 'error')
                elif event.button == 3:
                    p1.cycle()

    def handle_setup(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.go('main')
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.active_slots() >= 2:
                self.start_match()
            elif pygame.K_1 <= event.key <= pygame.K_4:
                self.cycle_slot(event.key - pygame.K_1)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.slot_buttons:
                if b.hit(event.pos):
                    self.cycle_slot(b.action)
            if self.start_button.hit(event.pos):
                self.start_match()
            if self.back_button.hit(event.pos):
                self.go('main')

    def cycle_slot(self, i):
        self.slots[i] = KINDS[(KINDS.index(self.slots[i]) + 1) % 3]
        self.sounds.play('click')

    def active_slots(self):
        return sum(1 for s in self.slots if s != '—')

    # ---------- lógica ----------
    def update(self, dt):
        self.now += dt
        if self.phase != 'play' and self.phase != 'finale':
            return
        if self.phase == 'play':
            self.time_left -= dt
            if self.time_left <= 0:
                self.time_left = 0
                self.end_match(time_up=True)
            for p in self.players:
                if p.update(dt, self.board) and p.is_cpu:
                    self.sounds.play('place')
            self.acc += dt * SPEED
            n = 0
            while self.acc >= 1 and self.phase == 'play' and n < 4:
                self.acc -= 1
                n += 1
                before = self.board.grid > 0
                births = self.board.step()
                self.renderer.mark_births(births, self.now)
                self.whispers.on_generation(births, before & (self.board.grid == 0), self.board.grid,
                                            {1: 'rumor', 2: 'rumor', 3: 'rumor', 4: 'rumor', 5: 'doubt'}, VERSUS_COLORS)
                self.check_king()
        self.renderer.update(self.board.grid, dt)
        self.whispers.update(dt)
        best = max(self.players, key=lambda p: p.score, default=None)
        if best and best.score and best is not self.leader:
            self.leader = best
            self.shadow.set_color(best.color)
        top = best.score if best else 0
        self.shadow.set_target(0 if self.tiger else top / 3 * 0.85)
        self.shadow.update(dt)
        self.sounds.mood(min(1.0, self.board.count() / 60), top / 3)
        self.toast_t -= dt
        if self.tiger:
            self.tiger.update(dt)
            if self.phase == 'finale' and self.tiger.done():
                self.show_end()

    def check_king(self):
        colors = {c for c in self.board.colors_in(KING) if 1 <= c <= 4}
        if not colors:
            return
        self.board.take_zone(CLEAR_AREA)
        for p in self.players:
            if p.number in colors and p.cool <= 0:
                p.score += 1
                p.cool = 1.5
                self.toast, self.toast_t = f'¡{p.name} llega al rey! {"一二三"[p.score - 1]}', 1.6
                self.toast_color = p.color
                self.sounds.play('chime')
                if p.score >= 3 and not self.winner:
                    self.winner = p
        if self.winner:
            self.end_match()

    def end_match(self, time_up=False):
        if not self.winner:
            self.winner = max(self.players, key=lambda p: (p.score, self.board.count(p.number)))
        self.time_up = time_up
        self.phase = 'finale'
        self.sounds.play('gong')
        self.tiger = Tiger((BOARD_X + BOARD_W // 2, BOARD_Y + BOARD_H // 2 - 20), color=self.winner.color)

    def show_end(self):
        self.phase = 'end'
        w = self.winner
        ranking = sorted(self.players, key=lambda p: -p.score)
        lines = ['Se acabó el tiempo: ganó quien llegó más veces al rey.' if self.time_up
                 else 'Tres veces lo escuchó el rey… y ahora cree que hay un tigre.',
                 '   '.join(f'{p.name}: {"●" * p.score}{"○" * (3 - p.score)}' for p in ranking)]
        self.overlay.show(title=f'¡Gana el rumor {w.name.lower()}!', big='虎', big_color=w.color, lines=lines,
                          buttons=[('Revancha', 'again'), ('Cambiar jugadores', 'setup')])

    # ---------- dibujo ----------
    def draw(self):
        s = self.screen
        if self.phase == 'setup':
            return self.draw_setup()
        self.background.draw(s)
        ox, oy = BOARD_X, BOARD_Y
        for p in self.players:
            Zone(p.qr, p.qc, 12, 20).draw(s, ox, oy, CELL, p.color, 22, border=False)
        Zone(6, 14, 12, 12).draw(s, ox, oy, CELL, INK, 26, border=False)
        KING.draw(s, ox, oy, CELL, RED, 60)
        hidden = None
        self.shadow.draw(s)
        self.renderer.draw(s, self.board.grid, self.board.fixed, ox, oy, self.now)
        kx, ky = ox + 20 * CELL, oy + 12 * CELL
        pygame.draw.polygon(s, INK, [(kx - 52, ky - 18), (kx, ky - 58), (kx + 52, ky - 18)])
        for dx in (-36, -12, 12, 36):
            pygame.draw.rect(s, RED, (kx + dx - 3, ky - 20, 6, 34))
        fonts.blit_center(s, fonts.brush(46).render('王', True, RED), (kx, ky - 80))
        if self.phase == 'play':
            for p in self.players:
                if not p.is_cpu:
                    p.draw_cursor(s, ox, oy, self.now)
        self.whispers.draw(s)
        if self.tiger:
            veil = pygame.Surface((BOARD_W, BOARD_H), pygame.SRCALPHA)
            veil.fill((239, 230, 210, min(170, int(self.tiger.t * 160))))
            s.blit(veil, (ox, oy))
            self.tiger.draw(s)
        self.score.draw(s, self.players, y=18)
        m, sec = int(self.time_left) // 60, int(self.time_left) % 60
        clock = fonts.ui(28, True).render(f'{m}:{sec:02d}', True, PAPER)
        s.blit(clock, clock.get_rect(topright=(WIDTH - 22, BOARD_Y + 4)))
        y = BOARD_Y + 60
        for p in self.players:
            if p.is_cpu:
                continue
            s.blit(fonts.ui(15, True).render(p.name, True, p.color), (WIDTH - 236, y))
            s.blit(fonts.ui(13).render(Player.HELP[p.number], True, PAPER), (WIDTH - 236, y + 20))
            s.blit(fonts.ui(13).render(f'Figura: {p.pattern.name} ({p.pattern.cost} energía)', True, (190, 180, 160)), (WIDTH - 236, y + 38))
            y += 70
        s.blit(fonts.ui(13).render('La guía de puntos brilla si tu figura', True, (190, 180, 160)), (WIDTH - 236, HEIGHT - 70))
        s.blit(fonts.ui(13).render('va a llegar al rey (王). Esc: menú', True, (190, 180, 160)), (WIDTH - 236, HEIGHT - 52))
        if self.toast_t > 0:
            t = fonts.ui(24, True).render(self.toast, True, (255, 255, 255))
            box = t.get_rect(midtop=(ox + BOARD_W // 2, oy + 16)).inflate(26, 12)
            pygame.draw.rect(s, self.toast_color, box, border_radius=8)
            s.blit(t, t.get_rect(center=box.center))
        self.overlay.draw(s)

    def draw_setup(self):
        s = self.screen
        Background.scenery(s, s.get_rect(), seed=31)
        box = pygame.Rect(WIDTH // 2 - 500, 40, 1000, 650)
        pygame.draw.rect(s, (58, 42, 28), box.inflate(16, 16), border_radius=10)
        pygame.draw.rect(s, PAPER, box, border_radius=8)
        fonts.blit_center(s, fonts.brush(90).render('市', True, RED), (WIDTH // 2, 110))
        fonts.blit_center(s, fonts.ui(32, True).render('Modo Versus · El Mercado', True, INK), (WIDTH // 2, 182))
        txt = ['Cada jugador es un rumor. Lanza planeadores (1 de energía) o naves (2) desde tu esquina.',
               'El primero que llega TRES veces al rey (王) gana. Si chocan tres rumores distintos, nace la duda (gris).']
        for i, t in enumerate(txt):
            fonts.blit_center(s, fonts.ui(18).render(t, True, INK), (WIDTH // 2, 230 + i * 26))
        fonts.blit_center(s, fonts.ui(16, True).render('Haz clic (o pulsa 1-4) para elegir Humano, CPU o vacío. Mínimo 2 rumores.', True, (110, 90, 70)), (WIDTH // 2, 300))
        for i, b in enumerate(self.slot_buttons):
            n = i + 1
            col = VERSUS_COLORS[n]
            card = pygame.Rect(b.rect.x, 330, b.rect.w, 190)
            pygame.draw.rect(s, (250, 244, 230), card, border_radius=8)
            pygame.draw.rect(s, col, card, 3, border_radius=8)
            s.blit(fonts.ui(22, True).render(Player(n).name, True, col), (card.x + 14, card.y + 10))
            b.text = self.slots[i]
            b.primary = False
            b.draw(s, dark_bg=False)
            for j, line in enumerate(fonts.wrap(Player.HELP[n], fonts.ui(14), card.w - 24)):
                s.blit(fonts.ui(14).render(line, True, INK), (card.x + 12, card.y + 128 + j * 18))
        self.start_button.enabled = self.active_slots() >= 2
        self.start_button.draw(s, dark_bg=False)
        self.back_button.draw(s, dark_bg=False)
