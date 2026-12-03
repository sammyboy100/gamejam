"""Menú principal: tutorial, modo historia (con dificultad), modo versus y salir.
De fondo late el Juego de la Vida con células que aparecen y se desvanecen (lifeLoader)."""
import pygame
import fonts
from button import Button
from config import WIDTH, HEIGHT, INK, PAPER, RED, GOLD
from difficulty import DIFFICULTIES
from lifeLoader import LifeLoader
from screenBase import ScreenBase


class ScreenMain(ScreenBase):
    def __init__(self, screen, state, sounds):
        super().__init__(screen, state, sounds)
        self.loader = LifeLoader(WIDTH, HEIGHT, cell_size=18, cell_radius=4, density=0.22, fade_duration=0.9,
                                 max_opacity=0.13, step_interval=0.55, color=INK)
        self.buttons = [Button((90, 372, 360, 52), 'Tutorial · Aprende las reglas', 'tutorial', 'T'),
                        Button((90, 436, 360, 58), 'Modo Historia', 'story', '1', True),
                        Button((90, 506, 360, 52), 'Modo Versus · El Mercado', 'versus', '2'),
                        Button((90, 570, 360, 46), 'Salir', 'quit', 'Esc')]
        self.card = pygame.Rect(720, 300, 470, 330)
        self.chips = [Button((self.card.x + 24 + i * 108, self.card.y + 64, 100, 46), d.name, i)
                      for i, d in enumerate(DIFFICULTIES)]

    def enter(self):
        self.sounds.ambient()

    def selected(self):
        return [d.key for d in DIFFICULTIES].index(self.state.difficulty.key)

    def choose(self, i):
        self.state.set_difficulty(DIFFICULTIES[i % len(DIFFICULTIES)].key)
        self.sounds.play('click')

    def handle_event(self, event):
        action = None
        if event.type == pygame.KEYDOWN:
            action = {pygame.K_t: 'tutorial', pygame.K_1: 'story', pygame.K_RETURN: 'story',
                      pygame.K_2: 'versus', pygame.K_ESCAPE: 'quit'}.get(event.key)
            if event.key == pygame.K_LEFT:
                self.choose(self.selected() - 1)
            elif event.key == pygame.K_RIGHT:
                self.choose(self.selected() + 1)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.buttons:
                if b.hit(event.pos):
                    action = b.action
            for b in self.chips:
                if b.hit(event.pos):
                    self.choose(b.action)
        if not action:
            return
        self.sounds.play('click')
        if action == 'quit':
            self.go(None)
        elif action == 'story':
            self.state.reset()
            self.go('load>intro')
        else:
            self.go('load>' + action)

    def update(self, dt):
        self.loader.update(dt)

    def draw(self):
        s = self.screen
        s.fill(PAPER)
        self.loader.draw(s)
        pygame.draw.circle(s, RED, (WIDTH - 150, 120), 56)
        s.blit(fonts.brush(150).render('三人成虎', True, RED), (80, 40))
        s.blit(fonts.ui(40, True).render('Rumor Vivo', True, INK), (90, 220))
        s.blit(fonts.ui(19).render('Si una persona dice que hay un tigre en el mercado, nadie le cree.', True, INK), (90, 276))
        s.blit(fonts.ui(19).render('Si lo dicen tres, todos lo creen.', True, INK), (90, 302))
        s.blit(fonts.ui(15, True).render('El Juego de la Vida de Conway usa la misma regla: nace con exactamente 3 vecinos.',
                                         True, (110, 90, 70)), (90, 334))
        for b in self.buttons:
            b.draw(s, dark_bg=False)
        # tarjeta de dificultad
        card = self.card
        pygame.draw.rect(s, (58, 42, 28), card.inflate(14, 14), border_radius=12)
        pygame.draw.rect(s, (250, 244, 230), card, border_radius=9)
        s.blit(fonts.ui(15, True).render('DIFICULTAD DEL MODO HISTORIA  ·  ← →', True, (110, 90, 70)), (card.x + 24, card.y + 24))
        sel = self.selected()
        for i, b in enumerate(self.chips):
            b.primary = i == sel
            b.draw(s, dark_bg=False)
        d = DIFFICULTIES[sel]
        fonts.blit_center(s, fonts.brush(78).render(d.char, True, RED), (card.x + 70, card.y + 172))
        s.blit(fonts.ui(26, True).render(d.name, True, INK), (card.x + 130, card.y + 134))
        m, sec = d.clock // 60, d.clock % 60
        s.blit(fonts.ui(16, True).render(f'Reloj: {m}:{sec:02d} para los 5 actos', True, (110, 90, 70)), (card.x + 130, card.y + 168))
        y = card.y + 214
        for line in d.description:
            pygame.draw.circle(s, GOLD, (card.x + 32, y + 10), 4)
            s.blit(fonts.ui(16).render(line, True, INK), (card.x + 46, y))
            y += 28
        s.blit(fonts.ui(14).render('Proyecto Game Jam · PyGame + numpy', True, (110, 90, 70)), (90, HEIGHT - 34))
