"""Versus: dos jugadores en el mismo teclado. Cada uno elige a Inkarry, Rumiñahui o Quisquis
y pelean al mejor de 3 rondas en el Ukhu Pacha.

Jugador 1: [A] [D] moverse · [W] saltar · [J] golpe · [K] técnica
Jugador 2: [←] [→] moverse · [↑] saltar · [.] o [1] golpe · [-] o [2] técnica (del teclado numérico también)"""
import pygame
import fonts
from screenBase import ScreenBase
from background import Background
from stillCamera import StillCamera
from fighter import Fighter, Stone, FIGHTERS, ORDER, MAX_HP
from effectSheet import EffectSheet
from config import LOW_W, LOW_H, BONE, OCHRE, GOLD, CARMINE, CARMINE_LIGHT, GROUND, NIGHT

P1 = {'left': [pygame.K_a], 'right': [pygame.K_d], 'jump': [pygame.K_w],
      'attack': [pygame.K_j], 'special': [pygame.K_k]}
P2 = {'left': [pygame.K_LEFT], 'right': [pygame.K_RIGHT], 'jump': [pygame.K_UP],
      'attack': [pygame.K_PERIOD, pygame.K_KP1, pygame.K_1], 'special': [pygame.K_MINUS, pygame.K_KP2, pygame.K_2]}
P1_COLOR, P2_COLOR = (210, 170, 70), (190, 70, 60)
ROUND_TIME = 60
WINS_NEEDED = 2


class ScreenVersus(ScreenBase):
    def __init__(self, window, state, sounds, music):
        super().__init__(window, state, sounds)
        self.music = music
        self.bg = None
        self.enter()

    def enter(self):
        self.phase = 'select'
        self.picks = [0, 1]
        self.ready = [False, False]
        self.t = 0.0
        self.fighters = []
        self.stones = []
        self.effects = []
        self.sounds.play_music(self.music.get('jefe_f2', 'battle') if self.music else None)

    # ------------------------------------------------------------------ elección
    def _select_key(self, key):
        for i, ctl in enumerate((P1, P2)):
            if self.ready[i]:
                if key in ctl['special']:          # se arrepintió
                    self.ready[i] = False
                continue
            if key in ctl['left'] or key in ctl['right']:
                step = 1 if key in ctl['right'] else -1
                self.picks[i] = (self.picks[i] + step) % len(ORDER)
                self.sounds.play('text')
            elif key in ctl['attack'] or (i == 0 and key == pygame.K_RETURN):
                self.ready[i] = True
                self.sounds.play('tinya')
        if all(self.ready):
            self._start_match()

    def _start_match(self):
        self.fighters = [Fighter(ORDER[self.picks[0]], 130, 1, P1, P1_COLOR),
                         Fighter(ORDER[self.picks[1]], LOW_W - 130, -1, P2, P2_COLOR)]
        self.round = 0
        self._start_round()
        self.sounds.play('pututu')

    def _start_round(self):
        self.round += 1
        for f in self.fighters:
            f.reset()
        self.stones, self.effects = [], []
        self.phase, self.t = 'intro', 0.0
        self.clock = ROUND_TIME
        self.winner = None

    # ------------------------------------------------------------------ teclas
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.sounds.play_music(None)
            self.go('title')
            return
        if self.phase == 'select':
            self._select_key(event.key)
        elif self.phase == 'fight':
            for f in self.fighters:
                act = f.press(event.key)
                if act == 'attack':
                    self.sounds.play('whip')
                elif act == 'jump':
                    self.sounds.play('jump')
                elif act == 'special':
                    self.sounds.play({'embestida': 'dash', 'honda': 'throw', 'temblor': 'roar'}[f.stats['special']])
        elif self.phase == 'over' and self.t > 1.0:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
                self.enter()                          # revancha: volver a elegir

    # ------------------------------------------------------------------ juego
    def _fx(self, name, x, y, flip=False, speed=1.0):
        sheet = EffectSheet.get(name)
        if sheet.available():
            self.effects.append([sheet, x, y, 0.0, flip, speed])

    def update(self, dt):
        self.t += dt
        for e in self.effects:
            e[3] += dt * e[5]
        self.effects = [e for e in self.effects if e[0].frame_index(e[3]) is not None]
        if self.phase == 'select':
            return
        keys = pygame.key.get_pressed()
        a, b = self.fighters
        if self.phase == 'intro' and self.t > 1.6:
            self.phase, self.t = 'fight', 0.0
        fighting = self.phase == 'fight'
        a.update(dt, keys if fighting else _NoKeys(), b)
        b.update(dt, keys if fighting else _NoKeys(), a)
        if fighting:
            self.clock = max(0.0, self.clock - dt)
            for me, other in ((a, b), (b, a)):
                self._resolve(me, other)
            for s in self.stones:
                s.update(dt)
                target = b if s.owner is a else a
                if s.alive and target.alive and s.rect().colliderect(target.rect()):
                    s.alive = False
                    target.take_hit(8, s.x - s.vx, 90)
                    self.sounds.play('hit')
                    self._fx('chispa', s.x, s.y + 20)
            self.stones = [s for s in self.stones if s.alive]
            if not a.alive or not b.alive or self.clock <= 0:
                self._end_round()
        elif self.phase == 'ko' and self.t > 2.2:
            if any(f.wins >= WINS_NEEDED for f in self.fighters):
                self.phase, self.t = 'over', 0.0
            else:
                self._start_round()

    def _resolve(self, me, other):
        if me.state == 'special' and me.stats['special'] == 'honda' and me.state_t >= 0.15 and not me.hit_done:
            me.hit_done = True
            self.stones.append(Stone(me.x + me.face * 10, me.y - 36, me.face, me))
            return
        if me.state == 'special' and me.stats['special'] == 'temblor' and me.state_t >= 0.3 and not getattr(me, 'quake', False):
            me.quake = True                                  # la maza golpea el suelo
            self._fx('quiebre', me.x, me.y, speed=1.4)
        if me.state != 'special':
            me.quake = False
        hit = me.attack_box()
        if hit is None or not other.alive:
            return
        box, damage, push = hit
        if box.colliderect(other.rect()):
            me.hit_done = True
            other.take_hit(damage, me.x, push)
            if me.state == 'special' and me.stats['special'] == 'temblor':
                other.stun = 1.0
            self.sounds.play('hit')
            self._fx('critico' if damage >= 12 else 'chispa', other.x, other.y - 4, flip=me.face < 0, speed=1.4)

    def _end_round(self):
        a, b = self.fighters
        if a.hp == b.hp:
            self.winner = None                      # empate: nadie suma
        else:
            self.winner = a if a.hp > b.hp else b
            self.winner.wins += 1
        self.phase, self.t = 'ko', 0.0
        self.sounds.play('kill')

    # ------------------------------------------------------------------ dibujo
    def draw(self, surface):
        if self.bg is None:
            self.bg = Background('ukhu', 480)
        self.bg.draw(surface, StillCamera(0), self.t)
        if self.phase == 'select':
            self._draw_select(surface)
            return
        for e in self.effects:
            e[0].draw_screen(surface, int(e[1]), int(e[2]), e[3], e[4])
        for f in self.fighters:
            shadow = pygame.Surface((26, 5), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 110), shadow.get_rect())
            surface.blit(shadow, (int(f.x) - 13, GROUND - 2))
        for f in sorted(self.fighters, key=lambda f: f.state in ('attack', 'special')):
            f.draw(surface)
        for s in self.stones:
            s.draw(surface)
        self._draw_hud(surface)

    def _draw_hud(self, surface):
        a, b = self.fighters
        for f, x0, align in ((a, 14, 'topleft'), (b, LOW_W - 14, 'topright')):
            w = 170
            bx = x0 if align == 'topleft' else x0 - w
            pygame.draw.rect(surface, (20, 12, 14), (bx - 1, 21, w + 2, 9))
            fill = int(w * f.hp / MAX_HP)
            pygame.draw.rect(surface, f.color, (bx if align == 'topleft' else bx + w - fill, 22, fill, 7))
            fonts.text(surface, f.stats['name'], f.color, 12, (x0, 6), align)
            for k in range(WINS_NEEDED):            # rombos de rondas ganadas
                cx = (x0 + 6 + k * 12) if align == 'topleft' else (x0 - 6 - k * 12)
                c = GOLD if f.wins > k else (60, 50, 50)
                pygame.draw.polygon(surface, c, [(cx, 33), (cx + 4, 37), (cx, 41), (cx - 4, 37)])
        fonts.text(surface, str(int(self.clock)), BONE, 16, (LOW_W // 2, 20), 'center')
        if self.phase == 'intro':
            fonts.text(surface, f'Ronda {self.round}', GOLD, 26, (LOW_W // 2, 110), 'center')
            if self.t > 0.9:
                fonts.text(surface, '¡Peleen!', CARMINE_LIGHT, 18, (LOW_W // 2, 140), 'center')
        elif self.phase == 'ko':
            msg = 'Empate' if self.winner is None else ('¡KO!' if not min(a.hp, b.hp) else 'Tiempo')
            fonts.text(surface, msg, CARMINE_LIGHT, 28, (LOW_W // 2, 110), 'center')
            if self.winner:
                fonts.text(surface, f'gana {self.winner.stats["name"]}', self.winner.color, 15, (LOW_W // 2, 140), 'center')
        elif self.phase == 'over':
            champ = max(self.fighters, key=lambda f: f.wins)
            n = 1 if champ is a else 2
            fonts.text(surface, f'Jugador {n} gana', champ.color, 26, (LOW_W // 2, 100), 'center')
            fonts.text(surface, f'con {champ.stats["name"]}', BONE, 15, (LOW_W // 2, 128), 'center')
            if self.t > 1.0:
                fonts.text(surface, '[ENTER] revancha   [ESC] menú', (170, 150, 128), 11, (LOW_W // 2, 160), 'center')

    def _draw_select(self, surface):
        veil = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
        veil.fill((8, 6, 10, 170))
        surface.blit(veil, (0, 0))
        fonts.text(surface, 'Versus', BONE, 28, (LOW_W // 2, 24), 'center')
        fonts.text(surface, 'elijan a su guerrero', OCHRE, 12, (LOW_W // 2, 46), 'center')
        from spriteSheet import SpriteSheet
        for i, (cx, color, ctl) in enumerate(((120, P1_COLOR, '[A] [D] elegir · [J] listo'),
                                               (LOW_W - 120, P2_COLOR, 'flechas: elegir · [.] listo'))):
            kind = ORDER[self.picks[i]]
            st = FIGHTERS[kind]
            fonts.text(surface, f'Jugador {i + 1}', color, 14, (cx, 66), 'center')
            sheet = SpriteSheet(kind)
            if sheet.available():
                img, pos = sheet.placed('quieto', cx, 170, 1 if i == 0 else -1, scale=2)
                surface.blit(img, pos)
            fonts.text(surface, '<  ' + st['name'] + '  >', GOLD if not self.ready[i] else BONE, 15, (cx, 184), 'center')
            for j, line in enumerate(fonts.wrap(st['desc'], fonts.gothic(10), 190)[:2]):
                fonts.text(surface, line, (180, 160, 136), 10, (cx, 202 + j * 12), 'center')
            fonts.text(surface, '¡Listo!' if self.ready[i] else ctl, CARMINE_LIGHT if self.ready[i] else (150, 132, 116),
                       11 if self.ready[i] else 10, (cx, 234), 'center')
        fonts.text(surface, 'J1: [A][D] mover [W] saltar [J] golpe [K] técnica     J2: flechas, [.] golpe [-] técnica',
                   (130, 116, 104), 9, (LOW_W // 2, LOW_H - 4), 'midbottom')


class _NoKeys:
    def __getitem__(self, k):
        return False
