"""Las voces aliadas. Rumiñahui (U) y Quisquis (I) aparecen como espíritus dorados un instante.
Sus golpes caen donde marca un círculo dorado y también dañan a Inkarry si está dentro (fuego amigo),
salvo que esté en el Ukhu Pacha o esquivando. Con las tres voces y la Kallpa llena, L desata al
Otorongo Dorado: los tres en armonía hacen el tigre verdadero."""
import math
import os
import random
import pygame
from config import GROUND, GOLD, BONE, INK, OCHRE, CARMINE, IMG_DIR
from spriteSheet import SpriteSheet
from strike import Strike

COOLDOWN = 5.0
WARN = 0.5               # el círculo dorado avisa medio segundo antes del golpe
FRIENDLY_DAMAGE = 6      # la mitad de un golpe enemigo
GOLD_TINT = (150, 110, 20)

# El Otorongo de cuerdas (animación de Flow, imagenes/tigre): nace, corre, ruge y se desteje.
TIGER_DIR = os.path.join(IMG_DIR, 'tigre')
TIGER_PHASES = [            # (primer cuadro, último cuadro, segundos)
    ('nace', 0, 13, 0.50),
    ('corre', 14, 26, 0.55),
    ('ruge', 27, 40, 1.00),
    ('se_desteje', 41, 43, 0.35),
]
TIGER_SPEED = 460            # píxeles por segundo mientras corre
TIGER_ANCHOR = (134, 130)    # pecho y patas dentro del cuadro de 260x146
_tiger_frames = None


def tiger_frames():
    """Carga los cuadros una vez; lista vacía si no están (se usa el tigre dibujado por código)."""
    global _tiger_frames
    if _tiger_frames is None:
        _tiger_frames = []
        if os.path.isdir(TIGER_DIR) and pygame.display.get_surface() is not None:
            names = sorted(n for n in os.listdir(TIGER_DIR) if n.startswith('tigre_') and n.endswith('.png'))
            try:
                _tiger_frames = [pygame.image.load(os.path.join(TIGER_DIR, n)).convert_alpha() for n in names]
            except pygame.error:
                _tiger_frames = []
    return _tiger_frames


def tiger_duration():
    return sum(p[3] for p in TIGER_PHASES) if tiger_frames() else 1.1


def tiger_state(t):
    """(fase, cuadro, avance 0..1 dentro de la fase, distancia recorrida)."""
    start = 0.0
    run = next(p for p in TIGER_PHASES if p[0] == 'corre')
    run_start = TIGER_PHASES[0][3]
    dist = TIGER_SPEED * min(max(0.0, t - run_start), run[3])
    for name, a, b, dur in TIGER_PHASES:
        if t < start + dur or name == TIGER_PHASES[-1][0]:
            k = min(1.0, max(0.0, (t - start) / dur))
            return name, min(b, a + int(k * (b - a + 1))), k, dist
        start += dur


class Allies:
    def __init__(self, voices=1):
        self.voices = voices
        self.cooldown = {'rumi': 0.0, 'quisquis': 0.0}
        self.strikes = []
        self.ghosts = []          # [quién, x, y, cara, tiempo, pose]
        self.tiger = None         # [x, dirección, tiempo]
        self.friendly_hits = 0
        self.sprites = SpriteSheet('inkarry')
        self.own = {'rumi': SpriteSheet('rumi'), 'quisquis': SpriteSheet('quisquis')}

    # ------------------------------------------------------------------ llamadas
    def call(self, who, world):
        p = world.player
        need = 2 if who == 'rumi' else 3
        name = 'Rumiñahui' if who == 'rumi' else 'Quisquis'
        if self.voices < need:
            world.texts.add(f'{name} aún está encadenado', p.x, p.y - 60, (150, 130, 110), 1.0, 8)
            return False
        if self.cooldown[who] > 0:
            world.texts.add(f'{name} recobra el aliento', p.x, p.y - 60, (150, 130, 110), 0.7, 8)
            return False
        self.cooldown[who] = COOLDOWN
        if who == 'rumi':
            # Piedra de Rumiñahui: tres piedras con honda, adelante y a distancia
            target = p.x + p.face * 135
            for i, off in enumerate((-34, 0, 34)):
                self.strikes.append(Strike(target + off, 20, 2, 'piedra', delay=i * 0.08))
            self.ghosts.append(['rumi', p.x - p.face * 22, p.y, p.face, 0.0, 'ataque1'])
            world.texts.add('¡Rumiñahui!', p.x, p.y - 70, GOLD, 1.0, 11)
        else:
            # Maza de Quisquis: golpe al suelo, rompe escudos y aturde
            self.strikes.append(Strike(p.x + p.face * 58, 44, 2, 'maza'))
            self.ghosts.append(['quisquis', p.x + p.face * 30, p.y - 40, p.face, 0.0, 'ataque3'])
            world.texts.add('¡Quisquis!', p.x, p.y - 70, GOLD, 1.0, 11)
        world.sounds.play('pututu')
        return True

    def roar(self, world):
        """El Rugido del Otorongo: solo con las tres voces y la Kallpa llena."""
        p = world.player
        self.tiger = [p.x - p.face * 40, p.face, 0.0]
        for who, dx in (('rumi', -26), ('quisquis', 26)):
            self.ghosts.append([who, p.x + dx, p.y, p.face, -0.4, 'ataque2'])
        world.texts.add('¡Tres voces, un tigre!', p.x, p.y - 72, GOLD, 1.6, 13)
        world.sounds.play('roar')
        world.sounds.stinger('rugido')      # música del poder del tigre: music/rugido.ogg (si no está, solo el rugido)
        world.camera.add_shake(0.7)
        world.hitstop = 0.15

    # ------------------------------------------------------------------ bucle
    def update(self, dt, world):
        for k in self.cooldown:
            self.cooldown[k] = max(0.0, self.cooldown[k] - dt)
        for g in self.ghosts:
            g[4] += dt
        self.ghosts = [g for g in self.ghosts if g[4] < 0.9]
        for s in self.strikes:
            before = s.t
            s.t += dt
            if before < WARN <= s.t:
                self._impact(s, world)
            if s.t > WARN + 0.3:
                s.done = True
        self.strikes = [s for s in self.strikes if not s.done]
        if self.tiger:
            before = self.tiger[2]
            self.tiger[2] += dt
            x0, d, t = self.tiger
            hit = getattr(self, '_tiger_hit', set())
            if tiger_frames():
                phase, _, k, dist = tiger_state(t)
                x = x0 + d * dist
                reach = 50 if phase == 'corre' else 0
                roar_at = sum(p[3] for p in TIGER_PHASES[:2]) + 0.3      # cuando estalla el anillo
                if before < roar_at <= t:
                    reach = 130
                    world.camera.add_shake(0.6)
                    world.sounds.play('roar')
                    world.particles.burst(x + d * 40, GROUND - 40, GOLD, 30, 220)
            else:
                x, reach = x0 + d * t * 420, 40
            for e in world.enemies:
                if reach and e.alive and abs(e.x - x) < reach and id(e) not in hit:
                    hit = hit | {id(e)}
                    world.ally_damage(e, 4, d, kind='tigre')
            self._tiger_hit = hit
            if t > tiger_duration():
                self.tiger = None
                self._tiger_hit = set()

    def _impact(self, s, world):
        p = world.player
        world.camera.add_shake(0.25 if s.kind == 'maza' else 0.12)
        color = GOLD if s.kind == 'maza' else BONE
        world.particles.burst(s.x, GROUND - 4, color, 14 if s.kind == 'maza' else 7, 120)
        world.particles.burst(s.x, GROUND - 4, INK, 6, 80)
        world.sounds.play('hit')
        for e in world.enemies:
            if e.alive and s.hits(e) and abs(e.y - GROUND) < 70:
                world.ally_damage(e, s.damage, 1 if e.x > p.x else -1, kind=s.kind)
        # fuego amigo: no te toca en el Ukhu Pacha ni mientras esquivas
        if s.hits(p) and abs(p.y - GROUND) < 40 and not world.spirit.active and p.dash <= 0:
            if p.take_friendly(FRIENDLY_DAMAGE, s.x):
                self.friendly_hits += 1
                world.sounds.play('hurt')
                world.texts.add('¡cuidado con tu aliado!', p.x, p.y - 60, (230, 120, 90), 1.2, 9)

    # ------------------------------------------------------------------ dibujo
    def draw(self, surface, camera, t):
        for s in self.strikes:
            sx, sy = camera.to_screen(s.x, GROUND)
            if s.t < WARN:
                k = max(0.0, s.t) / WARN
                if s.t >= 0:
                    r = int(s.radius * (0.4 + 0.6 * k))
                    pygame.draw.ellipse(surface, GOLD, (sx - r, sy - 4, r * 2, 8), 1)
                    pygame.draw.ellipse(surface, (110, 80, 20), (sx - s.radius, sy - 5, s.radius * 2, 10), 1)
                if s.kind == 'piedra' and s.t >= 0:       # la piedra cae en arco
                    pygame.draw.circle(surface, BONE, (sx - int((1 - k) * 60), sy - int(math.sin(k * math.pi) * 70) - 4), 3)
            else:
                k = (s.t - WARN) / 0.3
                r = int(s.radius * (1 + k * 0.4))
                pygame.draw.ellipse(surface, GOLD, (sx - r, sy - 6, r * 2, 12), max(1, int(3 * (1 - k))))
        for who, x, y, face, gt, pose in self.ghosts:
            if gt < 0:
                continue
            sx, sy = camera.to_screen(x, y)
            a = int(220 * math.sin(min(1.0, gt / 0.9) * math.pi))
            own = self.own.get(who)
            if own is not None and own.available():
                p2 = 'quieto' if gt < 0.12 else ('preparar' if gt < 0.38 else 'atacar')
                gy = sy + (40 if who == 'quisquis' else 0)          # Quisquis cae desde arriba
                if who == 'quisquis' and gt < 0.38:
                    gy -= int((0.38 - gt) * 100)
                own.draw(surface, p2, sx, gy, face, alpha=min(255, a + 30), tint=(30, 22, 0))
                continue
            if self.sprites.available():
                self.sprites.draw(surface, pose, sx, sy, face, alpha=a, tint=GOLD_TINT)
            else:
                pygame.draw.rect(surface, GOLD, (sx - 6, sy - 46, 12, 46), 1)
            label = 'R' if who == 'rumi' else 'Q'
            if who == 'quisquis':          # plumas del tocado de Quisquis
                for i in (-4, 0, 4):
                    pygame.draw.line(surface, GOLD, (sx + i, sy - 50), (sx + i - face * 3, sy - 60), 1)
        if self.tiger:
            x0, d, tt = self.tiger
            frames = tiger_frames()
            if frames:
                phase, i, k, dist = tiger_state(tt)
                sx, sy = camera.to_screen(x0 + d * dist, GROUND)
                img = frames[min(i, len(frames) - 1)]
                if d < 0:
                    img = pygame.transform.flip(img, True, False)
                if phase == 'se_desteje':
                    img = img.copy()
                    img.set_alpha(int(255 * (1 - k)))
                ax = TIGER_ANCHOR[0] if d > 0 else img.get_width() - TIGER_ANCHOR[0]
                surface.blit(img, (int(sx - ax), int(sy - TIGER_ANCHOR[1])))
            else:
                sx, sy = camera.to_screen(x0 + d * tt * 420, GROUND)
                self._draw_tiger(surface, sx, sy, d, tt)

    def _draw_tiger(self, surface, sx, sy, d, t):
        """El Otorongo Dorado: un tigre de luz que cruza la pantalla."""
        k = min(1.0, t / 0.2) * min(1.0, (1.1 - t) / 0.3)
        layer = pygame.Surface((180, 90))
        layer.fill((0, 0, 0))
        cx, cy = 90, 55
        gold = (int(150 * k), int(100 * k), int(25 * k))
        bright = (int(255 * k), int(220 * k), int(120 * k))
        pygame.draw.ellipse(layer, gold, (cx - 50, cy - 18, 100, 36))
        pygame.draw.circle(layer, gold, (cx + 52, cy - 14), 18)
        pygame.draw.polygon(layer, gold, [(cx + 42, cy - 28), (cx + 46, cy - 44), (cx + 54, cy - 30)])
        pygame.draw.polygon(layer, gold, [(cx + 58, cy - 30), (cx + 66, cy - 44), (cx + 68, cy - 26)])
        run = math.sin(t * 30) * 8
        for lx, ph in ((-36, run), (-18, -run), (22, run), (40, -run)):
            pygame.draw.line(layer, gold, (cx + lx, cy + 10), (cx + lx + ph, cy + 32), 6)
        pygame.draw.lines(layer, gold, False, [(cx - 48, cy - 6), (cx - 68, cy - 20), (cx - 74, cy - 38)], 5)
        for i in range(-36, 40, 14):                 # rosetas en forma de tocapu
            pygame.draw.rect(layer, bright, (cx + i, cy - 8, 5, 5), 1)
        for i in range(3):                           # las tres marcas de la frente: las tres voces
            pygame.draw.rect(layer, bright, (cx + 46 + i * 4, cy - 26, 2, 4))
        pygame.draw.rect(layer, bright, (cx + 60, cy - 18, 4, 3))
        if d < 0:
            layer = pygame.transform.flip(layer, True, False)
        for trail in (2, 1):                         # estela tenue
            ghost = layer.copy()
            ghost.fill((110, 80, 30) if trail == 2 else (70, 50, 20), special_flags=pygame.BLEND_RGB_SUB)
            surface.blit(ghost, (sx - 90 - d * trail * 30, sy - 90), special_flags=pygame.BLEND_RGB_ADD)
        surface.blit(layer, (sx - 90, sy - 90), special_flags=pygame.BLEND_RGB_ADD)
        # el contorno brillante dibuja la forma del tigre de luz
        mask = pygame.mask.from_threshold(layer, (0, 0, 0), (30, 30, 30, 255))
        mask.invert()
        edge = mask.outline()
        if len(edge) > 2:
            pts = [(sx - 90 + (180 - x if d < 0 else x), sy - 90 + y) for x, y in edge]
            pygame.draw.lines(surface, (255, 236, 170), True, pts, 1)
