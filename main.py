"""Rumor Vivo · 三人成虎 (Tres personas hacen un tigre).
Juego de la Vida de Conway + la fábula china. Proyecto Game Jam en PyGame."""
import os
import pygame
from config import WIDTH, HEIGHT, IMG_DIR
from screenManager import ScreenManager

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rumor Vivo - Tres personas hacen un tigre")
icon_path = os.path.join(IMG_DIR, 'icono.png')
if os.path.exists(icon_path):
    pygame.display.set_icon(pygame.image.load(icon_path))

screenManager = ScreenManager(screen)
screenManager.playGame()
pygame.quit()
