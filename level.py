"""Un acto del modo historia, construido a partir de data/levels.json."""
from zone import Zone
from patternGlider import Glider


class Level:
    def __init__(self, index, data):
        self.index = index
        self.name = data['name']
        self.story = data['story']
        self.goal = data['goal']
        self.tip = data['tip']
        self.type = data['type']               # survive | reach | reach3 | defend | final
        self.seeds = data.get('seeds', 0)      # susurros disponibles
        self.blocks = data.get('blocks', 0)    # desmentidos disponibles
        self.need = data.get('need', 1)        # llegadas necesarias
        self.gens = data['gens']
        self.speed = data['speed']             # generaciones por segundo
        self.danger = data.get('danger', '')
        self.zone = Zone.from_list(data.get('zone'))
        self.goal_zone = Zone.from_list(data.get('goal_zone'))
        self.home_zone = Zone.from_list(data.get('home_zone'))
        self.walls = [tuple(w) for w in data.get('walls', [])]
        self.gun = tuple(data['gun']) if data.get('gun') else None
        self.spawner = data.get('spawner')
        self.hints = [self._expand_hint(h) for h in data.get('hints', [])]
        self.cards = data.get('cards', ['person'])         # figuras que se pueden colocar
        self.glider_dir = data.get('glider_dir', 'dr')     # hacia dónde caminan los planeadores
        self.live = data.get('live')                       # energía para jugar durante la simulación

    @staticmethod
    def _expand_hint(h):
        ghost = [tuple(c) for c in h.get('ghost', [])]
        for r, c, d in h.get('gliders', []):
            ghost += Glider(1, -1 if d == 'dl' else 1).at(r, c)
        return {'text': h['text'], 'ghost': ghost, 'band': h.get('band')}

    def solution(self):
        """Casillas de la última pista (sirve para las pruebas automáticas)."""
        return self.hints[-1]['ghost'] if self.hints else []
