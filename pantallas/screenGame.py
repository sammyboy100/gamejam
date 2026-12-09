"""La partida: una zona a la vez. Muestra el título de la zona, presenta al jefe,
y si mueres aparece WAÑUY y vuelves al inicio de la zona."""
import pygame
import fonts
from noKeys import NoKeys
from screenBase import ScreenBase, toggle_fullscreen
from menuList import MenuList
from world import World, load_zones
from hud import Hud
from overlay import Overlay
from config import LOW_W, LOW_H, INK

ZONE_TIME_LIMIT = None


class ScreenGame(ScreenBase):
    def __init__(self, window, state, sounds, music, settings=None):
        super().__init__(window, state, sounds)
        self.music = music
        self.settings = settings
        items = [('resume', 'Continuar', True), ('combos', 'Combos', True)]
        if settings is not None:
            items += [('music', 'Música', True), ('sfx', 'Efectos', True), ('fullscreen', 'Pantalla completa', True)]
        items.append(('title', 'Volver al título', True))
        self.pause_menu = MenuList(items, 130, 104, gap=22, size=15)
        self.zones = load_zones()
        self.hud = Hud()
        self.overlay = Overlay()

    def start_tutorial(self):
        import json, os
        from config import DATA_DIR
        with open(os.path.join(DATA_DIR, 'tutorial_zone.json'), encoding='utf-8') as f:
            zone = json.load(f)
        self.mode = 'tutorial'
        self._begin(zone, voices=3)
        self.world.player.kallpa = 60

    def start_zone(self, index):
        self.mode = 'story'
        self.state.zone = index
        cp = self.state.checkpoint
        if cp and cp.get('zone') != index:
            cp = self.state.checkpoint = None
        self._begin(self.zones[index], voices=self.state.voices)
        if cp:
            self.world.apply_checkpoint(cp)
        if self.state.harmony:
            self.world.player.kallpa = 100
            self.overlay_queue.append(('banner', 'Armonía: la Kallpa empieza llena'))

    def _begin(self, zone, voices=1):
        self.events = []
        self.overlay_queue = []
        self.world = World(zone, self.sounds, self.events, voices=voices)
        self.overlay.show('zone', zone['title'], zone['subtitle'], zone.get('mission', ''))
        self.sounds.play('pututu')
        calm, fight = zone.get('music_calm'), zone.get('music_fight')
        self.music.release(keep=(calm, fight))
        self.track = self.music.adaptive(calm, fight, 'boss' if not fight else 'ambient', 'battle')
        self.sounds.play_music(self.track)
        self.boss_phase2 = False
        self.paused = False
        self.dying = False
        self.leaving = 0.0
        self.t = 0.0

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if self.paused and getattr(self, 'show_combos', False):      # la lámina de combos se cierra con cualquier tecla
            if event.key in (pygame.K_ESCAPE, pygame.K_p, pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
                self.show_combos = False
                self.sounds.play('text')
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_p):
            self._set_pause(not self.paused)
            return
        if self.paused:
            self._pause_key(event.key)
            return
        if self.overlay.modal():               # leyendo un quipu: solo se puede continuar
            if self.overlay.can_close() and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j, pygame.K_z, pygame.K_e):
                self.overlay.close()
                self.sounds.play('text')
            return
        if not self.paused and not self.overlay.blocks_input() and self.leaving <= 0:
            self.world.handle_key(event.key)

    def _set_pause(self, on):
        if self.paused and not on and self.settings is not None:
            self.settings.save()
        self.paused = on
        self.show_combos = False
        self.pause_menu.index = 0

    def _pause_key(self, key):
        menu = self.pause_menu
        cur = menu.current()[0]
        if key in (pygame.K_UP, pygame.K_w):
            menu.move(-1)
        elif key in (pygame.K_DOWN, pygame.K_s):
            menu.move(1)
        elif key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d) and cur in ('music', 'sfx'):
            step = 0.1 if key in (pygame.K_RIGHT, pygame.K_d) else -0.1
            self.settings[cur] = round(min(1.0, max(0.0, self.settings[cur] + step)), 1)
            self.sounds.set_volumes(self.settings['music'], self.settings['sfx'])
            self.sounds.play('whip')
        elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
            if cur == 'resume':
                self._set_pause(False)
            elif cur == 'combos':
                self.show_combos = True
                self.sounds.play('text')
            elif cur == 'fullscreen':
                self.settings['fullscreen'] = not self.settings['fullscreen']
                toggle_fullscreen()
            elif cur == 'title':
                if self.settings is not None:
                    self.settings.save()
                self.sounds.play_music(None)
                self.go('title')
        elif key == pygame.K_q:
            self.sounds.play_music(None)
            self.go('title')

    def update(self, dt):
        if self.paused:
            return
        if self.overlay.modal():               # el quipu detiene el mundo mientras lo lees
            self.world.hint_hold = True        # y el aviso de arriba se esconde para no taparlo
            self.overlay.update(dt)
            return
        self.t += dt
        self.state.time += dt
        keys = pygame.key.get_pressed()
        if self.overlay.blocks_input() or self.leaving > 0:
            keys = NoKeys()
        self.world.update(dt, keys)
        if self.mode == 'story' and self.world.checkpoint is not None:
            cp = dict(self.world.checkpoint, zone=self.state.zone)
            if cp != self.state.checkpoint:       # tambo nuevo: se guarda la partida
                self.state.checkpoint = cp
                import savegame
                savegame.save(self.state)
        self.overlay.update(dt)
        while self.events:
            ev = self.events.pop(0)
            if ev[0] == 'boss':
                self.overlay.show('boss', ev[1], ev[2])
                self.sounds.play('roar')

            elif ev[0] == 'banner':
                self.overlay_queue.append(('banner', ev[1]))
            elif ev[0] == 'quipu':
                self.overlay_queue.append(('quipu', *ev[1:]))
        if self.overlay_queue and not self.overlay.active():
            kind, *lines = self.overlay_queue.pop(0)
            self.overlay.show(kind, *lines)
        self.world.hint_hold = self.overlay.kind in ('zone', 'boss', 'quipu', 'banner', 'death')   # una cosa a la vez arriba
        p = self.world.player
        self._update_music()
        if not p.alive and not self.dying:
            self.dying = True
            if self.mode == 'tutorial':
                self.overlay.show('death', 'el quipu se vuelve a anudar')
                self.sounds.stinger('muerte', 'bell')
                return
            self.state.deaths += 1
            msg = 'el nudo se deshizo' if self.state.deaths < self.state.max_deaths else 'el rumor se volvió verdad'
            self.overlay.show('death', msg)
            self.sounds.stinger('muerte', 'bell')
        if self.dying and not self.overlay.active():
            if self.mode == 'tutorial':
                self.start_tutorial()
                return
            if self.state.deaths >= self.state.max_deaths:
                self.go('defeat')
            else:
                self.start_zone(self.state.zone)
            return
        boss = self.world.boss
        zone_done = self.world.at_exit()
        if (zone_done or self.leaving > 0) and not self.dying:     # al tocar la puerta, la salida ya no se detiene
            if self.leaving == 0:
                self.sounds.stinger('general', 'pututu')
                if self.mode == 'story':        # lo que pasó en el nivel queda en la historia
                    w = self.world
                    self.state.purified += w.purified
                    self.state.destroyed += w.destroyed
                    self.state.quipus += w.quipus_found
                    self.state.quipus_total += len(w.quipus)
                    self.state.harmony = w.allies.friendly_hits == 0 and w.voices >= 2
            self.leaving += dt
            if self.leaving > 1.35:          # la quemada ya cubrió toda la pantalla
                if self.mode == 'tutorial':
                    self.go('title')
                elif self.state.zone + 1 < len(self.zones):
                    self.go(f'zone_{self.state.zone + 1}')
                else:
                    self.state.won = True
                    self.go('victory')

    def _update_music(self):
        """Calma o pelea según haya enemigos cerca; en el jefe, la fase 2 cambia de tema."""
        w = self.world
        if self.track:
            near = any(e.alive and abs(e.x - w.player.x) < 300 for e in w.enemies)
            self.track.set_combat(near)
        boss = w.boss
        if boss is not None and hasattr(boss, 'phase') and boss.alive and boss.phase() >= 1 and not self.boss_phase2:
            self.boss_phase2 = True
            from adaptiveMusic import AdaptiveMusic
            f2 = self.music.get('jefe_f2', 'boss')
            if f2:
                self.track = AdaptiveMusic(f2)
                self.sounds.play_music(self.track)

    def draw(self, surface):
        self.world.draw(surface)
        if self.overlay.modal():
            fonts.clear_queue()           # leyendo un quipu: los gritos del mundo no se ven encima
        if self.paused:
            self.world.hint_hold = True   # en pausa el aviso se esconde (si no, queda su recuadro vacío)
        self.hud.draw(surface, self.world, self.state, self.t)
        self.overlay.draw(surface)
        if self.leaving > 0:
            if self.leaving > 0.6:
                fonts.clear_queue()
            from effectSheet import EffectSheet
            burn = EffectSheet.get('transicion_fuego')
            into_cave = self.world.door.kind == 'cueva'          # se entra a la oscuridad: fundido a negro
            i = burn.frame_index(self.leaving * 1.1) if burn.available() and not into_cave else None
            if i is not None:                     # la pantalla se quema desde los bordes (pixelfx)
                surface.blit(pygame.transform.scale(burn.frames[i], (LOW_W, LOW_H)), (0, 0))
            else:
                veil = pygame.Surface((LOW_W, LOW_H))
                veil.fill(INK)
                veil.set_alpha(int(255 * min(1, self.leaving / 1.2)))
                surface.blit(veil, (0, 0))
        if self.paused:
            from config import BONE, OCHRE
            veil = pygame.Surface((LOW_W, LOW_H), pygame.SRCALPHA)
            veil.fill((10, 8, 10, 190))
            surface.blit(veil, (0, 0))
            fonts.clear_queue()           # nada del juego por encima de la pausa
            import pygame as pg
            from config import GOLD, CARMINE, STONE_DARK
            fonts.text(surface, 'Pausa', BONE, 30, (LOW_W // 2, 50), 'center')
            self.pause_menu.draw(surface, self.t + pg.time.get_ticks() / 1000)
            for i, (key, _, _) in enumerate(self.pause_menu.items):
                y = 104 + i * 22
                if key in ('music', 'sfx'):
                    x0, w = 290, 90
                    pg.draw.rect(surface, STONE_DARK, (x0, y - 3, w, 6))
                    pg.draw.rect(surface, CARMINE, (x0, y - 3, int(w * self.settings[key]), 6))
                    fonts.text(surface, f"{int(self.settings[key] * 100)}%", BONE, 11, (x0 + w + 6, y), 'midleft')
                elif key == 'fullscreen':
                    fonts.text(surface, 'Sí' if self.settings['fullscreen'] else 'No', GOLD, 15, (290, y), 'midleft')
            fonts.text(surface, '[W] [S] elegir   [A] [D] ajustar   [ENTER] aceptar   [ESC] continuar', (150, 132, 116), 10,
                       (LOW_W // 2, LOW_H - 10), 'center')
            if getattr(self, 'show_combos', False):
                fonts.clear_queue()
                import combos
                combos.draw(surface)
