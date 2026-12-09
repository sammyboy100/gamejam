"""Lámina de combos y técnicas de Inkarry: se abre desde la pausa."""
import pygame
import fonts
from config import LOW_W, LOW_H, BONE, OCHRE, GOLD, CARMINE

# (nombre, teclas, qué hace)
COMBOS = [
    ('Latigazo', 'J  J  J', 'tres golpes seguidos: el tercero pega doble'),
    ('Embestida', 'K  luego  J', 'esquivas y sales disparado con el látigo'),
    ('Golpe de cóndor', 'en el aire  S + J', 'caes en picada; la onda golpea a todos'),
    ('Parry', 'O  justo a tiempo', 'cubrirte en el último instante aturde'),
    ('Penitencia', 'E', 'remata a un enemigo aturdido (deja coca)'),
    ('Golpe de Inti', 'L', 'con la Kallpa llena'),
    ('Rugido del Otorongo', 'L', 'con las tres voces y la Kallpa llena'),
    ('Honda de Rumiñahui', 'U', 'lluvia de piedras (cuidado: también te golpea)'),
    ('Maza de Quisquis', 'I', 'rompe escudos y aturde'),
    ('Ukhu Pacha', 'Q', 'cruzas al mundo de los muertos (gasta Kallpa)'),
    ('Mascar coca', 'H', 'recupera vida; te deja expuesto un momento'),
]


def draw(surface):
    veil = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
    veil.fill((8, 6, 8, 235))
    surface.blit(veil, (0, 0))
    fonts.text(surface, 'Combos y técnicas', BONE, 22, (LOW_W // 2, 22), 'center')
    pygame.draw.line(surface, OCHRE, (LOW_W // 2 - 90, 36), (LOW_W // 2 + 90, 36), 1)
    for cx in (LOW_W // 2 - 94, LOW_W // 2, LOW_W // 2 + 94):
        pygame.draw.polygon(surface, OCHRE, [(cx, 33), (cx + 3, 36), (cx, 39), (cx - 3, 36)])
    y = 48
    for name, keys, what in COMBOS:
        fonts.text(surface, name, GOLD, 12, (24, y), 'midleft')
        fonts.text(surface, keys, BONE, 11, (176, y), 'midleft')
        fonts.text(surface, what, (170, 150, 128), 10, (262, y), 'midleft')
        pygame.draw.line(surface, (48, 34, 28), (24, y + 9), (LOW_W - 24, y + 9), 1)
        y += 18
    fonts.text(surface, '[ENTER] o [ESC] volver', CARMINE, 10, (LOW_W // 2, LOW_H - 10), 'center')
