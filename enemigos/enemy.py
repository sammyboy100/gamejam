"""Clase base de los enemigos (como Enemy en el Galaga): física, vida, parpadeo al ser golpeado."""
import random
import pygame
from config import GROUND, GRAVITY
from collisionDetector import CollisionDetector


class Enemy:
    max_hp = 3
    w, h = 13, 29
    damage = 1
    name = 'enemigo'
    whispers = []

    def __init__(self, x, y=GROUND):
        self.x, self.y = float(x), float(y)
        self.vx = self.vy = 0.0
        self.hp = self.max_hp
        self.face = -1
        self.state = 'idle'
        self.timer = 0.0
        self.flash = 0.0
        self.on_ground = True
        self.alive = True
        self.attack_landed = False
        self.talk = random.uniform(1, 4)
        self.uid = random.random()

    def rect(self):
        return pygame.Rect(int(self.x - self.w / 2), int(self.y - self.h), self.w, self.h)

    def attack_box(self):
        return None

    def set_state(self, name, duration=0.0):
        self.state, self.timer = name, duration
        if name.startswith('attack'):
            self.attack_landed = False

    def hurt(self, damage, direction):
        """Devuelve True si murió."""
        self.hp -= damage
        self.flash = 0.15
        self.on_hurt(damage, direction)
        if self.hp <= 0:
            self.alive = False
        return not self.alive

    def on_hurt(self, damage, direction):
        self.vx = direction * (190 if damage > 1 else 110)
        self.vy = -80
        self.set_state('hurt', 0.35)

    def physics(self, dt, platforms, world_w, gravity=True):
        if gravity:
            self.vy = min(550, self.vy + GRAVITY * dt)
        prev = self.y
        self.x = max(15, min(world_w - 15, self.x + self.vx * dt))
        self.y += self.vy * dt
        CollisionDetector.land(self, prev, platforms, GROUND)

    def update(self, dt, player, world):
        self.timer -= dt
        self.flash -= dt
        self.talk -= dt

    def wants_to_talk(self):
        if self.talk <= 0 and self.whispers:
            self.talk = random.uniform(3, 6)
            return random.choice(self.whispers)
        return None

    def draw(self, surface, camera, t):
        raise NotImplementedError
