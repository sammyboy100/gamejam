"""Reglas de un acto del modo historia, sin nada de dibujo (se puede probar sin ventana)."""
import numpy as np
from board import Board, EMPTY_HOUSE, TRUTH
from card import Card
from patternGun import GliderGun
from rumorSpawner import RumorSpawner
from arrivalDetector import ArrivalDetector

MINE, GOSSIP = 1, 2


class Act:
    def __init__(self, level, difficulty=None):
        self.level = level
        d = difficulty
        # valores del acto ajustados por la dificultad (el nivel original no se modifica)
        # más generaciones = más margen solo cuando hay que LLEGAR; en 'survive' y 'defend' hay que AGUANTAR
        mult = d.gens_mult if d and level.type in ('reach', 'reach3', 'final') else 1
        self.gens = int(level.gens * mult)
        self.blocks = level.blocks + (d.extra_truths if d and level.blocks else 0)
        self.max_seeds = level.seeds + (d.extra_seeds if d and level.seeds else 0)
        kinds = level.cards
        if d and d.free_draw:            # Leyenda: solo persona por persona (y desmentidos)
            kinds = [k for k in kinds if k in ('person', 'truth')] or ['person']
            if level.seeds and 'person' not in kinds:
                kinds = ['person'] + kinds
        self.cards = [Card(k, level.glider_dir) for k in kinds]
        self.card_index = 0               # carta elegida al empezar: la figura principal del acto
        for preferred in ('glider', 'block', 'truth'):
            if preferred in kinds:
                self.card_index = kinds.index(preferred)
                break
        self.board = Board()
        self.seeds = set()
        self.placements = []             # grupos de casillas colocados con una carta (para deshacer)
        self.plan_truths = set()         # desmentidos puestos antes de soltar
        live = level.live or {}
        self.live = bool(live)
        self.energy_start = live.get('start', 0)
        self.energy_max = live.get('max', 0)
        self.energy_every = live.get('every', 0)
        self.truth_life = live.get('truth_life')
        self.energy = self.energy_start
        self.truth_age = {}
        every = (d.spawner_every if d else None) or (level.spawner['every'] if level.spawner else 0)
        self.spawner = RumorSpawner(tuple(level.spawner['origin']), every) if level.spawner else None
        zone = level.goal_zone
        self.detector = ArrivalDetector(zone, level.need) if zone else None
        self.events = []            # ('arrival', n), ('births', n), ('danger', d), ('truth_gone', celda), ('energy', n)
        self.last_births = None
        self.last_deaths = None
        self.fail_point = None      # (fila, col) donde se rompió, para mostrarlo
        self.fail_hint = ''
        self.reset_board()

    # ---------- preparación ----------
    @property
    def card(self):
        return self.cards[self.card_index]

    def select_card(self, i):
        if 0 <= i < len(self.cards):
            self.card_index = i
            return True
        return False

    def reset_board(self):
        self.board.clear()
        self.board.clear_fixed()
        for r, c in self.level.walls:
            self.board.set_fixed(r, c, EMPTY_HOUSE)
        self.load_start()

    def load_start(self):
        """Pone en el tablero lo que hay antes de soltar el rumor."""
        self.board.clear()
        self.board.clear_fixed(TRUTH)
        for r, c in self.plan_truths:
            self.board.set_fixed(r, c, TRUTH)
        if self.level.gun:
            self.board.place(GliderGun().at(*self.level.gun), GOSSIP)
        self.board.place(sorted(self.seeds), MINE)
        if self.detector:
            self.detector.reset()
        self.fail_point, self.fail_hint = None, ''

    def start(self):
        """Se suelta el rumor."""
        self.load_start()
        self.energy = self.energy_start
        self.truth_age = {cell: 0 for cell in self.plan_truths}

    def in_gun_area(self, r, c):
        return self.level.gun is not None and r <= 10 and c <= 37

    def truths_left(self):
        return self.blocks - self.board.count_fixed(TRUTH)

    def seeds_left(self):
        return self.max_seeds - len(self.seeds)

    # ---------- colocar figuras ----------
    def can_place(self, card, cells, live=False):
        b, z = self.board, self.level.zone
        if card.kind == 'truth':
            r, c = cells[0]
            if not self.can_place_truth(r, c) or b.fixed[r, c] == TRUTH or self.truths_left() <= 0:
                return False
            return self.energy >= 1 if live else True
        if not z or not all(z.contains(r, c) and b.inside(r, c) and not b.fixed[r, c] for r, c in cells):
            return False
        if live:
            return self.live and self.energy >= 1 and not any(b.grid[r, c] for r, c in cells)
        new = [cell for cell in cells if cell not in self.seeds]
        return bool(new) and len(new) <= self.seeds_left()

    def place(self, r, c, live=False):
        """Coloca la carta elegida centrada en (r, c). Devuelve True si se pudo."""
        card = self.card
        cells = card.cells(r, c)
        if not self.can_place(card, cells, live):
            return False
        if card.kind == 'truth':
            self.board.set_fixed(r, c, TRUTH)
            if live:
                self.energy -= 1
                self.truth_age[(r, c)] = self.board.generation
            else:
                self.plan_truths.add((r, c))
            return True
        if live:
            self.board.place(cells, MINE)
            self.energy -= 1
            return True
        new = [cell for cell in cells if cell not in self.seeds]
        self.seeds.update(new)
        self.placements.append(new)
        self.load_start()
        return True

    def remove_at(self, r, c):
        """Clic derecho: quita la figura que contiene esa casilla (o el desmentido)."""
        if (r, c) in self.plan_truths:
            self.plan_truths.discard((r, c))
            self.load_start()
            return True
        for group in self.placements:
            if (r, c) in group:
                self.placements.remove(group)
                self.seeds.difference_update(group)
                self.load_start()
                return True
        return False

    def undo(self):
        if self.placements:
            self.seeds.difference_update(self.placements.pop())
            self.load_start()
            return True
        return False

    # API simple (persona por persona), usada también por las pruebas
    def toggle_seed(self, r, c):
        if (r, c) in self.seeds:
            return self.remove_at(r, c)
        if not self.can_place(Card('person'), [(r, c)]):
            return False
        self.seeds.add((r, c))
        self.placements.append([(r, c)])
        self.load_start()
        return True

    def guide(self, r, c):
        """Guía exacta del planeador: lo simula solo (con casas y desmentidos) y devuelve
        (puntos del recorrido, estado): 'hit' llega al palacio, 'wall' se deshace, 'miss' se pierde."""
        card = self.card
        if not card.glider or not self.level.goal_zone:
            return [], None
        key = (self.card_index, r, c, self.board.fixed.tobytes())
        if getattr(self, '_guide_key', None) == key:
            return self._guide
        sim = Board(self.board.cols, self.board.rows)
        sim.fixed = self.board.fixed.copy()
        sim.place(card.cells(r, c), MINE)
        goal, points, state = self.level.goal_zone, [], 'miss'
        for gen in range(160):
            if gen % 4 == 0:
                rs, cs = np.nonzero(sim.grid)
                if len(rs) == 0:
                    state = 'wall'
                    break
                points.append((float(rs.mean()), float(cs.mean())))
            sim.step()
            if MINE in sim.colors_in(goal):
                rs, cs = np.nonzero(sim.grid)
                points.append((float(rs.mean()), float(cs.mean())))
                state = 'hit'
                break
        self._guide_key, self._guide = key, (points, state)
        return points, state

    def can_place_truth(self, r, c):
        lv = self.level
        if not self.blocks or not self.board.inside(r, c):
            return False
        for z in (lv.zone, lv.goal_zone, lv.home_zone, self.spawner.zone if self.spawner else None):
            if z and z.contains(r, c):
                return False
        return not self.in_gun_area(r, c) and self.board.fixed[r, c] != EMPTY_HOUSE

    def toggle_truth(self, r, c):
        if (r, c) in self.plan_truths:
            return self.remove_at(r, c)
        if not self.can_place_truth(r, c) or self.truths_left() <= 0:
            return False
        self.plan_truths.add((r, c))
        self.board.set_fixed(r, c, TRUTH)
        return True

    def clear_all(self):
        self.seeds = set()
        self.placements = []
        self.plan_truths = set()
        self.load_start()

    def ready(self):
        return self.level.type == 'defend' or len(self.seeds) > 0

    # ---------- simulación ----------
    def step(self):
        """Avanza una generación. Devuelve ('win'|'fail', mensaje) o None."""
        self.events = []
        b = self.board
        if self.spawner:
            self.spawner.update(b)
        before = b.grid > 0
        births = b.step()
        self.last_births = births
        self.last_deaths = before & (b.grid == 0)
        n = int((births & (b.grid == MINE)).sum())
        if n:
            self.events.append(('births', n))
        if self.live:
            if self.energy_every and b.generation % self.energy_every == 0 and self.energy < self.energy_max:
                self.energy += 1
                self.events.append(('energy', self.energy))
            if self.truth_life:
                for cell, born in list(self.truth_age.items()):
                    if b.generation - born >= self.truth_life:
                        del self.truth_age[cell]
                        b.fixed[cell] = 0
                        self.events.append(('truth_gone', cell))
        return self.check()

    def truth_left_life(self, cell):
        """0..1 de vida que le queda a un desmentido (para dibujar su anillo)."""
        if not self.truth_life or cell not in self.truth_age:
            return 1.0
        return max(0.0, 1 - (self.board.generation - self.truth_age[cell]) / self.truth_life)

    # ---------- por qué se perdió ----------
    def _last_rumor_place(self):
        b = self.board
        frames = [b.grid] + b.history[::-1]
        for frame in frames:
            rs, cs = np.nonzero(frame == MINE)
            if len(rs):
                return int(round(rs.mean())), int(round(cs.mean()))
        return None

    def _explain_death(self):
        p = self._last_rumor_place()
        self.fail_point = p
        if p is None:
            return 'Aquí se apagó'
        r, c = p
        for a in range(-2, 3):
            for k in range(-2, 3):
                if self.board.inside(r + a, c + k) and self.board.fixed[r + a, c + k] == EMPTY_HOUSE:
                    return 'Chocó con las casas vacías'
                if self.board.inside(r + a, c + k) and self.board.fixed[r + a, c + k] == TRUTH:
                    return 'Chocó con un desmentido'
        return 'Aquí se apagó: quedaron personas con menos de 2 o más de 3 vecinos'

    def _gossip_point(self, zone):
        rs, cs = np.nonzero(self.board.grid[zone.r:zone.r + zone.h, zone.c:zone.c + zone.w] == GOSSIP)
        if len(rs):
            return int(rs.mean()) + zone.r, int(cs.mean()) + zone.c
        return zone.r, zone.c

    def check(self):
        lv, b = self.level, self.board
        if lv.type == 'survive':
            if not b.count(MINE):
                self.fail_hint = self._explain_death()
                return 'fail', f'El rumor murió en la generación {b.generation}. Nadie se lo repitió a nadie.'
            if b.generation >= self.gens:
                return 'win', f'Tu rumor sobrevivió {b.generation} generaciones. Ya es parte del pueblo.'
        elif lv.type == 'reach':
            if MINE in b.colors_in(lv.goal_zone):
                return 'win', f'El rumor llegó al palacio en la generación {b.generation}. El rey ya cree que hay un tigre.'
            if not b.count(MINE):
                self.fail_hint = self._explain_death()
                return 'fail', f'El rumor se apagó en el camino (generación {b.generation}).'
            if b.generation >= self.gens:
                self.fail_point, self.fail_hint = self._last_rumor_place(), 'Se quedó aquí: no apuntaba al palacio'
                return 'fail', 'El rumor no llegó al palacio a tiempo.'
        elif lv.type in ('reach3', 'final'):
            gossip_at = None
            if lv.type == 'final':
                self.events.append(('danger', b.distance_to(GOSSIP, lv.goal_zone)))
                if GOSSIP in b.colors_in(lv.goal_zone):
                    gossip_at = self._gossip_point(lv.goal_zone)
            counted, gossip = self.detector.check(b)
            if counted:
                self.events.append(('arrival', self.detector.arrivals))
                if self.detector.complete():
                    if lv.type == 'final':
                        return 'win', 'La verdad llegó tres veces al palacio antes que el chisme.'
                    return 'win', 'El rey escuchó tu rumor tres veces, de tres voces distintas. Ahora cree que hay un tigre.'
            if lv.type == 'final' and gossip:
                self.fail_point, self.fail_hint = gossip_at, 'Por aquí entró el chisme'
                return 'fail', 'Un chisme llegó al palacio antes que la verdad. Como en la historia, el rey ya no quiere recibir a Pang Cong.'
            veces = 'vez' if self.detector.arrivals == 1 else 'veces'
            if not b.count(MINE):
                self.fail_hint = self._explain_death()
                return 'fail', f'Tu rumor se apagó: el rey solo lo escuchó {self.detector.arrivals} {veces}.'
            if b.generation >= self.gens:
                self.fail_point, self.fail_hint = self._last_rumor_place(), 'Se quedó aquí'
                return 'fail', f'Se acabaron las generaciones: el rey solo lo escuchó {self.detector.arrivals} {veces}.'
        elif lv.type == 'defend':
            if GOSSIP in b.colors_in(lv.home_zone):
                self.fail_point, self.fail_hint = self._gossip_point(lv.home_zone), 'Por aquí entró el chisme'
                return 'fail', f'El chisme llegó a tu casa en la generación {b.generation}. Ahora todos creen que eres un ladrón.'
            d = 99
            for r, c in zip(*b.grid.nonzero()):
                if b.grid[r, c] == GOSSIP and not self.in_gun_area(r, c):
                    z = lv.home_zone
                    d = min(d, max(z.r - r, z.c - c, 0))
            self.events.append(('danger', d))
            if b.generation >= self.gens:
                return 'win', f'Aguantaste {b.generation} generaciones. La verdad, bien puesta, frenó la fábrica de chismes.'
        return None

    def goal_text(self):
        return self.level.goal.format(gens=self.gens, seeds=self.max_seeds, blocks=self.blocks)

    def preview(self):
        """Qué pasaría en la siguiente generación: (nacen, olvidan). Para Fácil y Medio."""
        b = self.board.copy()
        if self.spawner:
            self.spawner.update(b)
        births = b.step()
        deaths = (self.board.grid > 0) & (b.grid == 0)
        return births, deaths

    def arrivals(self):
        return self.detector.arrivals if self.detector else 0
