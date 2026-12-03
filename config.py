"""Constantes globales del juego (tamaños, colores, rutas)."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE_DIR, 'fonts')
DATA_DIR = os.path.join(BASE_DIR, 'data')
MUSIC_DIR = os.path.join(BASE_DIR, 'music')
IMG_DIR = os.path.join(BASE_DIR, 'imagenes')

WIDTH, HEIGHT = 1280, 720
FPS = 60

# Tablero (el pueblo): 40 x 24 personas
COLS, ROWS = 40, 24
CELL = 24
BOARD_X, BOARD_Y = 22, 92
BOARD_W, BOARD_H = COLS * CELL, ROWS * CELL
PANEL_X = BOARD_X + BOARD_W + 22
PANEL_W = WIDTH - PANEL_X - 18

# Paleta "tinta china"
INK = (27, 26, 23)
PAPER = (239, 230, 210)
PAPER_DARK = (228, 216, 188)
WOOD = (58, 42, 28)
RED = (192, 57, 43)
RED_DARK = (122, 34, 25)
GOLD = (212, 160, 23)
GREY = (119, 115, 107)
DEAD = (168, 152, 122)

# Colores de los rumores (1-4 jugadores, 5 = duda)
STORY_COLORS = {1: RED, 2: (42, 38, 34), 5: GREY}
VERSUS_COLORS = {1: RED, 2: (47, 111, 176), 3: (61, 139, 79), 4: (201, 149, 26), 5: GREY}
VERSUS_NAMES = {1: 'Rojo', 2: 'Azul', 3: 'Verde', 4: 'Dorado'}

STORY_TIME = 300      # 5 minutos para los 5 actos
VERSUS_TIME = 150     # 2:30 por partida
HINT_PENALTY = 10     # segundos que cuesta cada pista
