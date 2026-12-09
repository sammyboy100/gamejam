"""Huaca enferma del Taki Onqoy: un ídolo de piedra envenenado por la reliquia del Fraile.
Al vencerla queda de rodillas y el jugador decide: destruirla (J) o purificarla (E, cuesta Kallpa).
En el Ukhu Pacha se ve sana y no ataca."""
import math
import pygame
from enemy import Enemy
from spriteSheet import SpriteSheet
from config import STONE, STONE_DARK, BONE, CARMINE, CARMINE_LIGHT, INK


class Huaca(Enemy):
    max_hp = 4
    w, h = 16, 30
    name = 'huaca'
    whispers = ['¡son dioses!', 'arrodíllate…', 'Viracocha volvió']

    PURIFY_COST = 30

    def __init__(self, x, y=231):
        super().__init__(x, y)
        self.set_state('idle', 1.5)
        self.kneeling = False
        self.fate = None              # 'purificada' o 'destruida'
        self.spirit_view = False
        # dos versiones del ídolo (Flow); si faltan, la huaca antigua
        self.sprites = SpriteSheet('huaca1' if self.uid < 0.5 else 'huaca2')
        if not self.sprites.available():
            self.sprites = SpriteSheet('huaca')   # poses: quieto, preparar, atacar, herido, arrodillada, sana
        if self.sprites.available():
            self.w, self.h = 22, 46
        self.fired = 0.0

    def pose(self):
        if self.kneeling:
            return 'arrodillada'
        if self.spirit_view:
            return 'sana'
        if self.state == 'hurt':
            return 'herido'
        if self.fired > 0:
            return 'atacar'
        if 0 < self.timer < 0.5:
            return 'preparar'
        return 'quieto'

    def hurt(self, damage, direction):
        if self.kneeling:
            return False
        self.hp -= damage
        self.flash = 0.15
        if self.hp <= 0:
            self.kneeling = True      # no muere: espera la decisión del jugador
            self.set_state('kneel')
        else:
            self.on_hurt(damage, direction)
        return False

    def decide(self, fate):
        self.fate = fate
        self.alive = False

    def on_hurt(self, damage, direction):
        self.set_state('hurt', 0.3)

    def update(self, dt, player, world):
        super().update(dt, player, world)
        self.spirit_view = world.spirit.active
        if self.kneeling or world.spirit.active:     # vencida, o vista sana desde el mundo de los muertos
            return
        dx = player.x - self.x
        self.face = 1 if dx > 0 else -1
        if self.state == 'hurt':
            if self.timer <= 0:
                self.set_state('idle', 1.0)
        elif self.timer <= 0 and abs(dx) < 320:
            self.set_state('idle', 2.9)
            self.fired = 0.35
            self.shots = getattr(self, 'shots', 0) + 1
            if self.shots % 2 == 0 and abs(self.y - player.y) < 30:
                world.bullets.shoot_high(self.x + self.face * 9, self.face)   # poder alto: agáchate
                world.texts.add('¡agáchate!', self.x, self.y - 40, CARMINE_LIGHT, 1.0, 8)
            else:
                world.bullets.throw(self.x + self.face * 7, self.y - 22, player.x, player.y - 12)
            world.sounds.play('throw')

    def wants_to_talk(self):
        return None if self.kneeling else super().wants_to_talk()

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, self.y)
        self.fired -= 1 / 60
        if self.sprites.available():          # dibujo final (sprites); si faltan, se usa el provisional de abajo
            hover = 0 if (self.kneeling or self.spirit_view) else int(math.sin(t * 2 + self.uid) * 2) - 3
            tint = (90, 90, 90) if self.flash > 0 else None
            self.sprites.draw(surface, self.pose(), sx, sy + hover, self.face, tint=tint)
            return
        if self.kneeling:             # de rodillas, temblando, con el veneno saliendo
            stela = pygame.Rect(sx - 8, sy - 20, 16, 20)
            pygame.draw.rect(surface, STONE, stela)
            pygame.draw.rect(surface, STONE_DARK, stela, 1)
            for k in (-4, 2):
                pygame.draw.rect(surface, CARMINE if int(t * 3) % 2 else INK, (sx + k, sy - 15, 3, 2))
            for i in range(3):
                y = sy - 22 - ((t * 20 + i * 7) % 18)
                surface.set_at((sx - 3 + i * 3, int(y)), CARMINE)
            return
        hover = int(math.sin(t * 2 + self.uid) * 2) - 3
        if self.spirit_view:          # sana: piedra limpia y ojos dorados
            stela = pygame.Rect(sx - 8, sy - 30 + hover, 16, 27)
            pygame.draw.rect(surface, BONE, stela)
            pygame.draw.rect(surface, STONE_DARK, stela, 1)
            for k in (-4, 2):
                pygame.draw.rect(surface, (230, 180, 70), (sx + k, sy - 21 + hover, 3, 2))
            return
        col = BONE if self.flash > 0 else STONE
        stela = pygame.Rect(sx - 8, sy - 30 + hover, 16, 27)
        pygame.draw.rect(surface, col, stela)
        pygame.draw.rect(surface, STONE_DARK, stela, 1)
        # rostro tallado, estilo estela de Chavín
        pygame.draw.rect(surface, INK, (sx - 5, sy - 25 + hover, 10, 1))
        pygame.draw.rect(surface, INK, (sx - 5, sy - 15 + hover, 10, 1))
        for k in (-4, 2):
            pygame.draw.rect(surface, CARMINE_LIGHT if self.timer < 0.4 else CARMINE, (sx + k, sy - 21 + hover, 3, 2))
        for k in range(-5, 6, 2):
            surface.set_at((sx + k, sy - 11 + hover), BONE)
        pygame.draw.line(surface, CARMINE, (sx - 8, sy - 2 + hover), (sx + 8, sy - 2 + hover), 1)
