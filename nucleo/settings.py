"""Opciones del jugador (volumen, pantalla completa). Se guardan en settings.json."""
import json
import os
from config import BASE_DIR

PATH = os.path.join(BASE_DIR, 'settings.json')
DEFAULTS = {'music': 0.6, 'sfx': 0.9, 'fullscreen': False, 'difficulty': 'guerrero'}


class Settings:
    def __init__(self):
        self.values = dict(DEFAULTS)
        try:
            with open(PATH, encoding='utf-8') as f:
                self.values.update({k: v for k, v in json.load(f).items() if k in DEFAULTS})
        except (OSError, ValueError):
            pass

    def __getitem__(self, key):
        return self.values[key]

    def __setitem__(self, key, value):
        self.values[key] = value

    def save(self):
        try:
            with open(PATH, 'w', encoding='utf-8') as f:
                json.dump(self.values, f, indent=1)
        except OSError:
            pass
