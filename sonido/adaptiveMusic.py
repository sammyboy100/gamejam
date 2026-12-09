"""Música que reacciona al combate: mezcla la versión calma y la de pelea."""
import sys

# En el navegador (pygbag) dos pistas largas sonando a la vez se desfasan: cada una avanza a su ritmo
# y al rato suenan corridas. Ahí se toca una sola a la vez y se cambia con un fundido corto.
WEB = sys.platform == 'emscripten'
CALM_AFTER = 4.0       # segundos sin enemigos cerca antes de volver a la versión calma (solo web)


class AdaptiveMusic:
    """Dos versiones del mismo tema sonando juntas (calma y pelea).
    El juego sube una y baja la otra según haya enemigos cerca: la música reacciona."""
    def __init__(self, calm, fight=None, volume=0.7):
        self.calm, self.fight = calm, fight
        self.volume = volume
        self.combat = False
        self.want = False
        self.quiet = 0.0

    def start(self):
        self.calm.start(15, self.volume)
        if self.fight and not WEB:
            self.fight.start(14, 0.0)

    def stop(self):
        self.calm.stop()
        if self.fight:
            self.fight.stop()

    def set_combat(self, on):
        if not self.fight:
            return
        if WEB:
            self.want = on              # el cambio se hace en update, con un margen para no saltar a cada rato
            return
        self.combat = on
        self.calm.target = self.volume * (0.15 if on else 1.0)
        self.fight.target = self.volume if on else 0.0

    def _web_switch(self, dt):
        self.quiet = 0.0 if self.want else self.quiet + dt
        if self.want and not self.combat:
            self.combat = True
            self.calm.stop(400)
            self.fight.start(14, self.volume)
        elif self.combat and self.quiet >= CALM_AFTER:
            self.combat = False
            self.fight.stop(600)
            self.calm.start(15, self.volume)

    def update(self, dt, duck=1.0):
        if WEB and self.fight:
            self._web_switch(dt)
        self.calm.update(dt, duck)
        if self.fight:
            self.fight.update(dt, duck)
