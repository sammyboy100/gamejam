"""Dos mundos a la vez. Con Q, Inkarry pasa del Kay Pacha (los vivos) al Ukhu Pacha (los muertos).
En el Ukhu Pacha todo se ve en dorado y negro, aparecen plataformas y quipus ocultos, los muros de los
vivos no existen y los disparos de los vivos no te alcanzan. Estar ahí gasta Kallpa."""
import numpy as np
import pygame
from config import GOLD

DRAIN = 12          # Kallpa por segundo dentro del Ukhu Pacha
MIN_ENTER = 15      # Kallpa mínima para cruzar
REGEN = 8           # Kallpa por segundo que vuelve sola en el Kay Pacha
REGEN_CAP = 45      # hasta aquí; llenarla del todo exige pelear
TIMEOUT_KNOTS = 12  # lo que cuesta quedarte sin tiempo allá
SWITCH = 0.25       # segundos que dura el cambio de colores

# rampa de colores del mundo de los muertos: de la oscuridad al oro y al hueso
_LUM = np.array([0, 40, 110, 190, 255], dtype=np.float32)
_RAMP = np.array([[6, 3, 8], [40, 18, 12], [150, 96, 36], [226, 176, 80], [255, 236, 190]], dtype=np.float32)


class SpiritWorld:
    def __init__(self):
        self.active = False
        self.k = 0.0                 # 0 = vivos, 1 = muertos (para el cambio suave)
        self.flash = 0.0

    def toggle(self, world):
        p = world.player
        if self.active:
            self.leave(world)
        elif p.kallpa >= MIN_ENTER and p.alive:
            self.active = True
            self.flash = 0.35
            world.sounds.play('cruzar')
            world.particles.burst(p.x, p.y - 24, GOLD, 18, 110)
            world.texts.add('Ukhu Pacha', p.x, p.y - 62, GOLD, 1.2, 11)
        else:
            world.texts.add('falta Kallpa para cruzar', p.x, p.y - 60, (150, 130, 110), 0.9, 8)

    def leave(self, world):
        if self.active:
            self.active = False
            self.flash = 0.25
            world.sounds.play('dash')

    def update(self, dt, world):
        p = world.player
        if self.active:
            p.kallpa = max(0.0, p.kallpa - DRAIN * dt)
            if p.kallpa <= 0 and p.alive:
                self.leave(world)
                self.time_out(world)
            elif not p.alive:
                self.leave(world)
        elif p.alive and p.kallpa < REGEN_CAP:      # nunca te quedas sin poder cruzar
            p.kallpa = min(REGEN_CAP, p.kallpa + REGEN * dt)
        target = 1.0 if self.active else 0.0
        step = dt / SWITCH
        self.k = min(target, self.k + step) if target > self.k else max(target, self.k - step)
        self.flash = max(0.0, self.flash - dt)

    def time_left(self, player):
        """Segundos que te quedan en el Ukhu Pacha (la Kallpa es el reloj)."""
        return player.kallpa / DRAIN

    def time_out(self, world):
        """Se acabó el tiempo de los muertos: te expulsan, pierdes un nudo y quedas aturdido."""
        p = world.player
        p.knots = max(1, p.knots - TIMEOUT_KNOTS)
        p.hurt, p.vy, p.vx = 0.8, -120, 0.0
        p.inv = max(p.inv, 1.0)
        self.flash = 0.35
        world.camera.add_shake(0.5)
        world.sounds.play('hurt')
        world.particles.burst(p.x, p.y - 24, GOLD, 16, 120)
        world.texts.add('el tiempo del Ukhu Pacha se agotó', p.x, p.y - 62, (190, 150, 110), 1.6, 9)

    def realm_ok(self, realm):
        """¿Existe en el mundo actual algo que pertenece a 'vivos', 'muertos' o 'ambos'?"""
        if realm in (None, 'ambos'):
            return True
        return (realm == 'muertos') == self.active

    def apply(self, surface):
        """Pinta la pantalla con la paleta del Ukhu Pacha (en proporción al cambio)."""
        if self.k <= 0 and self.flash <= 0:
            return
        if self.k > 0:
            px = pygame.surfarray.pixels3d(surface)
            rgb = px.astype(np.float32)
            lum = rgb[..., 0] * 0.30 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11
            mapped = np.stack([np.interp(lum, _LUM, _RAMP[:, c]) for c in range(3)], axis=-1)
            px[...] = (rgb * (1 - self.k) + mapped * self.k).astype(np.uint8)
            del px
        if self.flash > 0:
            v = int(180 * self.flash / 0.35)
            glow = pygame.Surface(surface.get_size())
            glow.fill((v, int(v * 0.75), int(v * 0.3)))
            surface.blit(glow, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
