"""Arcabucero: se queda lejos, apunta y dispara a la altura del pecho (hay que agacharse).
Si te le acercas mucho, retrocede; si no puede, te golpea con la culata."""
import pygame
from soldier import Soldier, STEEL, STEEL_DARK
from config import CARMINE_LIGHT, GOLD, GROUND


class Arcabucero(Soldier):
    max_hp = 3
    sight = 260
    reach = 26
    speed = 40
    sprite_name = 'arcabucero'     # soldado español
    cursed_sprite = 'diablo'       # con oro maldito: el Diablo Arcabucero
    shouts_alert = ['¡Fuego a discreción!', '¡Allí, apuntad!', '¡Un indio!']
    aim_time = 0.9
    reload_time = 2.2
    keep_min, keep_max = 120, 230

    def update(self, dt, player, world):
        dx = player.x - self.x
        adx, toward = abs(dx), (1 if dx > 0 else -1)
        s = self.state
        if s in ('chase', 'wait') and self.aware:
            if adx < 46 and abs(player.y - self.y) < 30:
                super().update(dt, player, world)         # muy cerca: culatazo (ataque normal)
                return
            if adx < self.keep_min:                        # mantener la distancia
                self.vx, self.face = -toward * self.speed, toward
                self.timer -= dt
                self.physics(dt, world.platforms, world.width)
                return
            if adx <= self.keep_max and abs(player.y - self.y) < 24 and self.can_see(player):
                if world.director.request(self, 'ranged'):
                    self.token_kind = 'ranged'
                    self.set_state('aim', self.aim_time)
                    self.vx = 0
                    self.physics(dt, world.platforms, world.width)
                    return
        if s == 'aim':
            self.timer -= dt
            self.flash -= dt
            self.face, self.vx = toward, 0
            if self.timer <= 0:
                if self.sprites.available():
                    world.bullets.shoot_high(self.x + self.face * self.muzzle_dx(), self.face, 260, y=self.y - 44)
                else:
                    world.bullets.shoot_high(self.x + self.face * 30, self.face, 260, y=self.y - 40)
                self.fired = 0.3
                world.sounds.play('hit')
                world.camera.add_shake(0.12)
                world.particles.burst(self.x + self.face * 18, self.y - 50, (200, 190, 170), 8, 60, up=20)
                self.set_state('recover', self.reload_time)
            self.physics(dt, world.platforms, world.width)
            return
        if s == 'recover' and self.token_kind == 'ranged':
            self.timer -= dt
            self.vx *= 0.8
            if self.timer <= 0:
                world.director.release(self)
                self.token_kind = 'melee'
                self.set_state('chase')
            self.physics(dt, world.platforms, world.width)
            return
        super().update(dt, player, world)

    def muzzle_dx(self):
        """Distancia de la boca del arma a los pies, según el dibujo de la pose de apuntar."""
        m = self.sprites.meta.get('preparar')
        return (m['w'] - m['ax'] - 4) if m else 34

    def pose(self):
        if getattr(self, 'fired', 0) > 0:
            return 'atacar'
        return super().pose()

    def draw(self, surface, camera, t):
        self.fired = getattr(self, 'fired', 0) - 1 / 60
        if self.state == 'aim' and self.sprites.available():     # la mecha chispea en la boca del arma: va a disparar
            sx, sy = camera.to_screen(self.x, self.y)
            x0, y0 = sx + self.face * self.muzzle_dx(), sy - 44
            if int(t * 14) % 2:
                pygame.draw.rect(surface, CARMINE_LIGHT, (x0 - 1, y0 - 1, 3, 3))
                surface.set_at((x0, y0), (232, 220, 192))
            surface.set_at((x0 + self.face * (1 + int(t * 18) % 3), y0 - 1 - int(t * 10) % 3), GOLD)
        super().draw(surface, camera, t)

    def draw_weapon(self, surface, sx, sy, t):
        f = self.face
        if self.state == 'aim':
            pygame.draw.line(surface, (92, 64, 40), (sx - f * 4, sy - 32), (sx + f * 22, sy - 33), 3)
            pygame.draw.line(surface, STEEL_DARK, (sx + f * 8, sy - 34), (sx + f * 24, sy - 34), 2)
            if int(t * 10) % 2:                         # mecha encendida: va a disparar
                pygame.draw.circle(surface, CARMINE_LIGHT, (sx + f * 2, sy - 36), 2)
        else:
            pygame.draw.line(surface, (92, 64, 40), (sx - f * 2, sy - 12), (sx + f * 6, sy - 46), 3)
            pygame.draw.line(surface, STEEL_DARK, (sx + f * 3, sy - 28), (sx + f * 7, sy - 48), 2)
