"""Niveles de dificultad del Modo Historia. Todos duran como máximo 5 minutos."""


class Difficulty:
    def __init__(self, key, name, char, description, clock, hint_penalty, hints, preview,
                 extra_truths, extra_seeds, gens_mult, speed_mult, spawner_every, free_draw=False):
        self.key = key
        self.name = name
        self.char = char                    # carácter chino que la representa
        self.description = description
        self.clock = clock                  # segundos para los 5 actos
        self.hint_penalty = hint_penalty    # segundos que cuesta cada pista
        self.hints = hints                  # ¿hay pistas?
        self.preview = preview              # ¿se ve quién nacerá/olvidará en la siguiente generación?
        self.extra_truths = extra_truths    # desmentidos extra en los actos que los usan
        self.extra_seeds = extra_seeds      # susurros extra
        self.gens_mult = gens_mult          # más (o menos) generaciones de margen
        self.speed_mult = speed_mult        # velocidad de la simulación
        self.spawner_every = spawner_every  # cada cuántas generaciones dispara la chismosa (acto 5)
        self.free_draw = free_draw          # Leyenda: sin cartas de figuras, se dibuja persona por persona


DIFFICULTIES = [
    Difficulty('facil', 'Fácil', '易', ['Ves quién va a creer en la siguiente generación.',
               'Pistas gratis, un desmentido extra y 3 susurros extra.', 'Más generaciones y simulación más lenta.'],
               clock=300, hint_penalty=0, hints=True, preview=True, extra_truths=1, extra_seeds=3,
               gens_mult=1.5, speed_mult=0.75, spawner_every=20),
    Difficulty('medio', 'Medio', '中', ['Ves quién va a creer en la siguiente generación.',
               'Cada pista cuesta 5 segundos.', 'Un poco más de generaciones de margen.'],
               clock=300, hint_penalty=5, hints=True, preview=True, extra_truths=0, extra_seeds=0,
               gens_mult=1.25, speed_mult=0.9, spawner_every=16),
    Difficulty('dificil', 'Difícil', '难', ['Sin vista previa: tienes que pensar las reglas.',
               'Cada pista cuesta 10 segundos.', 'Las generaciones justas.'],
               clock=300, hint_penalty=10, hints=True, preview=False, extra_truths=0, extra_seeds=0,
               gens_mult=1.0, speed_mult=1.0, spawner_every=16),
    Difficulty('leyenda', 'Leyenda', '神', ['Sin vista previa, sin pistas y sin cartas de figuras:',
               'dibujas a cada persona tú mismo.', 'Solo 3:30 para los 5 actos y simulación más rápida.'],
               clock=210, hint_penalty=0, hints=False, preview=False, extra_truths=0, extra_seeds=0,
               gens_mult=1.0, speed_mult=1.2, spawner_every=14, free_draw=True),
]


def get(key):
    for d in DIFFICULTIES:
        if d.key == key:
            return d
    return DIFFICULTIES[1]
