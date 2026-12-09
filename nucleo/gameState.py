"""Estado compartido entre pantallas."""


class GameState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.zone = 0
        self.deaths = 0
        self.time = 0.0
        self.otorongos = 0
        self.won = False
        self.max_deaths = 3
        self.difficulty = 'guerrero'
        self.voices = 1              # 1/3: Inkarry · 2/3: + Rumiñahui · 3/3: + Quisquis
        self.purified = 0            # huacas purificadas
        self.destroyed = 0           # huacas destruidas
        self.quipus = 0              # quipus de memoria encontrados
        self.quipus_total = 0
        self.checkpoint = None       # último tambo encendido en la zona actual
        self.harmony = False         # nivel terminado sin herirse con los aliados: Kallpa llena en el siguiente

    def ending(self):
        """Hay un solo final: el alma del Inca vuelve a la tierra… y la conquista recién empieza."""
        return 'final'
