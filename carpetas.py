"""Las carpetas del código. main.py (y las pruebas) importan este archivo primero:
así cada clase sigue en su propio archivo y se importa igual que siempre (from soldier import Soldier)."""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
CARPETAS = ['nucleo', 'pantallas', 'personajes', 'enemigos', 'jefes', 'escenario', 'interfaz', 'sonido', 'efectos']

for carpeta in CARPETAS:
    ruta = os.path.join(BASE, carpeta)
    if ruta not in sys.path:
        sys.path.insert(0, ruta)
