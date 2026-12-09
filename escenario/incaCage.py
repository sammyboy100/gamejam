"""La jaula del Ukhu Pacha: el Fraile Negro encerró aquí el alma del Inca (su illa), una llama dorada
que no deja de latir, para beber su poder. La cabeza, encadenada, es la gran piedra del fondo.
Cuelga de cadenas sobre la arena, fuera del camino de la pelea. Al vencer al Fraile la jaula estalla y el
alma vuela de vuelta a la cabeza y se hunde en la tierra, como cuenta el mito de Inkarry."""
import pygame
import math
from config import GROUND, GOLD, BONE
from effectSheet import EffectSheet

LIFT = 74               # la jaula cuelga a esta altura sobre el suelo
HEAD_Y = -36 - LIFT     # altura del centro de la jaula sobre el suelo
SOUL_FLIGHT = 1.8       # segundos que tarda el alma en volver a la cabeza
HEAD_TARGET = (165, 112)   # dónde está la frente de la gran cabeza del fondo (arena del Ukhu Pacha)


class IncaCage:
    def __init__(self, x):
        self.x = x
        self.back = EffectSheet.get('jaula_atras')
        self.front = EffectSheet.get('jaula_delante')
        self.soul = EffectSheet.get('alma_inca')
        self.broken = False
        self.free_t = 0.0
        self.arrived = False

    def soul_pos(self):
        """Dónde está el alma: en la jaula, o volando en arco hacia la cabeza."""
        x0, y0 = self.x, GROUND - LIFT - 20
        if not self.broken:
            return x0, y0
        k = min(1.0, self.free_t / SOUL_FLIGHT)
        e = k * k * (3 - 2 * k)
        x1, y1 = HEAD_TARGET
        x = x0 + (x1 - x0) * e
        y = y0 + (y1 - y0) * e - math.sin(k * math.pi) * 60      # sube en arco
        return x, y

    def update(self, dt, world):
        boss = world.boss
        if not self.broken and boss is not None and not boss.alive:
            self.broken = True                     # cae el Fraile: la jaula estalla
            world.particles.burst(self.x, GROUND + HEAD_Y, (200, 80, 220), 30, 170)
            world.particles.burst(self.x, GROUND + HEAD_Y, GOLD, 24, 140)
            world.particles.burst(self.x, GROUND + HEAD_Y, BONE, 12, 110)
            world.camera.add_shake(0.3)
            world.sounds.play('quiebre')
            world.effects.play('rayo_jefe', self.x, GROUND)
            self.fall_y = 0.0
        if self.broken:
            self.free_t += dt
            x, y = self.soul_pos()
            if not self.arrived:
                world.particles.burst(x, y, GOLD, 2, 30)          # estela dorada
            if self.free_t >= SOUL_FLIGHT and not self.arrived:  # el alma vuelve a su cabeza
                self.arrived = True
                world.effects.play('resurreccion', HEAD_TARGET[0], GROUND, speed=1.1)
                world.particles.burst(x, y, GOLD, 40, 160)
                world.particles.burst(x, y, BONE, 16, 110)
                world.camera.add_shake(0.5)
                world.sounds.play('pututu')
                world.texts.add('el alma del Inca vuelve a la tierra', HEAD_TARGET[0], HEAD_TARGET[1] - 40, GOLD, 3.0, 13)

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, GROUND - LIFT)
        sway = int(math.sin(t * 0.9) * 1.5)
        if not self.broken:                      # las cadenas que la sostienen desde el techo
            top = sy - 40
            for dx in (-7, 7):
                for y in range(0, top, 3):
                    c = (58, 46, 52) if (y // 3) % 2 else (88, 72, 70)
                    surface.fill(c, (sx + dx + sway * y // max(1, top), y, 1, 2))
            sx += sway
            self.back.draw_screen(surface, sx, sy, t)
        if not self.arrived:
            x, y = self.soul_pos()
            px, py = camera.to_screen(x, y)
            if not self.broken:
                px += sway
            bob = 0 if self.broken else int(math.sin(t * 1.6) * 2)
            self.soul.draw_screen(surface, px, py + bob, t)
        if not self.broken:
            self.front.draw_screen(surface, sx, sy, t)
