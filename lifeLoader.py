"""Fondo animado del Juego de la Vida: las células aparecen y se desvanecen suavemente.
Versión en PyGame del componente GameOfLifeLoader (React) que nos pasaron como plantilla:
mismos parámetros (tamaño, radio, densidad, desvanecido, opacidad máxima, intervalo)."""
import numpy as np
import pygame


class LifeLoader:
    def __init__(self, width, height, cell_size=16, cell_radius=0, density=0.2, fade_duration=0.4,
                 gap=2, max_opacity=0.18, step_interval=0.4, color=(120, 128, 138), seed=None):
        self.width, self.height = width, height
        self.cell = max(2, int(cell_size))
        self.radius = int(min(max(0, cell_radius), self.cell / 2))
        self.density = min(1.0, max(0.0, density))
        self.fade = max(0.016, fade_duration)
        self.gap = min(max(0, int(gap)), self.cell - 1)
        self.max_opacity = min(1.0, max(0.0, max_opacity))
        self.step_interval = max(0.016, step_interval)
        self.color = color
        self.rng = np.random.default_rng(seed)
        self.cols = -(-width // self.cell)
        self.rows = -(-height // self.cell)
        self.grid = (self.rng.random((self.rows, self.cols)) < self.density).astype(np.uint8)
        self.opacity = self.grid.astype(np.float32)
        self.timer = 0.0
        self.surface = pygame.Surface((width, height), pygame.SRCALPHA)

    def step(self):
        """Una generación con bordes que se envuelven (toroide), como el original."""
        g = self.grid
        n = sum(np.roll(np.roll(g, dr, 0), dc, 1) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc)
        self.grid = (((g == 1) & ((n == 2) | (n == 3))) | ((g == 0) & (n == 3))).astype(np.uint8)
        if self.grid.mean() < 0.03:       # si el pueblo se queda en silencio, nacen nuevos rumores
            self.grid |= (self.rng.random(self.grid.shape) < self.density / 2).astype(np.uint8)

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.step_interval:
            self.timer = 0.0
            self.step()
        change = dt / self.fade
        target = self.grid.astype(np.float32)
        self.opacity += np.clip(target - self.opacity, -change, change)

    def draw(self, screen, pos=(0, 0)):
        surf = self.surface
        surf.fill((0, 0, 0, 0))
        size = max(1, self.cell - self.gap)
        rs, cs = np.nonzero(self.opacity > 0.001)
        for r, c in zip(rs, cs):
            alpha = int(255 * self.opacity[r, c] * self.max_opacity)
            pygame.draw.rect(surf, (*self.color, alpha), (c * self.cell, r * self.cell, size, size),
                             border_radius=self.radius)
        screen.blit(surf, pos)
