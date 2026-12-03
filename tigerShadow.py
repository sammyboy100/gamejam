"""La sombra del tigre: un 虎 de tinta bajo el pueblo que se vuelve más sólido cuanta más gente cree.
La mentira va tomando forma mientras juegas; al ganar, se convierte en el tigre de bloques."""
import math
import pygame
import fonts
from config import INK


class TigerShadow:
    def __init__(self, center, size=470, color=INK):
        self.center = center
        self.strength = 0.0
        self.target = 0.0
        self.t = 0.0
        self.set_color(color, size)

    def set_color(self, color, size=470):
        self.color = color
        glyph = fonts.brush(size).render('虎', True, color)
        self.base = glyph
        # borde difuso de tinta: la misma letra un poco más grande y muy transparente
        self.halo = pygame.transform.smoothscale(glyph, (int(glyph.get_width() * 1.06), int(glyph.get_height() * 1.06)))

    def set_target(self, value):
        self.target = max(0.0, min(1.0, value))

    def update(self, dt):
        self.t += dt
        self.strength += (self.target - self.strength) * min(1.0, dt * 1.8)

    def draw(self, screen):
        if self.strength < 0.01:
            return
        breath = 1 + 0.015 * math.sin(self.t * 1.6) * (0.5 + self.strength)
        for img, mult in ((self.halo, 0.35), (self.base, 1.0)):
            w, h = int(img.get_width() * breath), int(img.get_height() * breath)
            scaled = pygame.transform.smoothscale(img, (w, h))
            scaled.set_alpha(int((18 + 120 * self.strength) * mult))
            screen.blit(scaled, scaled.get_rect(center=self.center))
