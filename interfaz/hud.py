"""Interfaz: la vida es un quipu con nudos; arriba, el nombre del jefe y su vida."""
import json
import math
import os
import pygame
import fonts
from config import IMG_DIR, LOW_W, BONE, CARMINE, CARMINE_LIGHT, OCHRE, INK, GOLD, STONE_DARK
from player import MAX_KNOTS, KALLPA_MAX


UI_DIR = os.path.join(IMG_DIR, 'ui')


class Hud:
    def __init__(self):
        self.art = None
        self.shown = 1.0          # vida que muestra la parte blanca: baja despacio detrás de la roja

    def _load(self):
        """Marco del sol con el retrato de Inkarry, tira roja de vida y tira dorada de Kallpa."""
        if self.art is not None:
            return self.art
        self.art = False
        try:
            names = ('marco', 'vida', 'kallpa', 'kallpa_icono')
            if all(os.path.exists(os.path.join(UI_DIR, n + '.png')) for n in names) and pygame.display.get_surface():
                imgs = {n: pygame.image.load(os.path.join(UI_DIR, n + '.png')).convert_alpha() for n in names}
                imgs['slots'] = json.load(open(os.path.join(UI_DIR, 'marco.json')))['slots']
                self.art = imgs
        except (pygame.error, OSError, ValueError, KeyError):
            self.art = False
        return self.art

    def _fill(self, surface, strip, slot, ratio, x0, y0, t, glow=False):
        w = int(slot['w'] * max(0.0, min(1.0, ratio)))
        if w <= 0:
            return
        piece = pygame.transform.scale(strip, (slot['w'], slot['h']))
        shift = int(t * 12) % max(1, slot['w']) if glow else 0     # la luz dorada fluye
        area = pygame.Rect(shift, 0, w, slot['h'])
        surface.blit(piece, (x0 + slot['x'], y0 + slot['y']), area.clip(piece.get_rect()))
        rest = w - (slot['w'] - shift) if glow else 0
        if rest > 0:
            surface.blit(piece, (x0 + slot['x'] + (slot['w'] - shift), y0 + slot['y']), pygame.Rect(0, 0, rest, slot['h']))

    def draw(self, surface, world, state, t):
        p = world.player
        art = self._load()
        if art:
            x0, y0 = 4, 2
            life_slot, kallpa_slot = art['slots'][0], art['slots'][1]
            surface.blit(art['marco'], (x0, y0))
            ratio = p.knots / MAX_KNOTS
            # la vida perdida se queda un momento en blanco y se vacía de a pocos
            if ratio < self.shown:
                self.shown = max(ratio, self.shown - 0.006)
            else:
                self.shown = ratio
            if ratio <= 0.25 and int(t * 4) % 2:
                pygame.draw.rect(surface, (90, 10, 20), (x0 + life_slot['x'], y0 + life_slot['y'], life_slot['w'], life_slot['h']))
            if self.shown > ratio:
                gx = x0 + life_slot['x']
                pygame.draw.rect(surface, BONE, (gx, y0 + life_slot['y'] + 1, int(life_slot['w'] * self.shown), life_slot['h'] - 2))
            self._fill(surface, art['vida'], life_slot, ratio, x0, y0, t)
            self._fill(surface, art['kallpa'], kallpa_slot, p.kallpa / KALLPA_MAX, x0, y0, t, glow=True)
            if p.kallpa >= KALLPA_MAX:
                icon = art['kallpa_icono']
                pulse = 1 + 0.15 * math.sin(t * 6)
                size = (int(icon.get_width() * pulse), int(icon.get_height() * pulse))
                big = pygame.transform.scale(icon, size)
                cx = x0 + kallpa_slot['x'] + kallpa_slot['w'] + 14
                cy = y0 + kallpa_slot['y'] + kallpa_slot['h'] // 2
                surface.blit(big, big.get_rect(center=(cx, cy)))
                fonts.text(surface, 'L', GOLD, 10, (cx + 12, cy), 'midleft')
            if world.zone.get('id') != 'tutorial':
                fonts.text(surface, f'Muertes {state.deaths}/{state.max_deaths}', BONE, 9, (x0 + 52, y0 + 46), kind='gothic')
            self._draw_chuspa(surface, p, x0 + 100, y0 + 52, t)
            self._draw_common(surface, world, t)
            return
        self._draw_simple(surface, world, state, t)

    def _draw_chuspa(self, surface, p, x, y, t):
        """Cargas de coca de la chuspa y la tecla para mascarla."""
        from coca import COCA_MAX, draw_leaves, _load
        bag = _load('chuspa')
        if bag:
            surface.blit(bag, (x - 4, y - bag.get_height() // 2))
            x += bag.get_width()
        for i in range(COCA_MAX):
            draw_leaves(surface, x + i * 12, y, size=0.8, dim=i >= p.coca)
        plate = pygame.Rect(x + COCA_MAX * 12 - 4, y - 5, 10, 9)
        pygame.draw.rect(surface, INK, plate)
        ready = p.coca > 0 and p.knots < MAX_KNOTS
        pygame.draw.rect(surface, GOLD if ready else (90, 80, 76), plate, 1)
        fonts.text(surface, 'H', BONE if ready else (110, 100, 94), 8, plate.center, 'center', outline=False)

    def _draw_simple(self, surface, world, state, t):
        p = world.player
        # cuerda principal del quipu y nudos colgando
        pygame.draw.line(surface, OCHRE, (10, 12), (18 + 5 * 14, 12), 2)
        for i in range(5):
            x = 18 + i * 14
            alive = i < round(p.knots / MAX_KNOTS * 5)
            pygame.draw.line(surface, OCHRE if alive else STONE_DARK, (x, 12), (x, 26), 1)
            col = CARMINE_LIGHT if alive and p.knots <= MAX_KNOTS * 0.25 and int(t * 4) % 2 else (CARMINE if alive else STONE_DARK)
            pygame.draw.circle(surface, col, (x, 22), 4 if alive else 2)
            if alive:
                pygame.draw.circle(surface, INK, (x, 22), 4, 1)
        if world.zone.get('id') != 'tutorial':
            fonts.text(surface, f'Muertes {state.deaths}/{state.max_deaths}', BONE, 9, (10, 30), kind='gothic')
        self._draw_common(surface, world, t)

    def _draw_voices(self, surface, world, t):
        """Las tres voces: Inkarry, Rumiñahui y Quisquis. Se encienden al rescatarlos."""
        allies = world.allies
        items = [('L', 'inkarry', None, 1), ('U', 'rumi', 'rumi', 2), ('I', 'quisquis', 'quisquis', 3)]
        if not hasattr(self, 'portraits'):
            self.portraits = {}
            for who in ('inkarry', 'rumi', 'quisquis'):
                path = os.path.join(IMG_DIR, 'ui', f'retrato_{who}.png')
                img = None
                if os.path.exists(path) and pygame.display.get_surface() is not None:
                    img = pygame.image.load(path).convert_alpha()
                    grey = img.copy()                          # apagado: aún encadenado
                    grey.fill((70, 64, 60), special_flags=pygame.BLEND_RGB_MULT)
                    img = (img, grey)
                self.portraits[who] = img
        for i, (letter, name, key, need) in enumerate(items):
            cx, cy = 172 + i * 21, 14
            lit = allies.voices >= need
            rim = GOLD if lit else STONE_DARK
            pygame.draw.circle(surface, INK, (cx, cy), 8)
            for k in range(8):                     # rayos de sol alrededor del medallón
                a = k * math.pi / 4 + (t * 0.5 if lit else 0)
                pygame.draw.line(surface, rim, (cx + math.cos(a) * 8, cy + math.sin(a) * 8),
                                 (cx + math.cos(a) * 10, cy + math.sin(a) * 10), 1)
            pygame.draw.circle(surface, rim, (cx, cy), 8, 1)
            pic = self.portraits.get(name)
            if pic:
                img = pic[0] if lit else pic[1]
                surface.blit(img, (cx - img.get_width() // 2, cy - img.get_height() // 2))
                pygame.draw.circle(surface, rim, (cx, cy), 8, 1)
            else:
                fonts.text(surface, name[0].upper(), GOLD if lit else (90, 80, 76), 11, (cx, cy), 'center', outline=False)
            if lit and key and allies.cooldown[key] > 0:      # se recarga: sombra que gira
                frac = allies.cooldown[key] / 5.0
                pygame.draw.arc(surface, (30, 24, 22), (cx - 7, cy - 7, 14, 14), math.pi / 2,
                                math.pi / 2 + frac * 2 * math.pi, 3)
            # plaquita con la tecla que la llama (L: el poder de Inkarry, con la Kallpa llena)
            if not key:                 # Inkarry no se llama: su poder [L] ya se ve junto a la Kallpa
                continue
            ready = lit and allies.cooldown[key] <= 0
            plate = pygame.Rect(cx - 5, cy + 11, 10, 9)
            pygame.draw.rect(surface, INK, plate)
            pygame.draw.rect(surface, GOLD if ready else (90, 80, 76), plate, 1)
            fonts.text(surface, letter, BONE if ready else (110, 100, 94), 8, plate.center, 'center', outline=False)
        fonts.text(surface, f'{allies.voices}/3 voces', GOLD if allies.voices == 3 else OCHRE, 9, (160, 38), 'topleft')
        if world.spirit.active:
            left = world.spirit.time_left(world.player)
            urgent = left < 3.0
            color = (226, 60, 70) if urgent and int(t * 6) % 2 else (255, 230, 170)
            fonts.text(surface, f'Ukhu Pacha  {left:0.1f}s', color, 12, (LOW_W - 10, 46), 'topright')
            if urgent:
                fonts.text(surface, '¡el Ukhu Pacha te suelta!', (226, 60, 70), 9, (LOW_W - 10, 60), 'topright')
        found = sum(1 for q in world.quipus if q.taken)
        if world.quipus:
            fonts.text(surface, f'Quipus {found}/{len(world.quipus)}', OCHRE, 9, (LOW_W - 10, 34), 'topright')

    def _draw_common(self, surface, world, t):
        fonts.text(surface, world.zone['title'], OCHRE, 13, (LOW_W - 10, 6), 'topright')
        if world.zone.get('mission'):
            fonts.text(surface, world.zone['mission'], (200, 180, 150), 9, (LOW_W - 10, 22), 'topright')
        if hasattr(world, 'allies'):
            self._draw_voices(surface, world, t)
        boss = world.boss
        if boss and boss.alive and boss.state != 'intro':
            w = 220
            x = (LOW_W - w) // 2
            fonts.text(surface, _boss_name(world), BONE, 13, (LOW_W // 2, 252), 'midbottom')
            pygame.draw.rect(surface, INK, (x - 1, 253, w + 2, 6))
            color = CARMINE
            if hasattr(boss, 'chains'):            # el Fraile: barra en tres partes que cambia de color
                color = [(120, 60, 160), (190, 30, 50), (226, 178, 70)][min(2, boss.phase())]
            if hasattr(boss, 'heads'):             # una parte de la barra por cada nudo
                seg = w // 3
                full = boss.max_hp / 3
                for k, hp in enumerate(boss.heads):
                    pygame.draw.rect(surface, color, (x + k * seg, 254, int(seg * min(1, hp / full)), 4))
            else:
                pygame.draw.rect(surface, color, (x, 254, int(w * boss.hp / boss.max_hp), 4))
            if hasattr(boss, 'chains') or hasattr(boss, 'heads'):
                for k in (1, 2):
                    pygame.draw.line(surface, INK, (x + w * k // 3, 253), (x + w * k // 3, 258), 1)
            pygame.draw.line(surface, GOLD, (x, 253), (x + w, 253), 1)
            if hasattr(boss, 'heads'):             # el Falso Viracocha: tres nudos, tres bocas que mienten
                for k, hp in enumerate(boss.heads):
                    kx, ky = x + w * k // 3 + w // 6, 262
                    if hp > 0:
                        pygame.draw.circle(surface, GOLD, (kx, ky), 3)
                        pygame.draw.circle(surface, INK, (kx, ky), 3, 1)
                        pygame.draw.line(surface, OCHRE, (kx, ky + 3), (kx, ky + 6), 1)
                    else:                          # nudo cortado
                        pygame.draw.line(surface, CARMINE_LIGHT, (kx - 3, ky - 3), (kx + 3, ky + 3), 1)
                        pygame.draw.line(surface, CARMINE_LIGHT, (kx + 3, ky - 3), (kx - 3, ky + 3), 1)
        if world.hint and not getattr(world, 'hint_hold', False):
            text, left = world.hint
            lines = fonts.wrap(text, fonts.gothic(11), 430) if fonts.measure(text, 11)[0] > 430 else [text]
            w = max(fonts.measure(l, 11)[0] for l in lines)
            lh = fonts.measure(text, 11)[1]
            box = pygame.Rect(0, 0, w + 14, lh * len(lines) + 4)
            box.midtop = (LOW_W // 2, 62)
            if left > 0.5 or int(t * 10) % 2:
                pygame.draw.rect(surface, INK, box)
                pygame.draw.rect(surface, OCHRE, box, 1)
                for i, line in enumerate(lines):
                    fonts.text(surface, line, BONE, 11, (box.centerx, box.y + 2 + i * lh), 'midtop', outline=False)


def _boss_name(world):
    from falsoViracocha import FalsoViracocha
    from fraileNegro import FraileNegro
    if getattr(world.boss, 'boss_title', None):
        return world.boss.boss_title
    if isinstance(world.boss, FraileNegro):
        return 'El Fraile Negro'
    return 'El Falso Viracocha' if isinstance(world.boss, FalsoViracocha) else 'Otorongo de Hierro'
