"""Música que reacciona al combate: mezcla la versión calma y la de pelea."""


class AdaptiveMusic:
    """Dos versiones del mismo tema sonando juntas (calma y pelea).
    El juego sube una y baja la otra según haya enemigos cerca: la música reacciona."""
    def __init__(self, calm, fight=None, volume=0.7):
        self.calm, self.fight = calm, fight
        self.volume = volume
        self.combat = False

    def start(self):
        self.calm.start(15, self.volume)
        if self.fight:
            self.fight.start(14, 0.0)

    def stop(self):
        self.calm.stop()
        if self.fight:
            self.fight.stop()

    def set_combat(self, on):
        if not self.fight:
            return
        self.combat = on
        self.calm.target = self.volume * (0.15 if on else 1.0)
        self.fight.target = self.volume if on else 0.0

    def update(self, dt, duck=1.0):
        self.calm.update(dt, duck)
        if self.fight:
            self.fight.update(dt, duck)
