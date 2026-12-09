"""Niveles de dificultad. Cada uno cambia cuánto duelen los golpes, la vida de los enemigos,
cuántos atacan a la vez, cuánta Kallpa ganas y cuántas vidas tienes en la historia."""

LEVELS = [
    {'id': 'aprendiz', 'name': 'Aprendiz del quipu',
     'desc': 'Para vivir la historia: los golpes duelen la mitad, los enemigos caen antes y tienes 6 vidas.',
     'damage': 0.5, 'enemy_hp': 0.7, 'melee': 1, 'kallpa': 1.5, 'deaths': 6, 'coca_drop': 0.45},
    {'id': 'guerrero', 'name': 'Guerrero del camino',
     'desc': 'La experiencia pensada para InCarry: 3 vidas.',
     'damage': 1.0, 'enemy_hp': 1.0, 'melee': 2, 'kallpa': 1.0, 'deaths': 3, 'coca_drop': 0.3},
    {'id': 'otorongo', 'name': 'Garra de otorongo',
     'desc': 'Enemigos más duros y hasta tres atacan juntos. Menos Kallpa, 2 vidas.',
     'damage': 1.4, 'enemy_hp': 1.3, 'melee': 3, 'kallpa': 0.85, 'deaths': 2, 'coca_drop': 0.2},
    {'id': 'leyenda', 'name': 'Leyenda de Inkarrí',
     'desc': 'Una sola vida. Cada golpe pesa el doble. Solo para quien conoce el camino.',
     'damage': 2.0, 'enemy_hp': 1.5, 'melee': 3, 'kallpa': 0.7, 'deaths': 1, 'coca_drop': 0.12},
]
BY_ID = {lv['id']: lv for lv in LEVELS}
DEFAULT = 'guerrero'
current = BY_ID[DEFAULT]


def set_level(level_id):
    global current
    current = BY_ID.get(level_id, BY_ID[DEFAULT])
    return current


def get(key):
    return current[key]
