"""Soldado español: base de la IA de los enemigos.

Máquina de estados:
  patrullar → (te ve) alerta "!" → perseguir → esperar turno ⇄ preparar → atacar → recuperarse
                                     ↘ buscar "?" (te perdió de vista) → volver a patrullar
  Con poca vida: retroceder y pedir ayuda.
Cada tipo de soldado (alabardero, arcabucero, rodelero) hereda de esta clase y cambia su ataque."""
import math
import random
import pygame
import fonts
from enemy import Enemy
from spriteSheet import SpriteSheet
from config import GROUND, BONE, CARMINE, CARMINE_LIGHT, GOLD, INK, OCHRE, STONE, STONE_DARK

STEEL = (120, 124, 132)
STEEL_DARK = (70, 72, 80)
SASH = (150, 24, 34)
CLOTH = (88, 60, 44)


class Soldier(Enemy):
    max_hp = 4
    w, h = 16, 46
    damage = 1
    name = 'soldado'
    sight = 210              # distancia a la que te ve
    hearing = 70             # aunque le des la espalda, te oye si estás cerca
    speed = 52
    reach = 30               # distancia para empezar a atacar
    wait_distance = 88       # dónde espera su turno
    windup_time = 0.55
    attack_time = 0.18
    recover_time = 0.65
    token_kind = 'melee'
    shouts_alert = ['¡Allí!', '¡Un indio!', '¡Por el rey!']
    shouts_help = ['¡Ayuda!', '¡A mí!']
    whispers = ['¿Oís eso?', 'Maldito frío…', 'Ni un alma…']
    sprite_name = 'soldado'
    sprite_scale = 1.0

    def __init__(self, x, y=GROUND, corroido=False):
        super().__init__(x, y)
        self.corroido = corroido      # la armadura fundida con la carne: solo se le hiere en el Ukhu Pacha
        if corroido:
            self.max_hp = self.hp = self.max_hp + 2
        self.spirit_view = False
        if corroido and getattr(self, 'cursed_sprite', None):
            self.sprite_name = self.cursed_sprite      # el pacto los volvió monstruos
        if SpriteSheet(self.sprite_name).available():
            self.w, self.h = getattr(self, 'sprite_box', (18, 50))
        self.home_x = float(x)
        self.patrol_dir = random.choice((-1, 1))
        self.face = self.patrol_dir
        self.token = None
        self.aware = False
        self.last_seen_x = x
        self.lost_time = 0.0
        self.retreated = False
        self.mark = None              # '!' o '?' sobre la cabeza
        self.mark_t = 0.0
        self.set_state('patrol')
        self.sprites = SpriteSheet(self.sprite_name)

    # ------------------------------------------------------------------ percepción
    def can_see(self, player):
        if not player.alive:
            return False
        dx = player.x - self.x
        if abs(player.y - self.y) > 70:
            return False
        if abs(dx) <= self.hearing:
            return True
        facing = (dx > 0) == (self.face > 0)
        return facing and abs(dx) <= self.sight

    def alert(self, world, shout=True, delay=0.0):
        if self.aware or not self.alive:
            return
        self.aware = True
        self.set_state('alert', 0.45 + delay)
        self.show_mark('!')
        if shout:
            world.texts.add(random.choice(self.shouts_alert), self.x, self.y - self.h - 8, CARMINE_LIGHT, 1.4, 8)
            world.alert_nearby(self, 190)        # avisa a los compañeros

    def show_mark(self, mark, time=1.0):
        self.mark, self.mark_t = mark, time

    # ------------------------------------------------------------------ cosas que cambia cada tipo
    def in_attack_range(self, dx):
        return abs(dx) <= self.reach

    def start_attack(self, world, player):
        self.set_state('attack', self.attack_time)
        self.vx = self.face * 170

    def attack_box(self):
        if self.state != 'attack':
            return None
        x = self.x if self.face > 0 else self.x - self.reach - 8
        return pygame.Rect(int(x), int(self.y - 34), self.reach + 8, 22)

    def blocks(self, player):
        return False

    # ------------------------------------------------------------------ cerebro
    def update(self, dt, player, world):
        super().update(dt, player, world)
        self.spirit_view = world.spirit.active
        self.shield_broken = max(0.0, getattr(self, 'shield_broken', 0.0) - dt)
        self.mark_t -= dt
        if self.mark_t <= 0:
            self.mark = None
        dx = player.x - self.x
        adx, toward = abs(dx), (1 if dx > 0 else -1)
        sees = self.can_see(player)
        if sees:
            self.last_seen_x = player.x
            self.lost_time = 0.0
        else:
            self.lost_time += dt
        s = self.state

        if s == 'hurt':
            self.vx *= 0.88
            if self.timer <= 0:
                if not self.aware:
                    self.alert(world)
                elif self.hp <= 1 and not self.retreated and self.max_hp >= 3:
                    self._retreat(world)
                else:
                    self.set_state('chase')
        elif s == 'stagger':        # aturdido por un parry: es la ocasión de ejecutarlo
            self.vx *= 0.85
            self.face = toward
            if self.timer <= 0:
                world.director.release(self)
                self.set_state('chase')
        elif s == 'patrol':
            self.vx = self.patrol_dir * 22
            self.face = self.patrol_dir
            if abs(self.x - self.home_x) > 70 and (self.x - self.home_x) * self.patrol_dir > 0:
                self.patrol_dir *= -1
            if sees:
                self.alert(world)
        elif s == 'alert':
            self.vx = 0
            self.face = toward
            if self.timer <= 0:
                self.set_state('chase')
        elif s == 'chase':
            self.face = toward
            if self.lost_time > 2.0:
                self.set_state('search', 4.0)
                self.show_mark('?', 1.5)
            elif self.in_attack_range(dx) and abs(player.y - self.y) < 30:
                if world.director.request(self, self.token_kind):
                    self._windup(world, player)
                else:
                    self.set_state('wait', random.uniform(0.6, 1.2))
            else:
                self.vx = toward * self.speed
        elif s == 'wait':           # esperar turno: rodear a distancia
            self.face = toward
            target = player.x - toward * self.wait_distance
            gap = target - self.x
            self.vx = max(-35, min(35, gap * 2)) + math.sin(world.t * 2 + self.uid * 9) * 12
            if self.timer <= 0:
                if world.director.request(self, self.token_kind) and adx < self.wait_distance + 30:
                    self.set_state('chase')
                else:
                    self.set_state('wait', random.uniform(0.5, 1.0))
        elif s == 'windup':
            self.vx = 0
            self.face = toward
            if player.dash > 0:      # si estás esquivando, espera a que termines
                self.timer = max(self.timer, 0.15)
            if self.timer <= 0:
                self.start_attack(world, player)
        elif s.startswith('attack'):
            self.vx *= 0.85
            if self.timer <= 0:
                self.set_state('recover', self.recover_time)
        elif s == 'recover':
            self.vx *= 0.8
            if self.timer <= 0:
                world.director.release(self)
                self.set_state('chase')
        elif s == 'retreat':
            self.vx = -toward * 70
            self.face = toward
            if self.timer <= 0:
                self.set_state('chase')
        elif s == 'search':          # va a donde te vio por última vez
            if sees:
                self.set_state('alert', 0.25)
                self.show_mark('!')
            else:
                gap = self.last_seen_x - self.x
                if abs(gap) > 8:
                    self.vx = (1 if gap > 0 else -1) * 30
                    self.face = 1 if gap > 0 else -1
                else:
                    self.vx = 0
                    if int(world.t * 1.5) % 2:
                        self.face *= -1 if random.random() < 0.05 else 1
                if self.timer <= 0:
                    self.aware = False
                    self.home_x = self.x
                    self.set_state('patrol')
        if self.token and self.state in ('patrol', 'alert', 'search', 'retreat', 'hurt', 'stagger'):
            world.director.release(self)       # sin turno mientras no está peleando
        self.physics(dt, world.platforms, world.width)

    def _windup(self, world, player):
        self.set_state('windup', self.windup_time)
        self.vx = 0

    def _retreat(self, world):
        self.retreated = True
        world.director.release(self)
        self.set_state('retreat', 1.6)
        world.texts.add(random.choice(self.shouts_help), self.x, self.y - self.h - 8, GOLD, 1.4, 8)
        world.alert_nearby(self, 320, force=True)

    def wants_to_talk(self):
        # solo murmuran mientras patrullan; peleando gritan órdenes
        return super().wants_to_talk() if not self.aware else None

    def stagger(self, world, duration=1.9):
        """Un parry lo deja aturdido y con la guardia abierta."""
        world.director.release(self)
        self.aware = True
        self.attack_landed = True
        self.vx = -self.face * 70
        self.set_state('stagger', duration)
        world.texts.add('¡aturdido!', self.x, self.y - self.h - 8, GOLD, 1.0, 9)

    def executable(self, world):
        """¿Se le puede aplicar una penitencia? Aturdido, o malherido y sin poder pelear."""
        if not self.alive:
            return False
        if self.corroido and not world.spirit.active:
            return False
        if self.state == 'stagger':
            return True
        return self.hp <= max(1, self.max_hp // 3) and self.state in ('hurt', 'retreat', 'recover')

    def on_hurt(self, damage, direction):
        if self.state == 'stagger':          # aturdido: sigue aturdido aunque lo golpees
            self.vx = direction * 40
            return
        self.vx = direction * (150 if damage > 1 else 90)
        self.vy = -60
        self.set_state('hurt', 0.3)

    # ------------------------------------------------------------------ dibujo
    def pose(self):
        s = self.state
        if s in ('hurt', 'stagger'):
            return 'herido'
        if s in ('windup', 'aim', 'guard'):
            return 'preparar'
        if s.startswith('attack'):
            return 'atacar'
        if abs(self.vx) > 8:
            return 'caminar1' if int(self.x / 14) % 2 else 'caminar2'
        return 'quieto'

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, self.y)
        if self.sprites.available():
            tint = (90, 90, 90) if self.flash > 0 else None
            if self.spirit_view:       # en el mundo de los muertos se ve lo que el pacto hizo de ellos
                tint = (120, 110, 90)
            elif self.corroido:
                tint = (60, 40, 0)
            self.sprites.draw(surface, self.pose(), sx, sy, self.face, tint=tint, scale=self.sprite_scale)
            if self.corroido and not self.spirit_view:    # cristales de oro maldito brotando
                for i, (ox, oy) in enumerate(((-5, -38), (4, -30), (-2, -22))):
                    k = 2 + (int(t * 3 + i) % 2)
                    pygame.draw.polygon(surface, GOLD, [(sx + ox, sy + oy - k), (sx + ox + 2, sy + oy), (sx + ox - 2, sy + oy)])
        else:
            self.draw_body(surface, sx, sy, t)
            self.draw_weapon(surface, sx, sy, t)
        if self.mark:
            color = CARMINE_LIGHT if self.mark == '!' else GOLD
            bob = int(math.sin(t * 8) * 1)
            fonts.text(surface, self.mark, color, 18, (sx, sy - self.h - 6 + bob), 'midbottom')
        if self.state == 'windup' and int(t * 12) % 2:      # brillo antes del golpe: ¡esquiva!
            pygame.draw.circle(surface, CARMINE_LIGHT, (sx + self.face * 4, sy - 38), 2)

    def draw_body(self, surface, sx, sy, t):
        """Dibujo provisional hasta que lleguen los sprites: morrión, peto, faja roja y gregüescos."""
        f = self.face
        flash = self.flash > 0
        walk = math.sin(self.x / 5) * 3 if abs(self.vx) > 8 else 0
        lean = 3 if self.state.startswith('attack') else (-2 if self.state == 'windup' else 0)
        pygame.draw.line(surface, INK, (sx - 3, sy - 14), (sx - 3 + walk, sy), 3)
        pygame.draw.line(surface, INK, (sx + 3, sy - 14), (sx + 3 - walk, sy), 3)
        pygame.draw.ellipse(surface, OCHRE if not flash else BONE, (sx - 7, sy - 22, 14, 10))       # gregüescos
        for k in (-4, 0, 4):
            pygame.draw.line(surface, SASH, (sx + k, sy - 21), (sx + k, sy - 13), 1)
        body = pygame.Rect(sx - 7 + lean * f, sy - 37, 14, 16)
        pygame.draw.rect(surface, STEEL if not flash else BONE, body, border_radius=3)              # peto
        pygame.draw.line(surface, STEEL_DARK, (body.centerx, body.top + 2), (body.centerx, body.bottom - 2), 1)
        pygame.draw.rect(surface, SASH, (body.x, body.bottom - 4, 14, 3))                          # faja
        hx, hy = sx + lean * f + f, sy - 42
        pygame.draw.rect(surface, (40, 30, 30), (hx - 4, hy - 1, 8, 7))                            # rostro en sombra
        surface.set_at((hx + f * 2, hy + 2), CARMINE_LIGHT if self.aware else BONE)
        pygame.draw.ellipse(surface, STEEL if not flash else BONE, (hx - 8, hy - 6, 16, 7))        # morrión
        pygame.draw.line(surface, STEEL_DARK, (hx - 3, hy - 9), (hx + 3, hy - 9), 2)               # cresta
        pygame.draw.line(surface, STEEL, (hx, hy - 10), (hx, hy - 5), 2)

    def draw_weapon(self, surface, sx, sy, t):
        pass
