"""El Anda del Santo: minijefe del Qhapaq Ñan. La procesión que camina sola, guardiana de Rumiñahui.
Es un rodelero enorme: lento, con la guardia alta, y su golpe de cruz avisa mucho antes de caer (¡esquiva!).
Hay que abrir su guardia: la maza de Quisquis, el golpe de Inti o esperar a que ataque y quede expuesto."""
import pygame
from rodelero import Rodelero
from config import GROUND, STONE, GOLD


class AndaDelSanto(Rodelero):
    max_hp = 14
    reach = 50
    speed = 30
    windup_time = 0.85
    recover_time = 1.1
    sprite_name = 'anda'
    sprite_box = (46, 56)
    sprite_scale = 1.3
    name = 'anda'
    boss_title = 'El Anda del Santo'
    shouts_alert = ['…', 'Arrodíllate.']
    whispers = []

    def __init__(self, x, y=GROUND, corroido=False):
        super().__init__(x, y, False)
        self.damage = 2                 # la cruz pesa: derriba
        self.aware = True               # ya te espera
        self.retreated = True           # no huye
        self.set_state('chase')

    def start_attack(self, world, player):
        self.set_state('attack', 0.3)
        self.vx = self.face * 130
        world.camera.add_shake(0.3)
        world.particles.burst(self.x + self.face * (self.reach - 6), self.y, STONE, 8, 90)
        world.particles.burst(self.x + self.face * (self.reach - 6), self.y - 6, GOLD, 4, 70)

    def attack_box(self):
        if self.state != 'attack':
            return None
        x = self.x if self.face > 0 else self.x - self.reach - 14
        return pygame.Rect(int(x), int(self.y - 54), self.reach + 14, 54)
