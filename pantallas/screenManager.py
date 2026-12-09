"""Dirige el orden de las pantallas (como el ScreenManager del Galaga):
título → cinemática → zona 1 → epígrafe → zona 2 → epígrafe → Cajamarca → final."""
import json
import sys
import os
from config import DATA_DIR
from gameState import GameState
from soundManager import SoundManager
from musicLibrary import MusicLibrary
from screenTitle import ScreenTitle
from screenCinematic import ScreenCinematic
from screenGame import ScreenGame
from screenResult import ScreenResult
from screenOptions import ScreenOptions
from screenCredits import ScreenCredits
from settings import Settings


class ScreenManager:
    def __init__(self, window):
        self.window = window
        self.state = GameState()
        self.sounds = SoundManager()
        self.music = MusicLibrary(self.sounds)
        self.settings = Settings()
        self.sounds.set_volumes(self.settings['music'], self.settings['sfx'])
        # Todo lo que se dibuja se carga ahora, una vez: si se carga en plena pelea, la versión web se traba.
        from spriteSheet import SpriteSheet
        from effectSheet import EffectSheet
        SpriteSheet.warm_all()
        EffectSheet.warm_all()
        with open(os.path.join(DATA_DIR, 'story.json'), encoding='utf-8') as f:
            self.story = json.load(f)
        self.title = ScreenTitle(window, self.state, self.sounds, self.music, self.settings)
        self.cinematic = ScreenCinematic(window, self.state, self.sounds, self.music)
        self.game = ScreenGame(window, self.state, self.sounds, self.music, self.settings)
        self.result = ScreenResult(window, self.state, self.sounds, self.music)
        self.options = ScreenOptions(window, self.state, self.sounds, self.music, self.settings)
        self.credits = ScreenCredits(window, self.state, self.sounds, self.music)

    def route(self, name):
        """Convierte un nombre de destino en (pantalla, preparación)."""
        if name == 'title':
            self.title.enter()
            return self.title
        if name == 'tutorial':
            self.game.start_tutorial()
            return self.game
        if name == 'options':
            return self.options
        if name == 'credits':
            self.credits.enter()
            return self.credits
        if name == 'continue':                # partida guardada: directo a la zona donde ibas
            import savegame
            data = savegame.load()
            if not data:
                return self.route('start')
            savegame.apply(self.state, data)
            return self.route(f"play_{self.state.zone}")
        if name == 'start':
            self.state.reset()
            import difficulty
            lv = difficulty.set_level(self.settings['difficulty'])
            self.state.difficulty, self.state.max_deaths = lv['id'], lv['deaths']
            self.cinematic.play(self.story['intro'], 'play_0', track='menu')
            return self.cinematic
        if name.startswith('jump_'):          # solo para las pruebas automáticas: entrar a un nivel sin jugar los anteriores
            i = min(int(name.split('_')[1]), len(self.game.zones) - 1)
            self.state.reset()
            import difficulty
            lv = difficulty.set_level(self.settings['difficulty'])
            self.state.difficulty, self.state.max_deaths = lv['id'], lv['deaths']
            self.state.voices = min(3, i + 1)          # llegas con las voces que tendrías a esa altura
            self.game.start_zone(i)
            return self.game
        if name.startswith('zone_'):
            i = int(name.split('_')[1])
            self.state.voices = max(self.state.voices, min(3, i + 1))     # los rescates suman voces (hasta 3)
            self.cinematic.play(self.story[name], f'play_{i}', track={1: 'zona2_calma', 3: 'general', 4: 'jefe_f1'}.get(i, 'zona1_calma'))
            return self.cinematic
        if name.startswith('play_'):
            self.game.start_zone(int(name.split('_')[1]))
            import savegame
            savegame.save(self.state)
            return self.game
        if name == 'victory':
            import savegame
            savegame.clear()                  # historia terminada: ya no hay nada que continuar
            ending = self.state.ending()
            self.cinematic.play(self.story['victory_' + ending], 'result', track='final' if self.music.has('final') else 'menu')
            return self.cinematic
        if name == 'defeat':
            self.cinematic.play(self.story['defeat'], 'result', track='zona1_calma')
            return self.cinematic
        if name == 'retry':                  # reintentar el nivel donde caíste
            self.state.deaths = 0
            self.game.start_zone(self.state.zone)
            return self.game
        if name == 'result':
            self.result.enter()
            return self.result
        raise ValueError(name)

    async def playGame(self):
        if self.settings['fullscreen'] and sys.platform != 'emscripten':
            from screenBase import toggle_fullscreen
            toggle_fullscreen()
        screen = self.route('title')
        while screen:
            nxt = await screen.loop()
            if nxt is None:
                break
            screen = self.route(nxt)
