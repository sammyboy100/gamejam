"""Alabardero: pelea cuerpo a cuerpo con una alabarda larga y te empuja.
Si atacas sin parar, a veces salta hacia atrás para esquivarte."""
import random
import pygame
from soldier import Soldier, STEEL, STEEL_DARK
from config import OCHRE


class Alabardero(Soldier):
    max_hp = 4
    reach = 36
    windup_time = 0.55
    sprite_name = 'alabardero'     # soldado español
    cursed_sprite = 'penitente'    # con oro maldito: el Penitente de Oro
    shouts_alert = ['¡Allí!', '¡Un indio!', '¡Por el rey!', '¡Rodeadlo!']

    def update(self, dt, player, world):
        # reacción: si el jugador ataca sin parar y está cerca, salta atrás
        if (self.state in ('chase', 'wait') and world.aggression() >= 4 and abs(player.x - self.x) < 50
                and random.random() < dt * 2.5):
            self.vx = (-1 if player.x > self.x else 1) * 160
            self.vy = -120
            self.set_state('hurt', 0.25)          # usa la animación de retroceso
            world.texts.add('¡Ja!', self.x, self.y - self.h - 6, (200, 190, 170), 0.8, 8, shout=True)
        super().update(dt, player, world)

    def start_attack(self, world, player):
        self.set_state('attack', 0.2)
        self.vx = self.face * 200                 # estocada con impulso

    def attack_box(self):
        if self.state != 'attack':
            return None
        x = self.x if self.face > 0 else self.x - 46
        return pygame.Rect(int(x), int(self.y - 32), 46, 14)

    def draw_weapon(self, surface, sx, sy, t):
        f = self.face
        if self.state == 'attack':
            start, end = (sx + f * 2, sy - 27), (sx + f * 44, sy - 27)
        elif self.state == 'windup':
            start, end = (sx - f * 12, sy - 30), (sx + f * 18, sy - 24)
        else:
            start, end = (sx + f * 6, sy - 4), (sx + f * 10, sy - 56)
        pygame.draw.line(surface, (92, 64, 40), start, end, 2)
        pygame.draw.polygon(surface, STEEL, [end, (end[0] - f * 5, end[1] - 4), (end[0] - f * 5, end[1] + 4)])
        pygame.draw.line(surface, STEEL_DARK, (end[0] - f * 4, end[1] - 6), (end[0] - f * 4, end[1] + 6), 2)
