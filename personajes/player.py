"""El quipucamayoc: guardián de la verdad. Pelea con su quipu como látigo; su vida son los nudos."""
import math
import pygame
from config import (GROUND, GRAVITY, JUMP_SPEED, RUN_SPEED, TERRACOTTA, BONE, CARMINE, OCHRE, INK, STONE_DARK)
from collisionDetector import CollisionDetector
from spriteSheet import SpriteSheet

SPRITES = SpriteSheet('inkarry')
# contacto, paso, vuelo, contacto con la otra pierna, paso, vuelo
RUN_CYCLE = ('correr1', 'correr2', 'correr4', 'correr3', 'correr2', 'correr4')

COMBO_DAMAGE = {1: 1, 2: 1, 3: 2}
MAX_KNOTS = 100          # puntos de vida (el nombre viene de los nudos del quipu)
DAMAGE_PER_HIT = 12      # un golpe normal; los fuertes (daño 2) quitan 22
KALLPA_MAX = 100
STAMINA_MAX = 100        # aguante de la guardia
PARRY_WINDOW = 0.18      # si cubres justo antes del golpe, es parry
GUARD_SPEED = 0.35       # caminas despacio mientras te cubres
BLOCK_COST = {1: 25, 2: 45}


class Player:
    def __init__(self, x):
        self.x, self.y = float(x), float(GROUND)
        self.w, self.h = (16, 48) if SPRITES.available() else (12, 26)
        self.vx = self.vy = 0.0
        self.face = 1
        self.on_ground = True
        self.knots = MAX_KNOTS            # vida: nudos del quipu
        self.inv = 0.0                    # invulnerable tras un golpe
        self.hurt = 0.0
        self.knockdown = False
        self.crouch = 0.0               # tiempo agachado (0 = de pie)
        self.kallpa = 0.0               # fuerza sagrada (0 a 100): se llena golpeando
        self.special = 0.0              # tiempo que dura el golpe de Inti
        self.attack = 0.0                 # tiempo que le queda al latigazo
        self.combo = 0
        self.combo_window = 0.0
        self.hit_ids = set()
        self.dash = 0.0
        self.dash_end = 9.0               # cuánto hace que terminó la esquiva (para la embestida)
        self.lunge = 0.0                  # embestida: esquiva + latigazo
        self.slam = False                 # golpe de cóndor: cae en picada desde el aire
        self.slam_landed = False          # lo lee el mundo: la onda al tocar el suelo
        self.down_held = False
        self.dash_cd = 0.0
        from coca import COCA_MAX
        self.coca = COCA_MAX          # cargas de la chuspa de coca
        self.chew = 0.0               # mascando coca: no se mueve hasta terminar
        self.chew_done = False
        self.chew_after = 0.0         # pose final con el brillo verde
        self.ghosts = []              # copias que deja la esquiva: [x, y, pose, cara, vida]
        self.streak = None            # estela de luz: [x_inicio, y, x_fin, cara, tiempo_desde_que_terminó]
        self.coyote = 0.0
        self.jump_buffer = 0.0
        self.run_phase = 0.0
        self.alive = True
        self.guard = False                # cubierto con el quipu
        self.guard_time = 0.0             # cuánto lleva cubierto (para el parry)
        self.guard_cd = 0.0
        self.guard_flash = 0.0            # destello al bloquear
        self.stamina = float(STAMINA_MAX)
        self.block_result = None          # 'parry' | 'bloqueo' | 'rotura' (lo lee el mundo)
        self.execute = 0.0                # tiempo que le queda a la animación de ejecución

    # ---------- cajas ----------
    def height(self):
        """Agachado mide menos: los poderes altos le pasan por encima."""
        return int(self.h * 0.7) if self.crouch > 0 else self.h

    def rect(self):
        h = self.height()
        return pygame.Rect(int(self.x - self.w / 2), int(self.y - h), self.w, h)

    def attack_active(self):
        return self.lunge > 0 or self.slam or 0.06 < self.attack < 0.18

    def attack_box(self):
        if not self.attack_active():
            return None
        if self.lunge > 0:             # embestida: el golpe va pegado al cuerpo, delante
            x = self.x - 8 if self.face > 0 else self.x - 44
            return pygame.Rect(int(x), int(self.y - self.h), 52, self.h)
        if self.slam:                  # cayendo en picada: golpea lo que tiene debajo
            return pygame.Rect(int(self.x - 16), int(self.y - 20), 32, 26)
        reach = (70 if self.combo == 3 else 62) if SPRITES.available() else (50 if self.combo == 3 else 42)
        x = self.x if self.face > 0 else self.x - reach
        if self.crouch > 0:      # latigazo a ras del suelo
            return pygame.Rect(int(x), int(self.y - 22), reach, 22)
        top = self.y - (self.h + 4 if SPRITES.available() else 30)
        return pygame.Rect(int(x), int(top), reach, self.h)

    # ---------- acciones ----------
    def press_chew(self):
        """[H] mascar coca: gasta una carga y, si nadie lo interrumpe, recupera vida."""
        from coca import CHEW_TIME
        if (self.coca > 0 and self.chew <= 0 and self.alive and self.hurt <= 0 and self.execute <= 0
                and self.dash <= 0 and self.knots < MAX_KNOTS):
            self.coca -= 1
            self.chew = CHEW_TIME
            self.guard = False
            return True
        return False

    def press_jump(self):
        self.jump_buffer = 0.12

    def press_attack(self):
        """Latigazo normal, o un movimiento especial según lo que estés haciendo:
        esquivando (o recién) = embestida; en el aire con abajo = golpe de cóndor."""
        if not self.alive or self.guard or self.execute > 0 or self.lunge > 0 or self.slam:
            return None
        if self.dash > 0 or self.dash_end < 0.12:
            self.dash = 0.0
            self.lunge = 0.24
            self.combo, self.combo_window = 3, 0.0
            self.attack = 0.0
            self.hit_ids = set()
            self.inv = max(self.inv, 0.24)
            return 'embestida'
        if not self.on_ground and self.down_held:
            self.slam = True
            self.combo = 3
            self.vy = 120
            self.vx = 0
            self.hit_ids = set()
            return 'condor'
        if self.attack <= 0.05:
            self.combo = (self.combo % 3) + 1 if self.combo_window > 0 else 1
            self.attack = 0.26
            self.combo_window = 0.5
            self.hit_ids = set()
            if not self.on_ground:
                self.vy = min(self.vy, -30)
            return 'latigazo'
        return None

    def press_special(self):
        """Golpe de Inti: con la Kallpa llena, una onda de luz dorada barre a los enemigos de adelante."""
        if self.kallpa >= KALLPA_MAX and self.alive and self.special <= 0:
            self.kallpa = 0.0
            self.special = 0.5
            self.inv = max(self.inv, 0.6)
            return True
        return False

    def gain_kallpa(self, amount):
        import difficulty
        self.kallpa = min(KALLPA_MAX, self.kallpa + amount * difficulty.get('kallpa'))

    def press_dash(self):
        if self.dash_cd <= 0 and self.alive:
            self.dash, self.dash_cd = 0.3, 0.65
            self.streak = [self.x, self.y, self.x, self.face, 0.0]
            return True
        return False

    def guarding_against(self, from_x):
        return self.guard and self.alive and (from_x - self.x) * self.face > 0

    def _block(self, damage, from_x):
        """Un golpe de frente contra la guardia. Siempre devuelve False salvo rotura de guardia."""
        heavy = damage > 1
        away = -self.face * (150 if heavy else 90)
        self.guard_flash = 0.25
        if self.guard_time <= PARRY_WINDOW:        # parry: cubriste justo a tiempo
            self.block_result = 'parry'
            self.inv = max(self.inv, 0.35)
            self.stamina = min(STAMINA_MAX, self.stamina + 20)
            self.vx = away * 0.4
            return False
        cost = BLOCK_COST[2 if heavy else 1]
        if self.stamina >= cost:
            self.stamina -= cost
            self.block_result = 'bloqueo'
            self.inv = max(self.inv, 0.2)
            self.vx = away
            return False
        self.stamina = 0.0                         # la guardia se rompe: recibes la mitad y quedas aturdido
        self.block_result = 'rotura'
        self.guard = False
        self.guard_cd = 0.8
        self.knots = max(0, self.knots - (DAMAGE_PER_HIT if heavy else DAMAGE_PER_HIT // 2))
        self.inv, self.hurt = 0.8, 0.4
        self.vx, self.vy = away * 1.4, -110
        if self.knots == 0:
            self.alive = False
        return True

    def take_hit(self, damage, from_x):
        if self.inv > 0 or self.dash > 0 or not self.alive:
            return False
        self.chew = 0.0                   # el golpe interrumpe la coca: la carga se pierde
        self.chew_after = 0.0
        if self.guarding_against(from_x):
            return self._block(damage, from_x)
        import difficulty
        loss = (DAMAGE_PER_HIT if damage <= 1 else 22) * difficulty.get('damage')
        self.knots = max(0, self.knots - int(round(loss)))
        self.inv, self.hurt = 1.1, (0.45 if damage > 1 else 0.25)
        self.knockdown = damage > 1
        self.vx = (-1 if self.x < from_x else 1) * 160
        self.vy = -150
        if self.knots == 0:
            self.alive = False
        return True

    def take_friendly(self, amount, from_x):
        """Golpe de un aliado: duele la mitad y empuja menos."""
        if self.inv > 0 or self.dash > 0 or not self.alive:
            return False
        self.knots = max(0, self.knots - amount)
        self.inv, self.hurt = 0.7, 0.2
        self.vx = (-1 if self.x < from_x else 1) * 110
        self.vy = -110
        if self.knots == 0:
            self.alive = False
        return True

    def update(self, dt, keys, platforms, world_w):
        left = keys[pygame.K_a] or keys[pygame.K_LEFT]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        jump_held = keys[pygame.K_w] or keys[pygame.K_SPACE] or keys[pygame.K_UP]
        down = keys[pygame.K_s] or keys[pygame.K_DOWN]
        self.down_held = bool(down)
        guard_held = keys[pygame.K_o] or keys[pygame.K_v]
        can_guard = (self.on_ground and self.alive and self.dash <= 0 and self.hurt <= 0 and self.attack <= 0
                     and self.special <= 0 and self.execute <= 0)
        if guard_held and can_guard and (self.guard or self.guard_cd <= 0):
            self.guard_time = self.guard_time + dt if self.guard else 0.0
            self.guard = True
        else:
            if self.guard:
                self.guard_cd = 0.25
            self.guard = False
        self.stamina = min(STAMINA_MAX, self.stamina + (12 if self.guard else 30) * dt)
        if down and not self.guard and self.on_ground and self.dash <= 0 and self.hurt <= 0 and self.alive:
            self.crouch += dt
        else:
            self.crouch = 0.0
        self.jump_buffer -= dt
        self.coyote = 0.1 if self.on_ground else self.coyote - dt
        for name in ('inv', 'hurt', 'dash_cd', 'combo_window', 'guard_cd', 'guard_flash', 'execute'):
            setattr(self, name, getattr(self, name) - dt)
        if not self.alive:
            self.vx *= 0.9
        direction = (1 if right else 0) - (1 if left else 0)
        if self.chew_after > 0:
            self.chew_after -= dt
        if self.chew > 0:                      # mascando coca: quieto
            direction = 0
            self.chew -= dt
            if self.chew <= 0:
                from coca import CHEW_HEAL
                self.knots = min(MAX_KNOTS, self.knots + CHEW_HEAL)
                self.chew_done = True
                self.chew_after = 0.3
        if direction and self.attack <= 0 and self.alive and self.execute <= 0:
            self.face = direction
        for g in self.ghosts:
            g[4] -= dt
        self.ghosts = [g for g in self.ghosts if g[4] > 0]
        if self.streak:
            if self.dash > 0:
                self.streak[2] = self.x
            else:
                self.streak[4] += dt
                if self.streak[4] > 0.3:
                    self.streak = None
        if self.dash <= 0:
            self.dash_end += dt
        if self.lunge > 0:                     # embestida: sale disparado y frena al final
            self.lunge -= dt
            k = max(0.0, self.lunge / 0.24)
            self.vx, self.vy = self.face * (120 + 330 * k), 0
            if not self.ghosts or abs(self.ghosts[-1][0] - self.x) > 10:
                self.ghosts.append([self.x, self.y, 'ataque3', self.face, 0.3])
        elif self.dash > 0:
            self.dash -= dt
            if self.dash <= 0:
                self.dash_end = 0.0
            self.vx, self.vy = self.face * 310, 0
            if not self.ghosts or abs(self.ghosts[-1][0] - self.x) > 14:
                self.ghosts.append([self.x, self.y, self.pose(0), self.face, 0.3])
        elif self.hurt > 0 or not self.alive:
            self.vx *= 0.9
        else:
            speed = 0 if (self.crouch > 0 or self.execute > 0) else (45 if self.attack > 0 else RUN_SPEED * (GUARD_SPEED if self.guard else 1))
            self.vx += (direction * speed - self.vx) * min(1.0, dt * (16 if self.on_ground else 8))
        if self.jump_buffer > 0 and self.coyote > 0 and self.alive and self.crouch <= 0 and not self.guard and self.execute <= 0:
            self.vy, self.jump_buffer, self.coyote = JUMP_SPEED, 0, 0
            self.jumped = True
        if not jump_held and self.vy < -130:
            self.vy += 1300 * dt                    # salto variable: soltar = salto bajo
        if self.slam:                          # en picada: cae como piedra
            self.vx = 0
            self.vy = min(640, self.vy + GRAVITY * 2.2 * dt)
        elif self.dash <= 0 and self.lunge <= 0:
            self.vy = min(550, self.vy + GRAVITY * dt)
        prev = self.y
        self.x = max(10, min(world_w - 10, self.x + self.vx * dt))
        self.y += self.vy * dt
        CollisionDetector.land(self, prev, platforms, GROUND)
        if self.slam and self.on_ground:
            self.slam = False
            self.slam_landed = True
            self.attack = 0.18                 # se queda un instante clavado tras el golpe
        if self.on_ground and abs(self.vx) > 15:
            self.run_phase += dt * 12
        if self.attack > 0:
            self.attack -= dt
        if self.special > 0:
            self.special -= dt
            self.vx = 0

    # ---------- dibujo ----------
    def pose(self, t):
        """Qué dibujo toca según lo que está haciendo."""
        if not self.alive:
            return 'muerte'
        if self.hurt > 0:
            return 'derribado' if self.knockdown and SPRITES.has('derribado') else 'herido'
        if self.lunge > 0 or self.slam:
            return 'ataque3'
        if self.dash > 0:
            return 'esquiva'
        if self.chew > 0:                      # saca el kintu de la chuspa, lo masca y la coca brilla
            from coca import CHEW_TIME
            if SPRITES.has('masca1'):
                n = min(5, int((1 - self.chew / CHEW_TIME) * 5) + 1)
                return f'masca{n}'
            return 'agacharse' if SPRITES.has('agacharse') else 'quieto'
        if (self.chew_after > 0 and self.on_ground and abs(self.vx) < 1 and self.attack <= 0
                and SPRITES.has('masca6')):
            return 'masca6'
        if self.special > 0:
            return 'ataque3'
        if self.execute > 0:
            return 'ejecucion' if SPRITES.has('ejecucion') else 'ataque3'
        if self.guard:
            if SPRITES.has('guardia'):
                return 'guardia'
            return 'agacharse' if SPRITES.has('agacharse') else 'quieto'
        if self.crouch > 0 and SPRITES.has('agachado'):
            if self.attack > 0 and SPRITES.has('agachado_ataque'):
                return 'agachado_ataque'
            return 'agacharse' if self.crouch < 0.08 and SPRITES.has('agacharse') else 'agachado'
        if self.attack > 0:
            windup = (0.26 - self.attack) < 0.07
            if windup:
                return 'ataque1'
            return 'ataque3' if self.combo == 3 else 'ataque2'
        if not self.on_ground:
            return 'salto' if self.vy < 0 or not SPRITES.has('caida') else 'caida'
        if abs(self.vx) > 15:
            cycle = RUN_CYCLE if SPRITES.has('correr4') else ('correr1', 'correr2', 'correr3', 'correr2')
            return cycle[int(self.run_phase / 1.6) % len(cycle)]
        return 'quieto'

    def _draw_dash(self, surface, camera):
        """Esquiva al estilo Blasphemous: una estela de luz dorada que se afina hacia atrás
        y copias del cuerpo que se apagan en el camino."""
        if self.streak:
            x0, y, x1, f, after = self.streak
            k = max(0.0, 1 - after / 0.3)
            ax, ay = camera.to_screen(x0, y - 26)
            bx, by = camera.to_screen(x1, y - 26)
            length = abs(bx - ax)
            if length > 6 and k > 0:
                left, right = min(ax, bx), max(ax, bx)
                layer = pygame.Surface((int(length) + 4, 14))
                layer.fill((0, 0, 0))
                head = (length + 2) if bx > ax else 2          # el lado grueso queda junto al jugador
                tail = 2 if bx > ax else (length + 2)
                for half, col in ((5, (90, 60, 14)), (2, (200, 160, 70)), (1, (255, 240, 200))):
                    c = tuple(int(v * k) for v in col)
                    pygame.draw.polygon(layer, c, [(tail, 7), (head, 7 - half), (head, 7 + half)])
                surface.blit(layer, (left - 2, ay - 7), special_flags=pygame.BLEND_RGB_ADD)
        for gx, gy, pose, face, life in self.ghosts:
            sx, sy = camera.to_screen(gx, gy)
            SPRITES.draw(surface, pose, sx, sy, face, alpha=int(110 * life / 0.3), tint=(50, 34, 6))

    def draw(self, surface, camera, t):
        if self.inv > 0 and int(t * 20) % 2 == 0 and self.alive and not self.guard and self.guard_flash <= 0:
            return
        sx, sy = camera.to_screen(self.x, self.y)
        if SPRITES.available():
            pose = self.pose(t)
            self._draw_dash(surface, camera)
            bob = 1 if pose == 'quieto' and int(t * 2) % 2 else (-3 if pose == 'correr4' else 0)
            tint = (90, 70, 20) if self.attack > 0 and self.combo == 3 and pose == 'ataque3' else None
            SPRITES.draw(surface, pose, sx, sy + bob, self.face, tint=tint)
            if self.guard:
                self._draw_guard(surface, sx, sy, t)
            if self.alive and (self.guard or self.stamina < STAMINA_MAX - 1):     # barra de aguante sobre la cabeza
                w = int(24 * self.stamina / STAMINA_MAX)
                pygame.draw.rect(surface, INK, (sx - 13, sy - self.h - 9, 26, 4))
                pygame.draw.rect(surface, CARMINE if self.stamina < 25 else OCHRE, (sx - 12, sy - self.h - 8, w, 2))
            return
        f = self.face
        if self.dash > 0:
            for i in range(1, 4):
                pygame.draw.rect(surface, STONE_DARK, (sx - 6 - f * i * 8, sy - 24, 11, 22))
        legs = math.sin(self.run_phase) * 4 if self.on_ground else 3
        pygame.draw.line(surface, INK, (sx - 2, sy - 9), (sx - 3 + legs, sy), 2)
        pygame.draw.line(surface, INK, (sx + 2, sy - 9), (sx + 3 - legs, sy), 2)
        # unku (túnica) con tocapu: cuadritos y una franja
        body = pygame.Rect(sx - 6, sy - 22, 12, 13)
        pygame.draw.rect(surface, TERRACOTTA, body)
        pygame.draw.rect(surface, INK, (body.x, body.y + 5, 12, 3))
        for i in range(3):
            pygame.draw.rect(surface, BONE if i % 2 else OCHRE, (body.x + 1 + i * 4, body.y + 5, 2, 2))
        pygame.draw.rect(surface, (164, 112, 80), (sx - 3, sy - 29, 6, 7))      # cara
        pygame.draw.rect(surface, INK, (sx - 4, sy - 30, 8, 3))                 # cabello
        pygame.draw.rect(surface, CARMINE, (sx - 4, sy - 28, 8, 1))             # llawt'u
        hand = (sx + f * 6, sy - 17)
        if self.attack > 0:
            self._draw_whip(surface, hand, f)
        else:   # el quipu cuelga de la mano: cuerdas con nudos
            for i, col in enumerate((BONE, OCHRE, CARMINE)):
                x0 = hand[0] + f * (i - 1)
                pygame.draw.line(surface, col, (x0, hand[1]), (x0 + f * 1, hand[1] + 9 + i), 1)
                surface.set_at((x0 + f, hand[1] + 4 + i), INK)

    def _draw_guard(self, surface, sx, sy, t):
        """El quipu girando delante de él, como un escudo de cuerdas; se enciende al bloquear."""
        f = self.face
        flash = self.guard_flash > 0
        wob = math.sin(t * 9) * 1.5
        a0, a1 = (-0.95, 0.95) if f > 0 else (math.pi - 0.95, math.pi + 0.95)
        for i, col in enumerate((BONE, OCHRE, CARMINE)):
            w, h = 40 + i * 5 + wob, 56 + i * 6
            rect = pygame.Rect(0, 0, int(w), int(h))
            rect.center = (sx + f * 4, sy - 27)
            pygame.draw.arc(surface, (255, 226, 140) if flash else col, rect, a0, a1, 3 if flash else 2)
        for k in range(4):         # nudos que giran por el arco
            ang = a0 + (a1 - a0) * (((t * 1.4) + k / 4) % 1.0)
            surface.set_at((int(sx + f * 4 + math.cos(ang) * 22), int(sy - 27 + math.sin(ang) * 30)), INK)

    def _draw_whip(self, surface, hand, f):
        prog = 1 - self.attack / 0.26
        big = self.combo == 3
        reach = 50 if big else 42
        start, end = ((-1.2, 0.9) if self.combo != 2 else (0.9, -1.2))
        ang = start + (end - start) * min(1.0, prog * 1.4)
        for i, col in enumerate((BONE, OCHRE, CARMINE, BONE)):
            a = ang + (i - 1.5) * 0.12
            pts = []
            for k in range(6):
                d = reach * (k / 5)
                wave = math.sin(prog * 12 + k) * (4 - k * 0.5)
                pts.append((hand[0] + f * math.cos(a) * d, hand[1] + math.sin(a) * d + wave))
            pygame.draw.lines(surface, col, False, pts, 2 if big else 1)
            for k in (2, 4):
                pygame.draw.rect(surface, INK, (int(pts[k][0]) - 1, int(pts[k][1]) - 1, 2, 2))   # nudos
