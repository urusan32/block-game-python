"""Screens, menus and options. No pygame dependency.

Keys are plain names: "left", "right", "up", "down", "enter", "esc", "space",
"backspace" and single lowercase letters "a".."z".
"""

from .game import Game
from .pieces import BagRandomizer
from .scores import HighScores

MENU = "main menu"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game over"
HIGH_SCORES = "high scores"
OPTIONS = "options"

MAIN_MENU_ITEMS = ["Start", "High Scores", "Options", "Exit"]
OPTION_ITEMS = ["Music", "Music volume", "Sound effects", "Starting level", "Back"]

MAX_VOLUME = 10
MAX_START_LEVEL = 9
LETTERS = "abcdefghijklmnopqrstuvwxyz"


class Options:
    def __init__(self):
        self.music = True
        self.music_volume = 7
        self.sound_effects = True
        self.start_level = 0


class App:
    def __init__(self, scores_path, randomizer_factory=None):
        self.scores = HighScores.load(scores_path)
        self.randomizer_factory = randomizer_factory or BagRandomizer
        self.options = Options()
        self.state = MENU
        self.running = True
        self.menu_index = 0
        self.options_index = 0
        self.game = None
        self.final_score = 0
        self.final_level = 0
        self.entering_initials = False
        self.initials = ""
        self.highlight = None
        self._sounds = []

    # --- queries for the front end --------------------------------------

    @property
    def music_track(self):
        if not self.options.music:
            return None
        if self.state in (PLAYING, PAUSED):
            return "game"
        if self.state == GAME_OVER:
            return None
        return "menu"

    @property
    def music_paused(self):
        return self.state == PAUSED

    @property
    def play_area_visible(self):
        return self.state in (PLAYING, GAME_OVER)

    def option_text(self, name):
        o = self.options
        if name == "Music":
            return "On" if o.music else "Off"
        if name == "Music volume":
            return str(o.music_volume)
        if name == "Sound effects":
            return "On" if o.sound_effects else "Off"
        if name == "Starting level":
            return str(o.start_level)
        return ""

    def drain_sounds(self):
        sounds, self._sounds = self._sounds, []
        return sounds if self.options.sound_effects else []

    # --- flow -----------------------------------------------------------

    def start_game(self):
        self.game = Game(self.options.start_level, self.randomizer_factory())
        self.state = PLAYING

    def update(self, dt):
        if self.state == PLAYING:
            self.game.update(dt)
            self._after_game_action()

    def _after_game_action(self):
        self._sounds.extend(self.game.events)
        self.game.events = []
        if self.game.game_over:
            self._end_game()

    def _end_game(self):
        self.state = GAME_OVER
        self.final_score = self.game.score
        self.final_level = self.game.level
        self.entering_initials = self.scores.qualifies(self.final_score)
        self.initials = ""

    def _to_menu(self):
        self.state = MENU
        self.game = None
        self.highlight = None

    # --- input ----------------------------------------------------------

    def key_down(self, key):
        handler = {
            MENU: self._menu_key,
            PLAYING: self._playing_key,
            PAUSED: self._paused_key,
            GAME_OVER: self._game_over_key,
            HIGH_SCORES: self._high_scores_key,
            OPTIONS: self._options_key,
        }[self.state]
        handler(key)

    def key_up(self, key):
        if self.state == PLAYING and key in ("left", "right", "down"):
            self.game.release(key)

    def _menu_key(self, key):
        if key == "up":
            self.menu_index = (self.menu_index - 1) % len(MAIN_MENU_ITEMS)
        elif key == "down":
            self.menu_index = (self.menu_index + 1) % len(MAIN_MENU_ITEMS)
        elif key == "enter":
            choice = MAIN_MENU_ITEMS[self.menu_index]
            if choice == "Start":
                self.start_game()
            elif choice == "High Scores":
                self.highlight = None
                self.state = HIGH_SCORES
            elif choice == "Options":
                self.options_index = 0
                self.state = OPTIONS
            elif choice == "Exit":
                self.running = False

    def _playing_key(self, key):
        game = self.game
        if key in ("left", "right", "down"):
            game.press(key)
        elif key == "space":
            game.hard_drop()
        elif key == "z":
            game.rotate(-1)
        elif key in ("x", "up"):
            game.rotate(1)
        elif key in ("esc", "p"):
            game.release_all()
            self.state = PAUSED
            return
        self._after_game_action()

    def _paused_key(self, key):
        if key in ("esc", "p"):
            self.state = PLAYING
        elif key == "q":
            self._to_menu()

    def _game_over_key(self, key):
        if not self.entering_initials:
            if key in ("enter", "esc"):
                self._to_menu()
            return
        if len(key) == 1 and key in LETTERS:
            if len(self.initials) < 3:
                self.initials += key.upper()
        elif key == "backspace":
            self.initials = self.initials[:-1]
        elif key == "enter" and len(self.initials) == 3:
            self.highlight = self.scores.add(self.initials, self.final_score, self.final_level)
            self.scores.save()
            self.entering_initials = False
            self.game = None
            self.state = HIGH_SCORES

    def _high_scores_key(self, key):
        if key in ("enter", "esc"):
            self._to_menu()

    def _options_key(self, key):
        item = OPTION_ITEMS[self.options_index]
        o = self.options
        if key == "up":
            self.options_index = (self.options_index - 1) % len(OPTION_ITEMS)
        elif key == "down":
            self.options_index = (self.options_index + 1) % len(OPTION_ITEMS)
        elif key == "esc":
            self.state = MENU
        elif key in ("left", "right", "enter"):
            step = -1 if key == "left" else 1
            if item == "Music":
                o.music = not o.music
            elif item == "Sound effects":
                o.sound_effects = not o.sound_effects
            elif item == "Music volume" and key != "enter":
                o.music_volume = max(0, min(MAX_VOLUME, o.music_volume + step))
            elif item == "Starting level" and key != "enter":
                o.start_level = max(0, min(MAX_START_LEVEL, o.start_level + step))
            elif item == "Back" and key == "enter":
                self.state = MENU
