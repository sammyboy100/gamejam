"""Director de ataques: reparte turnos para atacar.
Solo dos enemigos pueden atacar cuerpo a cuerpo a la vez y uno solo puede disparar;
el resto espera rodeando al jugador. Así el combate se siente justo, como en los juegos de acción modernos."""

MAX_MELEE = 2
MAX_RANGED = 1


class AttackDirector:
    def __init__(self):
        self.holders = {'melee': [], 'ranged': []}

    def _clean(self):
        for kind in self.holders:
            self.holders[kind] = [e for e in self.holders[kind] if e.alive and e.token == kind]

    def request(self, enemy, kind='melee'):
        self._clean()
        if enemy.token == kind:
            return True
        import difficulty
        limit = difficulty.get('melee') if kind == 'melee' else MAX_RANGED
        if len(self.holders[kind]) < limit:
            self.holders[kind].append(enemy)
            enemy.token = kind
            return True
        return False

    def release(self, enemy):
        enemy.token = None
        self._clean()

    def attackers(self, kind='melee'):
        self._clean()
        return list(self.holders[kind])
