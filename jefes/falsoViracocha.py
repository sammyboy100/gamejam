"""Jefe final: EL FALSO VIRACOCHA, el rumor hecho dios. Tiene tres nudos-cabeza (三):
cada uno es una voz. Flota fuera de alcance, llueve rumores, llama chasquis y baja a golpear:
ahí sus nudos se pueden cortar."""
import math
import random
import pygame
from enemy import Enemy
from spriteSheet import SpriteSheet
from headlessSheet import HeadlessSheet, head_box, head_pixels, FALL_ORDER
from fallenHead import FallenHead
import fonts
from config import sprite_path
from config import GROUND, BONE, CARMINE, CARMINE_LIGHT, GOLD, INK, OCHRE, STONE_DARK, NIGHT2

HEAD_HP = 6
HIGH_Y = 120
LOW_Y = 214


class FalsoViracocha(Enemy):
    max_hp = HEAD_HP * 3
    w, h = 40, 60
    name = 'EL FALSO VIRACOCHA'
    whispers = ['soy el que volvió', 'arrodíllense', 'vine del mar']

    def __init__(self, x):
        super().__init__(x, HIGH_Y)
        self.heads = [HEAD_HP, HEAD_HP, HEAD_HP]
        self.home_x = x
        self.set_state('intro', 3.2)
        self.cycle = 0
        self.attack_landed = False
        self.rain_left = 0
        self.sprites = SpriteSheet('falsoviracocha')

    # la cabeza vulnerable es la primera viva
    def active_head(self):
        for i, hp in enumerate(self.heads):
            if hp > 0:
                return i
        return None

    def head_pos(self, i, t=0.0):
        spread = (i - 1) * 16
        return self.x + spread, self.y - 44 + abs(i - 1) * 6 + math.sin(t * 2 + i) * 1.5

    def rect(self):
        i = self.active_head()
        if i is None:
            return pygame.Rect(-999, -999, 1, 1)
        hx, hy = self.head_pos(i)
        return pygame.Rect(int(hx - 9), int(hy - 9), 18, 18)

    def body_rect(self):
        return pygame.Rect(int(self.x - 20), int(self.y - 50), 40, 50)

    def phase(self):
        return 3 - sum(1 for hp in self.heads if hp > 0)   # 0,1,2

    def on_hurt(self, damage, direction):
        self.hp += damage                     # el daño real va a la cabeza
        i = self.active_head()
        if i is None:
            return
        self.heads[i] -= damage
        if self.heads[i] <= 0:
            self.heads[i] = 0
            self.just_lost_head = True
            self._drop_head(i)
            self.set_state('rise', 1.4)
        self.hp = sum(self.heads)
        if self.hp <= 0:
            self.hp = 0

    def _drop_head(self, i):
        """Cada tercio de vida que pierde, se le cae una cabeza: sale girando y se hace polvo."""
        world = getattr(self, 'world', None)
        if world is None or not self.sprites.available():
            return
        slot = FALL_ORDER[i]
        pose = self.pose()
        try:
            raw = pygame.image.load(sprite_path(self.sprites.meta[pose]['file'])).convert_alpha()
        except (pygame.error, KeyError):
            return
        box = head_box(pose, slot, raw)
        if box is None:
            return
        head = SpriteSheet._outlined(head_pixels(raw, pose, slot))
        if self.face < 0:
            head = pygame.transform.flip(head, True, False)
        img, (left, top) = self.sprites.placed(pose, self.x, self.y + 8, self.face)
        cx = box.centerx + 1
        if self.face < 0:
            cx = img.get_width() - cx
        world.fx.append(FallenHead(head, left + cx, top + box.centery + 1, -self.face))
        world.particles.burst(left + cx, top + box.bottom, (110, 14, 22), 12, 90)
        lost = [FALL_ORDER[k] for k in range(3) if self.heads[k] <= 0]
        self.sprites = HeadlessSheet('falsoviracocha', lost)

    def update(self, dt, player, world):
        self.world = world
        self.timer -= dt
        self.flash -= dt
        if self.state not in ('attack_slam', 'grounded'):
            self.face = 1 if player.x > self.x else -1
        self.talk -= dt
        if getattr(self, 'just_lost_head', False):      # una de las tres bocas calla
            self.just_lost_head = False
            left = sum(1 for hp in self.heads if hp > 0)
            msg = 'una mentira se deshace' if left else 'la última mentira se deshace'
            world.texts.add(msg, self.x, self.y - 96, GOLD, 1.6, 10)
            world.camera.add_shake(0.3)
        s = self.state
        speed = 1 + 0.25 * self.phase()
        if s == 'intro':
            if self.timer <= 0:
                self.set_state('hover', 1.5)
        elif s == 'hover':
            self.x += (player.x - self.x) * min(1, dt * 0.8)
            self.y += (HIGH_Y - self.y) * min(1, dt * 3)
            if self.timer <= 0:
                self.cycle += 1
                choice = self.cycle % 3
                if choice == 1:
                    self.set_state('rain', 0.4)
                    self.rain_left = 3 + self.phase() * 2
                elif choice == 2 and sum(1 for e in world.enemies if type(e).__name__ == "Chasqui" and e.alive) < 4:
                    self.set_state('summon', 1.0)
                    world.sounds.play('pututu')
                else:
                    self.set_state('aim', 0.9 / speed)
                    world.sounds.play('tinya')
        elif s == 'rain':
            if self.timer <= 0:
                if self.rain_left > 0:
                    self.rain_left -= 1
                    tx = player.x + random.uniform(-70, 70)
                    world.bullets.throw(self.x, self.y - 30, tx, GROUND - 4, flight=0.9)
                    world.sounds.play('throw')
                    self.set_state('rain', 0.35 / speed)
                else:
                    self.set_state('hover', 1.2 / speed)
                    for side in (-1, 1):            # dos poderes altos desde los costados
                        world.bullets.shoot_high(player.x - side * 240, side, 150)
        elif s == 'summon':
            if self.timer <= 0:
                for side in (-1, 1):
                    x = max(40, min(world.width - 40, player.x + side * 150))
                    from chasqui import Chasqui
                    runner = Chasqui(x)          # llama chasquis: los que repiten su rumor
                    world.enemies.append(runner)
                    world.particles.burst(x, GROUND - 20, GOLD, 10, 90)
                self.set_state('hover', 1.6)
        elif s == 'aim':          # se marca dónde caerá
            self.x += (player.x - self.x) * min(1, dt * 3)
            if self.timer <= 0:
                self.set_state('attack_slam')
                self.attack_landed = False
        elif s == 'attack_slam':
            self.y += 420 * dt
            if self.y >= LOW_Y:
                self.y = LOW_Y
                world.camera.add_shake(0.4)
                world.particles.burst(self.x, GROUND, INK, 18, 140)
                world.particles.burst(self.x, GROUND, GOLD, 8, 100)
                world.sounds.play('hit')
                self.set_state('grounded', 2.4 - 0.4 * self.phase())
        elif s == 'grounded':     # vulnerable
            if self.timer <= 0:
                self.set_state('rise', 0.8)
        elif s == 'rise':
            self.y += (HIGH_Y - self.y) * min(1, dt * 3)
            if self.timer <= 0:
                self.set_state('hover', 1.2)
        elif s != 'intro' and self.timer <= 0:           # cualquier otro estado (p. ej. un aturdido): vuelve a flotar
            self.set_state('rise', 0.8)
        self.x = max(40, min(world.width - 40, self.x))

    def attack_box(self):
        if self.state == 'attack_slam':
            return self.body_rect()
        return None

    def vulnerable(self):
        return self.state in ('grounded',)

    def hurt(self, damage, direction):
        if not self.vulnerable():
            self.flash = 0.05
            return False
        self.flash = 0.15
        self.on_hurt(damage, direction)
        if self.hp <= 0:
            self.alive = False
        return not self.alive

    def pose(self):
        s = self.state
        if not self.alive:
            return 'muerte'
        if s == 'rain':
            return 'lluvia'
        if s == 'summon':
            return 'invocar'
        if s == 'aim':
            return 'apuntar'
        if s == 'attack_slam':
            return 'golpe_suelo'
        if s == 'grounded':
            return 'en_tierra'
        return 'flotando'

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, self.y)
        if self.state == 'aim':           # sombra de dónde caerá
            gx, gy = camera.to_screen(self.x, GROUND)
            pygame.draw.ellipse(surface, CARMINE, (gx - 22, gy - 3, 44, 6), 1)
        if self.sprites.available():
            pose = self.pose()
            bob = 0 if pose in ('golpe_suelo', 'en_tierra') else int(math.sin(t * 2) * 2)
            tint = (90, 90, 90) if self.flash > 0 else None
            if self.vulnerable():                # caído: aura roja que late, ahora se le puede cortar
                from tambo import soft_glow
                pulse = 0.6 + 0.4 * math.sin(t * 10)
                soft_glow(surface, int(sx), int(sy - 30), 46, 52, (200, 30, 40), pulse)
            self.sprites.draw(surface, pose, sx, sy + 8 + bob, 1 if self.face > 0 else -1, tint=tint)
            if self.vulnerable() and int(t * 4) % 2:
                fonts.text(surface, '¡ahora!', CARMINE_LIGHT, 10, (sx, sy - 66), 'midbottom')
            return
        # halo dorado falso: un sol hecho de rayos rotos
        for k in range(12):
            a = k * math.tau / 12 + t * 0.3
            r1, r2 = 30, 40 + (k % 2) * 8
            pygame.draw.line(surface, GOLD if k % 3 else OCHRE,
                             (sx + math.cos(a) * r1, sy - 40 + math.sin(a) * r1),
                             (sx + math.cos(a) * r2, sy - 40 + math.sin(a) * r2), 1)
        # túnica de cuerdas: un quipu gigante y deshilachado
        body = BONE if self.flash > 0 else NIGHT2
        pygame.draw.polygon(surface, body, [(sx - 14, sy - 46), (sx + 14, sy - 46), (sx + 22, sy), (sx - 22, sy)])
        for i in range(-20, 21, 5):
            sway = int(math.sin(t * 3 + i) * 2)
            pygame.draw.line(surface, OCHRE if i % 2 else STONE_DARK, (sx + i * 0.6, sy - 44), (sx + i + sway, sy + 8), 1)
            surface.set_at((int(sx + i * 0.8 + sway / 2), int(sy - 22)), CARMINE)
        self._draw_knots(surface, camera, t, big=True)

    def _draw_knots(self, surface, camera, t, big=False):
        """Los tres nudos-voz (三) que lo sostienen: hay que cortarlos cuando baja."""
        r = 9 if big else 5
        for i in range(3):
            hx, hy = camera.to_screen(*self.head_pos(i, t))
            if self.heads[i] <= 0:
                pygame.draw.circle(surface, STONE_DARK, (hx, hy), r - 2, 1)
                continue
            active = i == self.active_head()
            col = BONE if (self.flash > 0 and active) else GOLD
            pygame.draw.circle(surface, col, (hx, hy), r)
            pygame.draw.circle(surface, INK, (hx, hy), r, 1)
            eye = CARMINE_LIGHT if self.vulnerable() and active else CARMINE
            if big:
                pygame.draw.rect(surface, eye, (hx - 4, hy - 1, 3, 2))
                pygame.draw.rect(surface, eye, (hx + 2, hy - 1, 3, 2))
                pygame.draw.line(surface, INK, (hx - 3, hy + 4), (hx + 3, hy + 4), 1)
            else:
                pygame.draw.circle(surface, eye, (hx, hy), 2)
            if active and self.vulnerable():
                pygame.draw.circle(surface, CARMINE_LIGHT, (hx, hy), r + 3 + int(t * 8) % 3, 1)
