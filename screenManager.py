"""Administra las pantallas del juego y pasa de una a otra."""
import json
import os
from config import DATA_DIR
from gameState import GameState
from soundManager import SoundManager
from screenMain import ScreenMain
from screenStory import ScreenStory
from screenGame import ScreenGame
from screenResult import ScreenResult
from screenVersus import ScreenVersus
from screenTutorial import ScreenTutorial
from screenLoading import ScreenLoading


class ScreenManager:
    def __init__(self, screen):
        self.screen = screen
        self.state = GameState()
        self.sounds = SoundManager()
        with open(os.path.join(DATA_DIR, 'story.json'), encoding='utf-8') as f:
            story = json.load(f)
        args = (screen, self.state, self.sounds)
        self.screens = {
            'main': ScreenMain(*args),
            'intro': ScreenStory(*args, pages=story['intro'], next_screen='game'),
            'game': ScreenGame(*args),
            'epilogue': ScreenStory(*args, pages=story['epilogue'], next_screen='result'),
            'result': ScreenResult(*args),
            'versus': ScreenVersus(*args),
            'tutorial': ScreenTutorial(*args),
            'loading': ScreenLoading(*args),
        }

    def playGame(self):
        self.sounds.music()
        current = 'main'
        while current:
            if current.startswith('load>'):      # 'load>intro' = pantalla de carga y luego 'intro'
                self.screens['loading'].target = current[5:]
                current = 'loading'
            screen = self.screens[current]
            screen.enter()
            current = screen.loop()
