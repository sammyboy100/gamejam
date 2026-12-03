"""Nubes de tinta que cruzan el pueblo con su sombra: aceleran cuando pasa el tiempo (la simulación corre)."""
import random
import pygame


class Cloud:
    def __init__(self, rnd, rect, x=None):
        w = rnd.randint(150, 260)
        h = int(w * 0.42)
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        self.shadow = pygame.Surface((w, h), pygame.SRCALPHA)
        for _ in range(7):
            r = rnd.randint(h // 4, h // 2)
            cx, cy = rnd.randint(r, w - r), rnd.randint(h // 2, h - r)
            pygame.draw.circle(self.image, (252, 250, 244, 95), (cx, cy), r)
            pygame.draw.circle(self.shadow, (60, 50, 40, 18), (cx, cy), r)
        self.rect_area = rect
        self.x = x if x is not None else rect.left - w
        self.y = rnd.randint(rect.top - h // 3, rect.bottom - h)
        self.speed = rnd.uniform(14, 26)

    def update(self, dt, factor):
        self.x += self.speed * factor * dt
        return self.x < self.rect_area.right + 40

    def draw(self, screen):
        screen.blit(self.shadow, (int(self.x) + 26, self.y + 40))
        screen.blit(self.image, (int(self.x), self.y))


class CloudLayer:
    def __init__(self, rect, count=4, seed=None):
        self.rect = pygame.Rect(rect)
        self.rnd = random.Random(seed)
        self.clouds = [Cloud(self.rnd, self.rect, x=self.rnd.randint(self.rect.left - 100, self.rect.right - 100))
                       for _ in range(count)]
        self.factor = 0.4

    def update(self, dt, running, speed=1.0):
        """Sin simulación las nubes casi no se mueven; con simulación van más rápido."""
        target = (1.6 + speed * 0.5) if running else 0.35
        self.factor += (target - self.factor) * min(1.0, dt * 2)
        alive = [c for c in self.clouds if c.update(dt, self.factor)]
        while len(alive) < len(self.clouds):
            alive.append(Cloud(self.rnd, self.rect))
        self.clouds = alive

    def draw(self, screen):
        old = screen.get_clip()
        screen.set_clip(self.rect)
        for c in self.clouds:
            c.draw(screen)
        screen.set_clip(old)
