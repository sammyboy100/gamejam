"""Reglas de un acto del modo historia, sin nada de dibujo (se puede probar sin ventana)."""
from board import Board, EMPTY_HOUSE, TRUTH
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
        self.board = Board()
        self.seeds = set()
        every = (d.spawner_every if d else None) or (level.spawner['every'] if level.spawner else 0)
        self.spawner = RumorSpawner(tuple(level.spawner['origin']), every) if level.spawner else None
        zone = level.goal_zone
        self.detector = ArrivalDetector(zone, level.need) if zone else None
        self.events = []            # ('arrival', n), ('births', n), ('danger', distancia)
        self.last_births = None
        self.last_deaths = None
        self.reset_board()

    # ---------- preparación ----------
    def reset_board(self):
        self.board.clear()
        self.board.clear_fixed(EMPTY_HOUSE)
        for r, c in self.level.walls:
            self.board.set_fixed(r, c, EMPTY_HOUSE)
        self.load_start()

    def load_start(self):
        """Pone en el tablero lo que hay antes de soltar el rumor."""
        self.board.clear()
        if self.level.gun:
            self.board.place(GliderGun().at(*self.level.gun), GOSSIP)
        self.board.place(sorted(self.seeds), MINE)
        if self.detector:
            self.detector.reset()

    def in_gun_area(self, r, c):
        return self.level.gun is not None and r <= 10 and c <= 37

    def truths_left(self):
        return self.blocks - self.board.count_fixed(TRUTH)

    def seeds_left(self):
        return self.max_seeds - len(self.seeds)

    def toggle_seed(self, r, c):
        z = self.level.zone
        if not z or not z.contains(r, c) or self.board.fixed[r, c]:
            return False
        if (r, c) in self.seeds:
            self.seeds.discard((r, c))
        elif self.seeds_left() > 0:
            self.seeds.add((r, c))
        else:
            return False
        self.load_start()
        return True

    def can_place_truth(self, r, c):
        lv = self.level
        if not self.blocks or not self.board.inside(r, c):
            return False
        for z in (lv.zone, lv.goal_zone, lv.home_zone, self.spawner.zone if self.spawner else None):
            if z and z.contains(r, c):
                return False
        return not self.in_gun_area(r, c) and self.board.fixed[r, c] != EMPTY_HOUSE

    def toggle_truth(self, r, c):
        if not self.can_place_truth(r, c):
            return False
        if self.board.fixed[r, c] == TRUTH:
            self.board.fixed[r, c] = 0
        elif self.truths_left() > 0:
            self.board.set_fixed(r, c, TRUTH)
        else:
            return False
        return True

    def clear_all(self):
        self.seeds = set()
        self.board.clear_fixed(TRUTH)
        self.load_start()

    def ready(self):
        return self.level.type == 'defend' or len(self.seeds) > 0

    # ---------- simulación ----------
    def step(self):
        """Avanza una generación. Devuelve ('win'|'fail', mensaje) o None."""
        self.events = []
        lv, b = self.level, self.board
        if self.spawner:
            self.spawner.update(b)
        before = b.grid > 0
        births = b.step()
        self.last_births = births
        self.last_deaths = before & (b.grid == 0)
        n = int((births & (b.grid == MINE)).sum())
        if n:
            self.events.append(('births', n))
        return self.check()

    def check(self):
        lv, b = self.level, self.board
        if lv.type == 'survive':
            if not b.count(MINE):
                return 'fail', f'El rumor murió en la generación {b.generation}. Nadie se lo repitió a nadie.'
            if b.generation >= self.gens:
                return 'win', f'Tu rumor sobrevivió {b.generation} generaciones. Ya es parte del pueblo.'
        elif lv.type == 'reach':
            if MINE in b.colors_in(lv.goal_zone):
                return 'win', f'El rumor llegó al palacio en la generación {b.generation}. El rey ya cree que hay un tigre.'
            if not b.count(MINE):
                return 'fail', f'El rumor se apagó en el camino (generación {b.generation}).'
            if b.generation >= self.gens:
                return 'fail', 'El rumor no llegó al palacio a tiempo.'
        elif lv.type in ('reach3', 'final'):
            if lv.type == 'final':
                self.events.append(('danger', b.distance_to(GOSSIP, lv.goal_zone)))
            counted, gossip = self.detector.check(b)
            if counted:
                self.events.append(('arrival', self.detector.arrivals))
                if self.detector.complete():
                    if lv.type == 'final':
                        return 'win', 'La verdad llegó tres veces al palacio antes que el chisme.'
                    return 'win', 'El rey escuchó tu rumor tres veces, de tres voces distintas. Ahora cree que hay un tigre.'
            if lv.type == 'final' and gossip:
                return 'fail', 'Un chisme llegó al palacio antes que la verdad. Como en la historia, el rey ya no quiere recibir a Pang Cong.'
            veces = 'vez' if self.detector.arrivals == 1 else 'veces'
            if not b.count(MINE):
                return 'fail', f'Tu rumor se apagó: el rey solo lo escuchó {self.detector.arrivals} {veces}.'
            if b.generation >= self.gens:
                return 'fail', f'Se acabaron las generaciones: el rey solo lo escuchó {self.detector.arrivals} {veces}.'
        elif lv.type == 'defend':
            if GOSSIP in b.colors_in(lv.home_zone):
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
