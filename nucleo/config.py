"""Constantes de InCarry: tamaños, física, paleta andina y rutas."""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # config.py vive en nucleo/
FONT_DIR = os.path.join(BASE_DIR, 'fonts')
DATA_DIR = os.path.join(BASE_DIR, 'data')
IMG_DIR = os.path.join(BASE_DIR, 'imagenes')
CRONICA_DIR = os.path.join(IMG_DIR, 'cronica')
MUSIC_DIR = os.path.join(BASE_DIR, 'music')
SPRITE_DIR = os.path.join(IMG_DIR, 'sprites')    # una subcarpeta por personaje: sprites/inkarry/, sprites/fraile/...
_SPRITE_INDEX = None


def sprite_path(file):
    """Ruta de un dibujo de sprites/ por su nombre, esté en la subcarpeta que esté."""
    global _SPRITE_INDEX
    if _SPRITE_INDEX is None:
        _SPRITE_INDEX = {}
        for folder, _, files in os.walk(SPRITE_DIR):
            for f in files:
                _SPRITE_INDEX.setdefault(f, os.path.join(folder, f))
    return _SPRITE_INDEX.get(file, os.path.join(SPRITE_DIR, file))

# Todo se dibuja en baja resolución y se agranda sin suavizar: así se ve pixel art.
LOW_W, LOW_H = 480, 270
SCALE = 2
WIDTH, HEIGHT = LOW_W * SCALE, LOW_H * SCALE
FPS = 60

GROUND = 231
GRAVITY = 950
JUMP_SPEED = -360
RUN_SPEED = 135

# Paleta: noche andina, piedra, ocre, terracota y un solo grito: carmín de cochinilla
NIGHT = (18, 14, 18)
NIGHT2 = (30, 24, 32)
STONE = (58, 52, 58)
STONE_DARK = (36, 31, 37)
OCHRE = (201, 162, 91)
TERRACOTTA = (168, 67, 42)
BONE = (232, 220, 192)
CARMINE = (176, 18, 44)
CARMINE_LIGHT = (226, 60, 70)
GOLD = (222, 178, 70)
INK = (10, 8, 10)
SHADOW = (24, 19, 24)
