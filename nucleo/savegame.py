"""Partida guardada: en qué zona vas, tus voces y lo que hiciste con huacas y quipus.
Se guarda al empezar cada zona y al anudar un tambo. En la PC va a save.json;
en la versión web, al almacenamiento del navegador (localStorage)."""
import json
import os
import sys
from config import BASE_DIR

PATH = os.path.join(BASE_DIR, 'save.json')
KEY = 'incarry_save'
FIELDS = ('zone', 'voices', 'purified', 'destroyed', 'quipus', 'quipus_total', 'time', 'checkpoint', 'harmony',
          'difficulty', 'max_deaths')


def _web():
    if sys.platform != 'emscripten':
        return None
    try:
        import platform
        return platform.window.localStorage
    except Exception:
        return None


def save(state):
    data = {k: getattr(state, k) for k in FIELDS}
    text = json.dumps(data)
    store = _web()
    try:
        if store is not None:
            store.setItem(KEY, text)
        else:
            with open(PATH, 'w', encoding='utf-8') as f:
                f.write(text)
    except Exception:
        pass


def load():
    store = _web()
    try:
        if store is not None:
            text = store.getItem(KEY)
            return json.loads(text) if text else None
        if os.path.exists(PATH):
            with open(PATH, encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        return None
    return None


def exists():
    return load() is not None


def clear():
    store = _web()
    try:
        if store is not None:
            store.removeItem(KEY)
        elif os.path.exists(PATH):
            os.remove(PATH)
    except Exception:
        pass


def apply(state, data):
    """Carga una partida guardada en el estado (las muertes empiezan de cero)."""
    state.reset()
    for k in FIELDS:
        if k in data:
            setattr(state, k, data[k])
    state.deaths = 0
    import difficulty
    difficulty.set_level(state.difficulty)
    state.voices = max(state.voices, min(3, state.zone + 1))     # llegar a una zona implica tener sus voces
