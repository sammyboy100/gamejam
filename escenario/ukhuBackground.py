"""Fondo del Ukhu Pacha: la arena del jefe final."""
import json
import os
import pygame
from config import IMG_DIR, GROUND
from layeredBackground import LayeredBackground, FONDOS_DIR


class UkhuBackground:
    """Arena final: la cabeza del Inca en el Ukhu Pacha (las cadenas las dibuja el Fraile encima)."""
    ARENA = os.path.join(FONDOS_DIR, 'ukhu_arena.png')

    def __init__(self):
        if os.path.exists(self.ARENA):
            art = pygame.image.load(self.ARENA).convert()
            art.fill((215, 205, 215), special_flags=pygame.BLEND_RGB_MULT)
            self.offset = (-16, -8)
        else:
            art = pygame.image.load(os.path.join(IMG_DIR, 'cine', 'cine_08_cabeza.png')).convert()
            art.fill((185, 175, 185), special_flags=pygame.BLEND_RGB_MULT)
            self.offset = (-32, -6)
        self.art = art
        meta = json.load(open(os.path.join(FONDOS_DIR, 'fondos.json'), encoding='utf-8'))
        img = pygame.image.load(os.path.join(FONDOS_DIR, 'z2_suelo.png')).convert_alpha()
        img.fill((200, 190, 200), special_flags=pygame.BLEND_RGB_MULT)
        self.ground = (img, pygame.transform.flip(img, True, False))
        self.ground_dy = GROUND - meta['z2_suelo']['surface']

    @staticmethod
    def available():
        return (os.path.exists(os.path.join(IMG_DIR, 'cine', 'cine_08_cabeza.png'))
                and os.path.exists(os.path.join(FONDOS_DIR, 'z2_suelo.png')))

    def draw(self, surface, camera, t):
        surface.blit(self.art, (self.offset[0] + camera.offset[0], self.offset[1] + camera.offset[1]))
        LayeredBackground._tile(surface, self.ground, camera.x + camera.offset[0], self.ground_dy + camera.offset[1])
