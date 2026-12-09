"""Rodelero: lleva escudo redondo (rodela). Bloquea los golpes de frente.
Se abre cuando ataca o cuando lo golpeas por la espalda: sáltalo o espera su golpe."""
import pygame
from soldier import Soldier, STEEL, STEEL_DARK
from config import GOLD, OCHRE, BONE


class Rodelero(Soldier):
    max_hp = 5
    reach = 26
    speed = 44
    windup_time = 0.5
    sprite_name = 'rodelero'       # soldado español con rodela
    sprite_box = (24, 48)
    shouts_alert = ['¡Escudos!', '¡Allí!', '¡Por Santiago!']

    def blocks(self, player):
        """Bloquea si te mira de frente y no está atacando ni aturdido."""
        if getattr(self, 'shield_broken', 0) > 0:     # la maza de Quisquis le rompió la guardia
            return False
        if self.state in ('attack', 'recover', 'hurt', 'windup', 'patrol', 'stagger') or not self.aware:
            return False
        from_front = (player.x - self.x) * self.face > 0
        return from_front

    def start_attack(self, world, player):
        self.set_state('attack', 0.16)
        self.vx = self.face * 140

    def update(self, dt, player, world):
        super().update(dt, player, world)
        # reacción: si lo atacas mucho de frente, levanta más el escudo y avanza despacio
        if world.aggression() >= 3 and self.state == 'chase':
            self.vx *= 0.5

    def draw_weapon(self, surface, sx, sy, t):
        f = self.face
        open_guard = self.state in ('attack', 'recover', 'hurt', 'windup')
        shield_x = sx + f * (3 if open_guard else 9)
        pygame.draw.ellipse(surface, STEEL, (shield_x - 5, sy - 38, 10, 20))
        pygame.draw.ellipse(surface, STEEL_DARK, (shield_x - 5, sy - 38, 10, 20), 1)
        pygame.draw.circle(surface, GOLD, (shield_x, sy - 28), 2)
        if self.state == 'attack':
            pygame.draw.line(surface, BONE, (sx + f * 6, sy - 30), (sx + f * 30, sy - 28), 2)
        elif self.state == 'windup':
            pygame.draw.line(surface, BONE, (sx - f * 2, sy - 34), (sx - f * 16, sy - 48), 2)
        else:
            pygame.draw.line(surface, BONE, (sx - f * 4, sy - 22), (sx - f * 10, sy - 6), 2)
