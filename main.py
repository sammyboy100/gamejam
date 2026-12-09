"""InCARRY · el Inca que vuelve.
Según la leyenda de Inkarrí, la cabeza del Inca fue enterrada y su cuerpo crece bajo la tierra.
Inkarry despierta, rescata a sus generales y, unidos los tres, enfrentan al falso tigre."""
# /// script
# dependencies = ["numpy"]
# ///
import asyncio
import os
import pygame
import carpetas  # agrega pantallas/, personajes/, enemigos/... al camino de Python
from config import LOW_W, LOW_H, IMG_DIR
from screenManager import ScreenManager
from screenBase import window_size

import sys
# en el navegador un búfer de audio más grande evita cortes cuando un cuadro tarda un poco más
pygame.mixer.pre_init(44100, -16, 2, 2048 if sys.platform == 'emscripten' else 1024)
pygame.init()
# El juego se dibuja a 480x270 y se agranda al mayor tamaño entero que entre en el monitor
# (x3 en Full HD = 1440x810), sin suavizar. El texto se dibuja nítido encima. F11 = pantalla completa.
screen = pygame.display.set_mode(window_size())
pygame.display.set_caption('InCARRY: tres voces hacen un tigre')
icon = os.path.join(IMG_DIR, 'icono.png')
if os.path.exists(icon):
    pygame.display.set_icon(pygame.image.load(icon))



async def main():
    await ScreenManager(screen).playGame()
    pygame.quit()

asyncio.run(main())
