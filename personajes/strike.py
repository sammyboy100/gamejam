"""Un golpe de Rumiñahui o Quisquis: primero avisa con un círculo dorado y luego cae."""


class Strike:
    """Un golpe aliado: avisa, cae y daña lo que está en su radio."""
    def __init__(self, x, radius, damage, kind, delay=0.0):
        self.x, self.radius, self.damage, self.kind = x, radius, damage, kind
        self.t = -delay
        self.done = False

    def hits(self, entity):
        return abs(entity.x - self.x) <= self.radius + entity.w / 2
