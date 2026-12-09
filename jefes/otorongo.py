"""El otorongo (jaguar): nace cuando tres chasquis se juntan. 三人成虎: tres voces hacen un tigre."""
import math
import pygame
from enemy import Enemy
from spriteSheet import SpriteSheet
from config import OCHRE, INK, BONE, CARMINE, CARMINE_LIGHT, TERRACOTTA


class Otorongo(Enemy):
    max_hp = 18
    w, h = 48, 30
    damage = 1
    name = 'otorongo'
    whispers = []

    def __init__(self, x, y=231):
        super().__init__(x, y)
        self.cooldown = 1.0
        self.sprites = SpriteSheet('otorongo')   # El Otorongo de Hierro: quieto, caminar, preparar, zarpazo, salto, rugido, herido, muerte
        self.set_state('roar', 1.1)

    def on_hurt(self, damage, direction):
        if damage > 1:
            self.vx = direction * 60

    def update(self, dt, player, world):
        super().update(dt, player, world)
        self.cooldown -= dt
        dx = player.x - self.x
        adx, direction = abs(dx), (1 if dx > 0 else -1)
        s = self.state
        if s == 'roar':
            self.vx = 0
            if self.timer <= 0:
                self.set_state('prowl')
        elif s == 'prowl':
            self.face, self.vx = direction, direction * 65
            if adx < 47 and self.cooldown <= 0:
                self.set_state('windup', 0.46)
                self.vx = 0
            elif 85 < adx < 230 and self.cooldown <= 0 and self.on_ground:
                self.set_state('crouch', 0.72)
                self.vx = 0
        elif s == 'windup':
            self.vx = 0
            if self.timer <= 0:
                self.set_state('attack', 0.16)
                self.damage = 1
        elif s == 'attack':
            if self.timer <= 0:
                self.set_state('rest', 0.55)
                self.cooldown = 0.8
        elif s == 'crouch':
            self.vx, self.face = 0, direction
            if self.timer <= 0:
                self.set_state('attack_pounce')
                self.vx, self.vy, self.on_ground = self.face * 250, -280, False
                self.damage = 2
                world.sounds.play('roar')
        elif s == 'attack_pounce':
            if self.on_ground:
                self.set_state('rest', 0.7)
                self.cooldown, self.vx = 1.1, 0
                world.camera.add_shake(0.25)
                world.particles.burst(self.x, self.y, INK, 10, 80)
        elif s == 'rest':
            self.vx *= 0.8
            if self.timer <= 0:
                self.set_state('prowl')
        self.physics(dt, world.platforms, world.width)

    def attack_box(self):
        if self.state == 'attack':
            x = self.x if self.face > 0 else self.x - 46
            return pygame.Rect(int(x), int(self.y - 29), 46, 26)
        if self.state == 'attack_pounce':
            return self.rect()
        return None

    def pose(self):
        s = self.state
        if self.flash > 0:
            return 'herido'
        if s == 'roar':
            return 'rugido'
        if s in ('windup', 'crouch'):
            return 'preparar'
        if s == 'attack':
            return 'zarpazo'
        if s == 'attack_pounce':
            return 'salto'
        return 'caminar' if abs(self.vx) > 8 else 'quieto'

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, self.y)
        f = self.face
        if self.sprites.available():          # dibujo final; si faltan los PNG se usa el provisional de abajo
            self.sprites.draw(surface, self.pose(), sx, sy, f)
            return
        crouch = 5 if self.state == 'crouch' else 0
        body = BONE if self.flash > 0 else OCHRE
        run = int(math.sin(t * 12) * (3 if self.state == 'prowl' else 0))
        for lx, ph in ((-15, run), (-7, -run), (9, run), (16, -run)):
            pygame.draw.line(surface, TERRACOTTA, (sx + lx * f, sy - 11 + crouch), (sx + (lx + ph) * f, sy), 3)
        torso = pygame.Rect(0, 0, 46, 18 - crouch // 2)
        torso.midbottom = (sx, sy - 7 + crouch)
        pygame.draw.ellipse(surface, body, torso)
        head = (sx + f * 24, sy - 22 + crouch)
        pygame.draw.circle(surface, body, head, 8)
        pygame.draw.polygon(surface, body, [(head[0] - 6, head[1] - 5), (head[0] - 4, head[1] - 11), (head[0] - 1, head[1] - 6)])
        pygame.draw.polygon(surface, body, [(head[0] + 6, head[1] - 5), (head[0] + 4, head[1] - 11), (head[0] + 1, head[1] - 6)])
        for i in range(-17, 18, 7):   # manchas (rosetas) de jaguar
            for j in (-3, 2):
                pygame.draw.circle(surface, INK, (sx + i, torso.centery + j), 2, 1)
        tail = [(sx - f * 22, sy - 17 + crouch), (sx - f * 34, sy - 24), (sx - f * 33, sy - 33 + int(math.sin(t * 5) * 3))]
        pygame.draw.lines(surface, body, False, tail, 3)
        eye = CARMINE_LIGHT if self.state in ('crouch', 'windup') else CARMINE
        pygame.draw.rect(surface, eye, (head[0] + f * 3 - 1, head[1] - 2, 3, 2))
        if self.state in ('crouch', 'windup'):
            pygame.draw.ellipse(surface, CARMINE, torso.inflate(16, 14), 1)
        if self.state == 'attack':
            for k in range(3):
                pygame.draw.arc(surface, BONE, (head[0] + f * 8 - 16, head[1] - 12 - k * 2, 32, 30), -1, 1, 1)
