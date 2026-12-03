"""Resultados del modo historia: tiempo, intentos, pistas y estrellas por acto."""
import pygame
import fonts
from background import Background
from button import Button
from config import WIDTH, HEIGHT, INK, PAPER, RED, GOLD
from levelManager import LevelManager
from screenBase import ScreenBase


class ScreenResult(ScreenBase):
    def __init__(self, screen, state, sounds):
        super().__init__(screen, state, sounds)
        self.names = [lv.name for lv in LevelManager().levels]
        self.bg = pygame.Surface((WIDTH, HEIGHT))
        Background.scenery(self.bg, self.bg.get_rect(), seed=21)
        self.buttons = [Button((WIDTH // 2 - 230, 600, 220, 50), 'Jugar de nuevo', 'intro', primary=True),
                        Button((WIDTH // 2 + 10, 600, 220, 50), 'Menú principal', 'main')]

    def enter(self):
        self.sounds.ambient()

    def handle_event(self, event):
        action = None
        if event.type == pygame.KEYDOWN:
            action = {pygame.K_RETURN: 'intro', pygame.K_ESCAPE: 'main'}.get(event.key)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.buttons:
                if b.hit(event.pos):
                    action = b.action
        if action:
            if action == 'intro':
                self.state.reset()
                action = 'load>intro'
            self.go(action)

    def draw(self):
        s = self.screen
        s.blit(self.bg, (0, 0))
        box = pygame.Rect(WIDTH // 2 - 380, 60, 760, 600)
        pygame.draw.rect(s, (58, 42, 28), box.inflate(16, 16), border_radius=10)
        pygame.draw.rect(s, PAPER, box, border_radius=8)
        title = 'Se acabó el tiempo' if self.state.timed_out else 'Tus resultados'
        fonts.blit_center(s, fonts.brush(70).render('败' if self.state.timed_out else '虎', True, RED), (WIDTH // 2, 118))
        fonts.blit_center(s, fonts.ui(30, True).render(title, True, INK), (WIDTH // 2, 182))
        head = fonts.ui(17, True)
        row = fonts.ui(18)
        cols = [box.left + 50, box.left + 400, box.left + 500, box.left + 590, box.left + 660]
        for x, t in zip(cols, ['Acto', 'Tiempo', 'Intentos', 'Pistas', 'Estrellas']):
            s.blit(head.render(t, True, INK), (x, 222))
        pygame.draw.line(s, INK, (box.left + 40, 248), (box.right - 40, 248), 2)
        for i, name in enumerate(self.names):
            st = self.state.stats.get(i)
            y = 262 + i * 44
            s.blit(row.render(name, True, INK), (cols[0], y))
            if st:
                m, sec = int(st['time']) // 60, int(st['time']) % 60
                vals = [f'{m}:{sec:02d}', str(st['tries']), str(st['hints'])]
                for x, v in zip(cols[1:4], vals):
                    s.blit(row.render(v, True, INK), (x, y))
                s.blit(fonts.ui(20, True).render('★' * st['stars'] + '☆' * (3 - st['stars']), True, GOLD), (cols[4] - 6, y - 2))
            else:
                s.blit(row.render('—', True, (150, 140, 120)), (cols[1], y))
        m, sec = int(self.state.clock) // 60, int(self.state.clock) % 60
        d = self.state.difficulty
        summary = f'{d.char} {d.name}  ·  {self.state.total_stars()} de 15 estrellas  ·  Te sobraron {m}:{sec:02d} del reloj'
        fonts.blit_center(s, fonts.ui(21, True).render(summary, True, INK), (WIDTH // 2, 560))
        for b in self.buttons:
            b.draw(s, dark_bg=False)
