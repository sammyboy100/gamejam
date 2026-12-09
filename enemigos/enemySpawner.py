"""Crea las oleadas de enemigos cuando el jugador llega a cierto punto (como el spawner del Galaga)."""
from alabardero import Alabardero
from penitente import Penitente
from arcabucero import Arcabucero
from rodelero import Rodelero
from andaDelSanto import AndaDelSanto
from huaca import Huaca
from otorongo import Otorongo
from fraileNegro import FraileNegro
from chasqui import Chasqui
from falsoViracocha import FalsoViracocha
from config import GROUND

SOLDIERS = {'penitente': Penitente, 'alabardero': Alabardero, 'arcabucero': Arcabucero, 'rodelero': Rodelero, 'anda': AndaDelSanto}
OTHERS = {'huaca': Huaca, 'otorongo': Otorongo, 'chasqui': Chasqui}


class EnemySpawner:
    def __init__(self, waves):
        self.waves = waves            # lista de {trigger_x, enemies:[{type,x,y?,corroido?}]}
        self.next = 0

    def update(self, dt, world):
        while self.next < len(self.waves) and world.player.x >= self.waves[self.next]['trigger_x']:
            wave = self.waves[self.next]
            boss = None
            for spec in wave['enemies']:
                enemy = self.make(spec)
                world.enemies.append(enemy)
                if spec.get('alert'):
                    enemy.alert(world, shout=False)
                boss = enemy if wave.get('boss') else boss
            if wave.get('boss') == 'fraile':
                boss = FraileNegro(world.width * 0.62)
                world.enemies.append(boss)
            if boss:
                world.on_boss(wave['boss'], boss)
            self.next += 1

    @staticmethod
    def make(spec):
        y = spec.get('y', GROUND)
        if spec['type'] == 'falsoviracocha':
            return FalsoViracocha(spec['x'])
        if spec['type'] in SOLDIERS:
            e = SOLDIERS[spec['type']](spec['x'], y, corroido=spec.get('corroido', False))
        else:
            e = OTHERS[spec['type']](spec['x'], y)
        import difficulty
        e.max_hp = e.hp = max(1, int(round(e.max_hp * difficulty.get('enemy_hp'))))
        return e

    def done(self, world):
        return self.next >= len(self.waves) and not any(e.alive for e in world.enemies)
