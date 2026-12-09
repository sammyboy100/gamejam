"""Ilustraciones de las cinemáticas.

Si en imagenes/cronica/ están los dibujos de Felipe Guamán Poma de Ayala (Nueva corónica y buen
gobierno, 1615, dominio público), se cargan y se convierten a la paleta del juego: tinta sobre papel
ocre, pixelado. Si no están, se dibuja una escena con el mismo estilo para que el juego funcione igual."""
import math
import os
import random
import numpy as np
import pygame
from config import CRONICA_DIR
from config import FONT_DIR

PAPER = (206, 178, 128)
PAPER_DARK = (166, 132, 90)
SEPIA = (96, 64, 48)
INKC = (28, 18, 16)
RED = (150, 28, 36)
RAMP = np.array([INKC, SEPIA, PAPER_DARK, PAPER], dtype=np.float32)

W, H = 520, 260       # tamaño de cada ilustración (más grande que el marco, para el paneo)
_cache = {}


def _from_file(name):
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        path = os.path.join(CRONICA_DIR, name + ext)
        if os.path.exists(path):
            try:
                return pygame.image.load(path)
            except pygame.error:
                return None
    return None


def stylize(image):
    """Escala a baja resolución y pasa a 4 tonos: tinta, sepia, papel oscuro y papel."""
    iw, ih = image.get_size()
    scale = max(W / iw, H / ih)
    img = pygame.transform.smoothscale(image.convert(), (max(W, int(iw * scale)), max(H, int(ih * scale))))
    arr = pygame.surfarray.array3d(img).astype(np.float32)
    lum = arr @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    lo, hi = np.percentile(lum, 3), np.percentile(lum, 97)
    lum = np.clip((lum - lo) / max(1.0, hi - lo), 0, 1)
    # tramado ordenado 2x2: da textura de grabado
    bayer = np.array([[0.0, 0.5], [0.75, 0.25]], dtype=np.float32)
    tile = np.tile(bayer, (lum.shape[0] // 2 + 1, lum.shape[1] // 2 + 1))[:lum.shape[0], :lum.shape[1]]
    idx = np.clip((lum * 3 + (tile - 0.4) * 0.6).round(), 0, 3).astype(int)
    out = RAMP[idx]
    # el color rojo original (sangre, tocapus) se conserva como acento
    red_mask = (arr[..., 0] > 120) & (arr[..., 0] > arr[..., 1] * 1.5) & (arr[..., 0] > arr[..., 2] * 1.5)
    out[red_mask] = RED
    surf = pygame.surfarray.make_surface(out.astype(np.uint8))
    return surf


def get(name):
    if name not in _cache:
        img = _from_file(name)
        _cache[name] = (stylize(img), True) if img else (procedural(name), False)
    return _cache[name][0]


def is_real(name):
    get(name)
    return _cache[name][1]


# ------------------------------------------------------------------ escenas de respaldo
def _paper(seed):
    rnd = random.Random(seed)
    s = pygame.Surface((W, H))
    s.fill(PAPER)
    for _ in range(1400):
        x, y = rnd.randrange(W), rnd.randrange(H)
        s.set_at((x, y), PAPER_DARK)
    for _ in range(60):
        x, y = rnd.randrange(W), rnd.randrange(H)
        pygame.draw.circle(s, PAPER_DARK, (x, y), rnd.randint(1, 3))
    return s


def _person(s, x, y, size=1.0, face=1, hat=False, cross=False, kneel=False, cape=SEPIA):
    """Figura al estilo de Guamán Poma: cuerpo trapezoidal, cabeza redonda, trazos de tinta."""
    h = int(46 * size)
    top = y - (h * 0.7 if kneel else h)
    body = [(x - 9 * size, y - (0 if not kneel else h * 0.25)), (x + 9 * size, y - (0 if not kneel else h * 0.25)),
            (x + 6 * size, top + 12 * size), (x - 6 * size, top + 12 * size)]
    pygame.draw.polygon(s, cape, body)
    pygame.draw.polygon(s, INKC, body, 1)
    for k in range(3):   # tocapus del unku
        pygame.draw.rect(s, INKC, (x - 6 * size + k * 4 * size, top + 24 * size, 3 * size, 3 * size), 1)
    pygame.draw.circle(s, PAPER, (int(x), int(top + 6 * size)), int(6 * size))
    pygame.draw.circle(s, INKC, (int(x), int(top + 6 * size)), int(6 * size), 1)
    s.set_at((int(x + face * 2 * size), int(top + 5 * size)), INKC)
    if hat:   # casco de conquistador
        pygame.draw.arc(s, INKC, (x - 8 * size, top - 4 * size, 16 * size, 12 * size), 0, math.pi, 2)
        pygame.draw.line(s, INKC, (x - 10 * size, top + 2 * size), (x + 10 * size, top + 2 * size), 1)
    if not kneel:
        pygame.draw.line(s, INKC, (x - 4 * size, y), (x - 5 * size, y + 8 * size), 2)
        pygame.draw.line(s, INKC, (x + 4 * size, y), (x + 5 * size, y + 8 * size), 2)
    if cross:
        cx = x + face * 14 * size
        pygame.draw.line(s, INKC, (cx, top - 4 * size), (cx, top + 26 * size), 2)
        pygame.draw.line(s, INKC, (cx - 6 * size, top + 4 * size), (cx + 6 * size, top + 4 * size), 2)
    return top


def _quipu(s, x, y, length, cords=9, red_every=3):
    pygame.draw.line(s, INKC, (x, y), (x + length, y), 3)
    rnd = random.Random(x)
    step = length / cords
    for i in range(cords):
        cx = x + step * (i + 0.5)
        l = rnd.randint(40, 80)
        col = RED if i % red_every == 0 else INKC
        pygame.draw.line(s, col, (cx, y), (cx + rnd.randint(-4, 4), y + l), 2)
        for k in range(rnd.randint(1, 4)):
            pygame.draw.circle(s, INKC, (int(cx), int(y + 12 + k * 14 + rnd.randint(0, 5))), 3)


def _mountains(s, base, seed, color=PAPER_DARK):
    rnd = random.Random(seed)
    pts = [(0, base)]
    x = 0
    while x < W:
        pts.append((x, base - rnd.randint(30, 90)))
        x += rnd.randint(40, 80)
    pts.append((W, base))
    pygame.draw.polygon(s, color, pts)
    pygame.draw.lines(s, INKC, False, pts, 1)


def _frame_title(s, text):
    font = pygame.font.Font(os.path.join(FONT_DIR, 'PirataOne-Regular.ttf'), 18)
    img = font.render(text, False, INKC)
    s.blit(img, img.get_rect(midtop=(W // 2, 6)))


def procedural(name):
    s = _paper(hash(name) % 1000)
    if name == 'quipucamayoc':
        _mountains(s, 220, 3)
        _person(s, 200, 222, 2.2, face=1)
        _quipu(s, 230, 104, 180)
        for i, x in enumerate((420, 460, 495)):
            _person(s, x, 228, 0.8, face=-1, kneel=True)
        _frame_title(s, 'CONTADOR MAIOR, QUIPOCAMAIOC')
    elif name == 'chasqui':
        _mountains(s, 170, 5)
        pts = [(0, 250), (120, 210), (60, 190), (230, 170), (170, 150), (380, 140), (520, 130)]
        pygame.draw.lines(s, SEPIA, False, pts, 8)
        pygame.draw.lines(s, INKC, False, pts, 1)
        for x, y in ((150, 212), (300, 168)):
            _person(s, x, y, 1.3, face=1)
            pygame.draw.circle(s, PAPER, (x + 16, y - 50), 6)          # pututu
            pygame.draw.circle(s, INKC, (x + 16, y - 50), 6, 1)
        pygame.draw.rect(s, SEPIA, (430, 98, 40, 30))                   # tambo
        pygame.draw.rect(s, INKC, (430, 98, 40, 30), 1)
        pygame.draw.polygon(s, PAPER_DARK, [(424, 98), (450, 80), (476, 98)])
        _frame_title(s, 'CHASQUI, CORREO MAIOR')
    elif name == 'barcos':
        for y in range(150, H, 10):
            for x in range(0, W, 24):
                pygame.draw.arc(s, SEPIA, (x + (y // 10 % 2) * 12, y, 24, 10), 0, math.pi, 1)
        for i, x in enumerate((120, 270, 400)):
            bx, by = x, 160 + i * 8
            pygame.draw.polygon(s, SEPIA, [(bx - 50, by), (bx + 50, by), (bx + 36, by + 20), (bx - 36, by + 20)])
            pygame.draw.polygon(s, INKC, [(bx - 50, by), (bx + 50, by), (bx + 36, by + 20), (bx - 36, by + 20)], 1)
            pygame.draw.line(s, INKC, (bx, by), (bx, by - 90), 2)
            sail = pygame.Rect(bx - 28, by - 82, 56, 50)
            pygame.draw.rect(s, PAPER, sail)
            pygame.draw.rect(s, INKC, sail, 1)
            pygame.draw.line(s, RED, (bx, by - 76), (bx, by - 40), 3)
            pygame.draw.line(s, RED, (bx - 14, by - 64), (bx + 14, by - 64), 3)
        _frame_title(s, 'LA MAR DEL SUR')
    elif name == 'huaca':
        _mountains(s, 200, 9)
        idol = [(240, 210), (280, 210), (290, 80), (230, 80)]
        pygame.draw.polygon(s, SEPIA, idol)
        pygame.draw.polygon(s, INKC, idol, 2)
        for k in range(16):
            a = k * math.tau / 16
            pygame.draw.line(s, INKC, (260 + math.cos(a) * 44, 100 + math.sin(a) * 44),
                             (260 + math.cos(a) * 60, 100 + math.sin(a) * 60), 1)
        pygame.draw.rect(s, RED, (245, 110, 8, 5))
        pygame.draw.rect(s, RED, (267, 110, 8, 5))
        for i, x in enumerate((60, 110, 160, 360, 410, 460)):
            _person(s, x, 236, 0.9, face=1 if x < 260 else -1, kneel=True)
        _frame_title(s, 'IDOLOS I UACAS')
    elif name == 'cajamarca':
        _mountains(s, 160, 11)
        pygame.draw.rect(s, PAPER_DARK, (0, 160, W, 100))
        pygame.draw.line(s, INKC, (0, 160), (W, 160), 1)
        litter = pygame.Rect(80, 150, 110, 18)                          # anda del Inca
        pygame.draw.rect(s, SEPIA, litter)
        pygame.draw.rect(s, INKC, litter, 1)
        _person(s, 135, 150, 1.4, face=1, cape=RED)
        for x in (90, 180):
            _person(s, x, 210, 1.0, face=1)
        for i, x in enumerate((330, 380, 430)):
            _person(s, x, 214, 1.4, face=-1, hat=True, cross=(i == 0), kneel=(i == 1))
        _frame_title(s, 'CAXAMARCA, 1532')
    pygame.draw.rect(s, INKC, (0, 0, W, H), 2)
    return s
