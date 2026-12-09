"""Chasqui poseído por el rumor: corre a juntarse con otros chasquis y ataca de cerca."""
import math
import pygame
from enemy import Enemy
from spriteSheet import SpriteSheet
from config import STONE, STONE_DARK, BONE, CARMINE, CARMINE_LIGHT, OCHRE, INK


class Chasqui(Enemy):
    max_hp = 3
    w, h = 16, 44
    name = 'chasqui'
    whispers = ['¿oíste…?', 'son Viracochas…', 'vienen del mar', 'dicen que…', 'lo vio mi tambo']

    def update(self, dt, player, world):
        super().update(dt, player, world)
        dx = player.x - self.x
        adx, direction = abs(dx), (1 if dx > 0 else -1)
        if self.state == 'hurt':
            self.vx *= 0.9
            if self.timer <= 0:
                self.set_state('gather')
        elif self.state in ('idle', 'gather'):
            self.face = direction
            if adx < 135 and abs(player.y - self.y) < 45:
                self.set_state('approach')
            elif adx < 380:      # el rumor los junta: buscan a los otros chasquis
                others = [e for e in world.enemies if e is not self and isinstance(e, Chasqui) and e.alive]
                if others:
                    cx = sum(e.x for e in others) / len(others)
                    if abs(cx - self.x) > 25:
                        self.vx = (1 if cx > self.x else -1) * 24
                        self.face = 1 if cx > self.x else -1
                    else:
                        self.vx *= 0.8
            else:
                self.vx *= 0.8
        elif self.state == 'approach':
            self.face = direction
            self.vx = direction * 48
            if adx < 31:
                self.set_state('windup', 0.58)
                self.vx = 0
            elif adx > 180:
                self.set_state('gather')
        elif self.state == 'windup':
            self.vx, self.face = 0, direction
            if self.timer <= 0:
                self.set_state('attack', 0.18)
                self.vx = self.face * 180
        elif self.state == 'attack':
            if self.timer <= 0:
                self.set_state('recover', 0.7)
                self.vx = 0
        elif self.state == 'recover':
            self.vx *= 0.85
            if self.timer <= 0:
                self.set_state('gather')
        self.physics(dt, world.platforms, world.width)

    def attack_box(self):
        if self.state != 'attack':
            return None
        x = self.x if self.face > 0 else self.x - 23
        return pygame.Rect(int(x), int(self.y - 34), 23, 22)

    def pose(self):
        s = self.state
        if s == 'hurt':
            return 'herido'
        if s == 'windup':
            return 'preparar'
        if s == 'attack':
            return 'atacar'
        if abs(self.vx) > 10:
            return 'correr'
        return 'quieto'

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, self.y)
        if not hasattr(self, 'sprites'):
            self.sprites = SpriteSheet('chasqui')
        if self.sprites.available():
            tint = (90, 90, 90) if self.flash > 0 else None
            self.sprites.draw(surface, self.pose(), sx, sy, self.face, tint=tint)
            if self.state == 'windup' and int(t * 12) % 2:
                pygame.draw.circle(surface, CARMINE_LIGHT, (sx + self.face * 4, sy - 26), 2)
            return
        f = self.face
        bob = int(math.sin(t * 3 + self.uid * 10))
        lean = -2 if self.state == 'windup' else (3 if self.state == 'attack' else 0)
        body = STONE if self.flash <= 0 else BONE
        pygame.draw.line(surface, INK, (sx - 2, sy - 9), (sx - 3, sy), 2)
        pygame.draw.line(surface, INK, (sx + 2, sy - 9), (sx + 3, sy), 2)
        pygame.draw.polygon(surface, body, [(sx - 7, sy - 8), (sx + 7, sy - 8), (sx + 5 + lean * f, sy - 23 + bob),
                                            (sx - 5 + lean * f, sy - 23 + bob)])
        for i in range(-6, 7, 3):   # franja ajedrezada del unku de chasqui
            pygame.draw.rect(surface, BONE if (i // 3) % 2 else STONE_DARK, (sx + i, sy - 14, 2, 2))
        hx = sx + lean * f
        pygame.draw.rect(surface, STONE_DARK if self.flash <= 0 else BONE, (hx - 3, sy - 29 + bob, 7, 7))
        for k in (-3, 0, 3):        # tocado de plumas blancas
            pygame.draw.line(surface, BONE, (hx + k, sy - 29 + bob), (hx + k - f, sy - 34 + bob), 1)
        glow = CARMINE_LIGHT if self.state == 'windup' or int(t * 4 + self.uid * 9) % 5 else CARMINE
        surface.set_at((hx + f * 1, sy - 26 + bob), glow)
        surface.set_at((hx + f * 3, sy - 26 + bob), glow)
        if self.state == 'windup':
            pygame.draw.circle(surface, CARMINE, (hx + f * 2, sy - 26), 6, 1)
        # pututu (caracola) en la mano
        pygame.draw.circle(surface, OCHRE, (sx - f * 7, sy - 16), 2)
