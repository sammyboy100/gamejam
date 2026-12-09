"""Bot simple que juega una zona: camina, golpea, esquiva. Sirve para probar que cada zona se puede ganar."""
import pygame
from world import World


class Keys(dict):
    def __getitem__(self, k):
        return self.get(k, False)


class SilentSounds:
    ok = False
    def play(self, name):
        pass

    def stinger(self, name, fallback=None):
        pass


VOICES = {'huaca': 2, 'cajamarca': 3, 'ukhu': 3}


def play_zone(zone, seconds=180, dt=1 / 60, log=None, voices=None):
    w = World(zone, SilentSounds(), [], voices=voices or VOICES.get(zone.get('id'), 1))
    t = 0.0
    fusions = 0
    while t < seconds:
        p = w.player
        keys = Keys()
        # el Rugido del Otorongo (o el Golpe de Inti) apenas la Kallpa se llena
        if p.kallpa >= 100 and (w.boss is not None or w.voices >= 3) and not w.spirit.active:
            w.handle_key(pygame.K_l)
        # cruzar al Ukhu Pacha frente a una empalizada o a un soldado con oro maldito
        wall = next((b for b in w.barriers if 0 < b.x - p.x < 30), None)
        corroded = [e for e in w.enemies if e.alive and getattr(e, 'corroido', False) and abs(e.x - p.x) < 60]
        if (wall or corroded) and not w.spirit.active and p.kallpa >= 15:
            w.handle_key(pygame.K_q)
        elif w.spirit.active and not corroded and not any(0 < p.x - b.x < 40 for b in w.barriers) \
                and not any(-10 < b.x - p.x < 30 for b in w.barriers):
            w.handle_key(pygame.K_q)
        alive = [e for e in w.enemies if e.alive]
        target = min(alive, key=lambda e: abs(e.rect().centerx - p.x), default=None)
        if target:
            r = target.rect()
            dx = r.centerx - p.x
            busy = target.state in ('windup', 'crouch', 'aim')
            if abs(dx) > 34:
                keys[pygame.K_d if dx > 0 else pygame.K_a] = True
            else:
                p.face = 1 if dx > 0 else -1
                if busy and p.dash_cd <= 0:
                    w.handle_key(pygame.K_k)
                else:
                    w.handle_key(pygame.K_j)
            if r.bottom < p.y - 20 and p.on_ground and abs(dx) < 60:
                w.handle_key(pygame.K_w)
                keys[pygame.K_w] = True
        else:
            gap = w.door.x - p.x
            if abs(gap) > 6:
                keys[pygame.K_d if gap > 0 else pygame.K_a] = True
        w.update(dt, keys)
        if p.knots <= 0:
            p.knots = 100      # el bot es inmortal: medimos si la zona termina, no su habilidad
            p.alive = True
        t += dt
        boss = w.boss
        if w.at_exit():
            return {'cleared': True, 'time': round(t, 1), 'otorongos': w.otorongos_born, 'kills': w.kills, 'fusions': fusions}
    return {'cleared': False, 'time': t, 'left': [(type(e).__name__, int(e.x), e.state) for e in w.enemies if e.alive],
            'player_x': int(w.player.x), 'next_wave': w.spawner.next}
