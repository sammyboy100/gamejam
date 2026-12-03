"""Detecta cuándo un rumor llega a una zona (palacio o casa). Equivale al collisionDetector del Galaga."""


class ArrivalDetector:
    def __init__(self, zone, need=1, cooldown=6):
        self.zone = zone
        self.need = need
        self.cooldown = cooldown
        self.arrivals = 0
        self.timer = 0

    def reset(self):
        self.arrivals = 0
        self.timer = 0

    def check(self, board, mine=1, enemy=2):
        """Revisa la zona tras una generación.
        Devuelve (nueva_llegada_mia, llego_el_enemigo). Vacía la zona: el rey ya escuchó."""
        self.timer -= 1
        colors = board.take_zone(self.zone)
        counted = False
        if mine in colors and self.timer <= 0:
            self.arrivals += 1
            self.timer = self.cooldown
            counted = True
        return counted, enemy in colors

    def complete(self):
        return self.arrivals >= self.need
