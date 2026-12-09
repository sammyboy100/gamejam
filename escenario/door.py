"""Puerta de salida de cada zona. Cerrada mientras quedan enemigos; al limpiar la zona se abre con
un destello dorado, polvo y el pututu. En la última zona es un portal de luz que aparece al vencer al jefe."""
import math
import os
import pygame
import fonts
from config import GROUND, GOLD, BONE, INK, IMG_DIR

DOOR_DIR = os.path.join(IMG_DIR, 'puertas')
OPEN_TIME = 0.9


def _load(name):
    path = os.path.join(DOOR_DIR, name + '.png')
    if os.path.exists(path) and pygame.display.get_surface():
        try:
            return pygame.image.load(path).convert_alpha()
        except pygame.error:
            return None
    return None


class Door:
    def __init__(self, x, kind):
        self.x = x
        self.kind = kind            # 'puerta1', 'puerta2' o 'portal'
        self.is_open = False
        self.t_open = 0.0
        if kind == 'portal':
            self.closed_img = None
            self.open_img = _load('portal_inti')
        elif kind == 'cueva':                      # la boca del Ukhu Pacha: siempre ahí, se entra al limpiar la zona
            self.closed_img = self.open_img = _load('cueva')
        else:
            self.closed_img = _load(kind + '_cerrada')
            self.open_img = _load(kind + '_abierta')

    def open(self, world):
        if self.is_open:
            return
        self.is_open = True
        self.t_open = 0.0
        world.sounds.play('pututu')
        world.sounds.stinger('general', 'bell')
        world.camera.add_shake(0.3)
        for k in range(3):
            world.particles.burst(self.x, GROUND - 30 - k * 15, GOLD, 14, 120, up=40)
        world.texts.add('el camino se abre', self.x, GROUND - 100, GOLD, 2.2, 11)

    def update(self, dt):
        if self.is_open:
            self.t_open += dt

    def touching(self, player):
        return self.is_open and self.t_open > OPEN_TIME * 0.6 and abs(player.x - self.x) < 16

    def draw(self, surface, camera, t):
        sx, sy = camera.to_screen(self.x, GROUND)
        if not self.is_open and self.kind == 'portal':
            return                                   # el portal aún no existe
        k = min(1.0, self.t_open / OPEN_TIME) if self.is_open else 0.0
        if self.kind == 'cueva':
            self._draw_cave(surface, sx, sy, t, k)
            return
        img = self.open_img if self.is_open else self.closed_img
        if img is None:
            self._draw_simple(surface, sx, sy, t)
            return
        if self.kind == 'portal':                    # el portal nace desde el suelo y flota
            h = int(img.get_height() * k) or 1
            piece = pygame.transform.scale(img, (img.get_width(), h))
            bob = int(math.sin(t * 2) * 2)
            surface.blit(piece, piece.get_rect(midbottom=(sx, sy + bob)))
        else:
            if self.is_open and k < 1 and self.closed_img:     # la puerta cerrada se desvanece
                old = self.closed_img.copy()
                old.set_alpha(int(255 * (1 - k)))
                surface.blit(old, old.get_rect(midbottom=(sx, sy)))
                new = img.copy()
                new.set_alpha(int(255 * k))
                surface.blit(new, new.get_rect(midbottom=(sx, sy)))
            else:
                surface.blit(img, img.get_rect(midbottom=(sx, sy)))
        if self.is_open:
            if k < 1:                                         # destello que tapa el cambio
                a = math.sin(k * math.pi)
                flash = pygame.Surface((70, 100))
                pygame.draw.ellipse(flash, (int(200 * a), int(160 * a), int(70 * a)), flash.get_rect())
                surface.blit(flash, flash.get_rect(midbottom=(sx, sy + 6)), special_flags=pygame.BLEND_RGB_ADD)
            glow = 0.5 + 0.5 * math.sin(t * 3)                # luz que late: ¡pasa por aquí!
            halo = pygame.Surface((26, 44))
            v = 18 + 22 * glow
            pygame.draw.ellipse(halo, (int(v * 1.4), int(v), int(v * 0.4)), halo.get_rect())
            surface.blit(halo, halo.get_rect(midbottom=(sx, sy - 2)), special_flags=pygame.BLEND_RGB_ADD)
            if k >= 1 and int(t * 2) % 2:
                fonts.text(surface, 'entrar', GOLD, 10, (sx, sy - 100 if self.kind != 'portal' else sy - 108), 'center')

    def _draw_cave(self, surface, sx, sy, t, k):
        """Boca de cueva: roca negra recortada contra el atardecer, con un resplandor morado adentro
        que late más fuerte cuando ya se puede entrar."""
        glow = (0.35 + 0.65 * k) * (0.7 + 0.3 * math.sin(t * 2.2))
        inner = pygame.Surface((60, 80))            # resplandor suave: anillos que se apagan hacia afuera
        for i in range(6):
            k2 = (i + 1) / 6
            v = int(46 * glow * k2)
            r = inner.get_rect().inflate(-int(48 * k2), -int(64 * k2))
            pygame.draw.ellipse(inner, (int(v * 1.1), int(v * 0.35), int(v * 1.4)), r)
        inner.set_colorkey(None)
        if self.img_ok():                          # dibujo de Flow: la boca está a 404 px del borde izquierdo y su piso a 240
            img = self.open_img
            surface.blit(img, (sx - 404, sy - 240))
            surface.blit(inner, inner.get_rect(midbottom=(sx + 4, sy - 6)), special_flags=pygame.BLEND_RGB_ADD)
        else:
            rock = (12, 7, 12)
            pygame.draw.polygon(surface, rock, [(sx - 70, sy), (sx - 58, sy - 70), (sx - 30, sy - 112), (sx + 8, sy - 128),
                                                (sx + 50, sy - 116), (sx + 80, sy - 84), (sx + 96, sy), ])
            mouth = [(sx - 26, sy), (sx - 22, sy - 54), (sx - 6, sy - 74), (sx + 16, sy - 70), (sx + 28, sy - 48), (sx + 30, sy)]
            pygame.draw.polygon(surface, (4, 2, 6), mouth)
            surface.blit(inner, inner.get_rect(midbottom=(sx + 2, sy - 2)), special_flags=pygame.BLEND_RGB_ADD)
            for i in range(-20, 30, 9):                # raíces y cadenas que cuelgan de la boca
                ln = 10 + (i * 7) % 14
                pygame.draw.line(surface, rock, (sx + i, sy - 70 + abs(i) // 3), (sx + i + 1, sy - 70 + abs(i) // 3 + ln), 1)
        if self.is_open and k >= 1 and int(t * 2) % 2:
            fonts.text(surface, 'entrar', GOLD, 10, (sx, sy - 92), 'center')

    def img_ok(self):
        return self.open_img is not None

    def _draw_simple(self, surface, sx, sy, t):
        color = GOLD if self.is_open else (90, 80, 76)
        pts = [(sx - 12, sy), (sx + 12, sy), (sx + 8, sy - 40), (sx - 8, sy - 40)]
        pygame.draw.polygon(surface, INK, pts)
        pygame.draw.polygon(surface, color, pts, 1)
