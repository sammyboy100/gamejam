"""Luchador del modo Versus: Inkarry, Rumiñahui o Quisquis, manejado por una persona.

Es más simple que el Inkarry de la historia: caminar, saltar, golpe básico y una técnica propia.
Rumiñahui y Quisquis todavía no tienen todas sus animaciones: usan 'quieto', 'preparar' y 'atacar'
(cuando estén sus hojas completas, basta con agregar las poses a su .json)."""
import math
import pygame
from spriteSheet import SpriteSheet
from config import GROUND, LOW_W

GRAVITY = 900
MAX_HP = 100

# alcance y daño de cada uno: Inkarry es rápido, Quisquis pega fuerte y lento, Rumiñahui pelea a distancia
FIGHTERS = {
    'inkarry': {'name': 'Inkarry', 'speed': 120, 'jump': 300, 'reach': 52, 'damage': 8, 'windup': 0.10,
                'recover': 0.22, 'special': 'embestida', 'special_cd': 2.6,
                'desc': 'Látigo rápido y largo. Técnica: embestida que atraviesa.'},
    'rumi': {'name': 'Rumiñahui', 'speed': 105, 'jump': 280, 'reach': 36, 'damage': 9, 'windup': 0.14,
             'recover': 0.26, 'special': 'honda', 'special_cd': 1.6,
             'desc': 'Pelea de lejos. Técnica: piedra con la honda.'},
    'quisquis': {'name': 'Quisquis', 'speed': 90, 'jump': 260, 'reach': 42, 'damage': 13, 'windup': 0.28,
                 'recover': 0.34, 'special': 'temblor', 'special_cd': 3.6,
                 'desc': 'Maza pesada y lenta. Técnica: golpe al suelo que aturde.'},
}
ORDER = ['inkarry', 'rumi', 'quisquis']


class Stone:
    """Piedra de la honda de Rumiñahui."""
    def __init__(self, x, y, face, owner):
        self.x, self.y, self.vx, self.vy = x, y, 260 * face, -60
        self.owner = owner
        self.alive = True

    def update(self, dt):
        self.vy += 300 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.y > GROUND or self.x < -10 or self.x > LOW_W + 10:
            self.alive = False

    def rect(self):
        return pygame.Rect(int(self.x) - 3, int(self.y) - 3, 6, 6)

    def draw(self, surface):
        pygame.draw.circle(surface, (40, 34, 30), (int(self.x), int(self.y)), 3)
        pygame.draw.circle(surface, (150, 140, 120), (int(self.x) - 1, int(self.y) - 1), 1)


class Fighter:
    def __init__(self, kind, x, face, controls, color):
        self.kind = kind
        self.stats = FIGHTERS[kind]
        self.sheet = SpriteSheet(kind)
        self.start = (x, face)
        self.controls = controls          # {'left','right','jump','attack','special'}: listas de teclas
        self.color = color                # color de su barra y su nombre
        self.wins = 0
        self.reset()

    def reset(self):
        self.x, self.face = self.start
        self.y, self.vy = GROUND, 0.0
        self.vx = 0.0
        self.hp = MAX_HP
        self.state, self.state_t = 'idle', 0.0
        self.special_cd = 0.0
        self.hit_done = False
        self.flash = 0.0
        self.stun = 0.0
        self.t = 0.0

    # --------------------------------------------------------------- estado
    @property
    def alive(self):
        return self.hp > 0

    @property
    def on_ground(self):
        return self.y >= GROUND

    def rect(self):
        return pygame.Rect(int(self.x) - 9, int(self.y) - 50, 18, 50)

    def pressed(self, keys, action):
        return any(keys[k] for k in self.controls[action])

    def press(self, key):
        """Teclas de un solo toque (saltar, golpe, técnica)."""
        if not self.alive or self.stun > 0 or self.state in ('attack', 'special', 'hurt'):
            return None
        if key in self.controls['jump'] and self.on_ground:
            self.vy = -self.stats['jump']
            return 'jump'
        if key in self.controls['attack']:
            self._set('attack')
            return 'attack'
        if key in self.controls['special'] and self.special_cd <= 0:
            self._set('special')
            self.special_cd = self.stats['special_cd']
            return 'special'
        return None

    def _set(self, state):
        self.state, self.state_t, self.hit_done = state, 0.0, False

    def attack_box(self):
        """Zona que golpea en el instante activo del ataque (o None)."""
        s = self.stats
        if self.state == 'attack' and s['windup'] <= self.state_t < s['windup'] + 0.1 and not self.hit_done:
            reach = s['reach']
            x0 = self.x if self.face > 0 else self.x - reach
            return pygame.Rect(int(x0), int(self.y) - 42, reach, 30), s['damage'], 120
        if self.state == 'special' and not self.hit_done:
            kind = s['special']
            if kind == 'embestida' and 0.05 <= self.state_t < 0.3:
                return pygame.Rect(int(self.x) - 14, int(self.y) - 44, 28, 40), 10, 180
            if kind == 'temblor' and 0.3 <= self.state_t < 0.4 and self.on_ground:
                return pygame.Rect(int(self.x) - 60, int(self.y) - 14, 120, 16), 9, 60
        return None

    def take_hit(self, damage, from_x, push):
        if not self.alive:
            return
        self.hp = max(0, self.hp - damage)
        self.flash = 0.18
        self.vx = (1 if self.x > from_x else -1) * push
        self._set('hurt')
        self.state_t = 0.0

    # --------------------------------------------------------------- update
    def update(self, dt, keys, other):
        self.t += dt
        self.state_t += dt
        self.special_cd = max(0.0, self.special_cd - dt)
        self.flash = max(0.0, self.flash - dt)
        self.stun = max(0.0, self.stun - dt)
        s = self.stats
        walk = 0
        if self.alive and self.stun <= 0 and self.state in ('idle', 'walk'):
            walk = (1 if self.pressed(keys, 'right') else 0) - (1 if self.pressed(keys, 'left') else 0)
            if other is not None:
                self.face = 1 if other.x > self.x else -1      # siempre mirándose, como en un juego de pelea
            self.state = 'walk' if walk else 'idle'
        if self.state == 'attack' and self.state_t > s['windup'] + s['recover']:
            self._set('idle')
        elif self.state == 'special':
            if s['special'] == 'embestida':
                walk = 0
                self.vx = self.face * 300 if self.state_t < 0.3 else 0
            if self.state_t > {'embestida': 0.45, 'honda': 0.4, 'temblor': 0.7}[s['special']]:
                self._set('idle')
        elif self.state == 'hurt' and self.state_t > 0.28:
            self._set('idle' if self.alive else 'dead')
        if self.state not in ('special', 'hurt'):
            self.vx = walk * s['speed']
        elif self.state == 'hurt':
            self.vx *= 0.88
        self.x = max(14, min(LOW_W - 14, self.x + self.vx * dt))
        self.vy += GRAVITY * dt
        self.y = min(GROUND, self.y + self.vy * dt)
        if self.y >= GROUND:
            self.vy = 0.0

    # --------------------------------------------------------------- dibujo
    def pose(self):
        has = self.sheet.has
        if not self.alive:
            return 'muerte' if has('muerte') else 'quieto'
        if self.state == 'hurt' and has('herido'):
            return 'herido'
        if self.state in ('attack', 'special'):
            if self.kind == 'inkarry':
                if self.state == 'special':
                    return 'esquiva'
                i = min(2, int(self.state_t / 0.08))
                return ('ataque1', 'ataque2', 'ataque3')[i]
            return 'preparar' if self.state_t < self.stats['windup'] else 'atacar'
        if not self.on_ground and has('salto'):
            return 'salto' if self.vy < 0 else 'caida'
        if self.state == 'walk' and has('correr1'):
            return ('correr1', 'correr2', 'correr3', 'correr4')[int(self.t * 10) % 4]
        return 'quieto'

    def draw(self, surface):
        if not self.sheet.available():
            pygame.draw.rect(surface, self.color, self.rect())
            return
        bob = 0
        if self.kind != 'inkarry' and self.state == 'walk':        # sin animación de caminar todavía: un vaivén
            bob = int(abs(math.sin(self.t * 10)) * 2)
        img, pos = self.sheet.placed(self.pose(), self.x, self.y - bob, self.face)
        if self.flash > 0:
            img = img.copy()
            img.fill((255, 90, 70, 0), special_flags=pygame.BLEND_RGBA_ADD)
        elif not self.alive:
            img = img.copy()
            img.fill((120, 110, 110, 255), special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(img, pos)
