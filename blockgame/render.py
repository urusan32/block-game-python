"""Draws the app's screens with pygame."""

import pygame

from .app import GAME_OVER, HIGH_SCORES, MAIN_MENU_ITEMS, MENU, OPTION_ITEMS, OPTIONS, PAUSED, PLAYING
from .game import HEIGHT, WIDTH
from .pieces import ROTATIONS

CELL = 28
MARGIN = 24
PANEL_WIDTH = 180
BOARD_RECT = pygame.Rect(MARGIN, MARGIN, WIDTH * CELL, HEIGHT * CELL)
PANEL_X = BOARD_RECT.right + MARGIN
WINDOW_SIZE = (PANEL_X + PANEL_WIDTH, BOARD_RECT.bottom + MARGIN)

BACKGROUND = (16, 18, 30)
BOARD_BG = (26, 29, 46)
GRID = (36, 40, 62)
TEXT = (232, 234, 242)
DIM = (140, 146, 172)
ACCENT = (247, 196, 86)

# Block Game's own palette.
PIECE_COLORS = {
    "I": (238, 112, 92),   # coral
    "O": (106, 214, 160),  # mint
    "T": (244, 196, 84),   # gold
    "S": (98, 164, 236),   # sky
    "Z": (176, 138, 232),  # lavender
    "J": (232, 118, 170),  # rose
    "L": (168, 214, 88),   # lime
}
UNKNOWN_COLOR = (130, 134, 156)


def _shade(color, amount):
    return tuple(max(0, min(255, int(c * amount))) for c in color)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.title_font = pygame.font.Font(None, 72)
        self.large_font = pygame.font.Font(None, 44)
        self.font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 24)

    # --- helpers ----------------------------------------------------------

    def _text(self, text, font, color, **position):
        surface = font.render(text, True, color)
        rect = surface.get_rect(**position)
        self.screen.blit(surface, rect)
        return rect

    def _block(self, x, y, color, size=CELL):
        rect = pygame.Rect(x + 1, y + 1, size - 2, size - 2)
        pygame.draw.rect(self.screen, color, rect)
        light, dark = _shade(color, 1.3), _shade(color, 0.6)
        pygame.draw.line(self.screen, light, rect.topleft, rect.topright, 2)
        pygame.draw.line(self.screen, light, rect.topleft, rect.bottomleft, 2)
        pygame.draw.line(self.screen, dark, rect.bottomleft, rect.bottomright, 2)
        pygame.draw.line(self.screen, dark, rect.topright, rect.bottomright, 2)

    def _decoration(self, y):
        """A row of the seven shapes' colours under the title."""
        size = 22
        x = WINDOW_SIZE[0] // 2 - (len(PIECE_COLORS) * size) // 2
        for i, color in enumerate(PIECE_COLORS.values()):
            self._block(x + i * size, y, color, size)

    # --- screens ------------------------------------------------------------

    def draw(self, app):
        self.screen.fill(BACKGROUND)
        if app.state == MENU:
            self._main_menu(app)
        elif app.state == OPTIONS:
            self._options(app)
        elif app.state == HIGH_SCORES:
            self._high_scores(app)
        elif app.state in (PLAYING, PAUSED, GAME_OVER):
            self._playing(app)

    def _main_menu(self, app):
        cx = WINDOW_SIZE[0] // 2
        self._text("BLOCK GAME", self.title_font, TEXT, center=(cx, 130))
        self._decoration(175)
        for i, item in enumerate(MAIN_MENU_ITEMS):
            selected = i == app.menu_index
            label = f"> {item} <" if selected else item
            self._text(label, self.large_font, ACCENT if selected else TEXT, center=(cx, 280 + i * 56))
        self._text("Arrows to choose, Enter to select", self.small_font, DIM,
                   center=(cx, WINDOW_SIZE[1] - 40))

    def _options(self, app):
        cx = WINDOW_SIZE[0] // 2
        self._text("OPTIONS", self.large_font, TEXT, center=(cx, 100))
        for i, item in enumerate(OPTION_ITEMS):
            selected = i == app.options_index
            color = ACCENT if selected else TEXT
            y = 200 + i * 56
            if item == "Back":
                self._text("Back", self.font, color, center=(cx, y))
                continue
            value = app.option_text(item)
            if selected:
                value = f"< {value} >"
            self._text(item, self.font, color, midleft=(70, y))
            self._text(value, self.font, color, midright=(WINDOW_SIZE[0] - 70, y))
        self._text("Left/Right change, Esc back", self.small_font, DIM,
                   center=(cx, WINDOW_SIZE[1] - 40))

    def _high_scores(self, app):
        cx = WINDOW_SIZE[0] // 2
        self._text("HIGH SCORES", self.large_font, TEXT, center=(cx, 80))
        entries = app.scores.entries
        if not entries:
            self._text("No scores yet", self.font, DIM, center=(cx, 260))
        else:
            y0 = 150
            self._text("SCORE", self.small_font, DIM, midright=(380, y0 - 32))
            self._text("LEVEL", self.small_font, DIM, midright=(470, y0 - 32))
            for i, e in enumerate(entries):
                y = y0 + i * 38
                color = ACCENT if i == app.highlight else TEXT
                self._text(f"{i + 1}.", self.font, color, midright=(100, y))
                self._text(e.initials, self.font, color, midleft=(120, y))
                self._text(str(e.score), self.font, color, midright=(380, y))
                self._text(str(e.level), self.font, color, midright=(470, y))
        self._text("Enter or Esc to return", self.small_font, DIM, center=(cx, WINDOW_SIZE[1] - 40))

    def _playing(self, app):
        game = app.game
        self._panel(app)
        pygame.draw.rect(self.screen, BOARD_BG, BOARD_RECT)
        if app.play_area_visible and game is not None:
            self._board(game)
        if app.state == PAUSED:
            self._paused()
        elif app.state == GAME_OVER:
            self._game_over(app)
        pygame.draw.rect(self.screen, GRID, BOARD_RECT.inflate(4, 4), 2)

    def _board(self, game):
        for c in range(1, WIDTH):
            x = BOARD_RECT.x + c * CELL
            pygame.draw.line(self.screen, GRID, (x, BOARD_RECT.top), (x, BOARD_RECT.bottom))
        for r in range(1, HEIGHT):
            y = BOARD_RECT.y + r * CELL
            pygame.draw.line(self.screen, GRID, (BOARD_RECT.left, y), (BOARD_RECT.right, y))
        for r, row in enumerate(game.board):
            for c, kind in enumerate(row):
                if kind is not None:
                    self._block(BOARD_RECT.x + c * CELL, BOARD_RECT.y + r * CELL,
                                PIECE_COLORS.get(kind, UNKNOWN_COLOR))
        if game.current is not None:
            color = PIECE_COLORS[game.current.kind]
            for r, c in game.current.cells():
                self._block(BOARD_RECT.x + c * CELL, BOARD_RECT.y + r * CELL, color)

    def _panel(self, app):
        game = app.game
        x = PANEL_X
        self._text("NEXT", self.small_font, DIM, topleft=(x, MARGIN))
        box = pygame.Rect(x, MARGIN + 24, 4 * CELL, 3 * CELL)
        pygame.draw.rect(self.screen, BOARD_BG, box)
        if game is not None and app.state != PAUSED:
            cells = ROTATIONS[game.next_kind][0]
            rows = [r for r, _ in cells]
            cols = [c for _, c in cells]
            w = (max(cols) - min(cols) + 1) * CELL
            h = (max(rows) - min(rows) + 1) * CELL
            ox = box.centerx - w // 2 - min(cols) * CELL
            oy = box.centery - h // 2 - min(rows) * CELL
            for r, c in cells:
                self._block(ox + c * CELL, oy + r * CELL, PIECE_COLORS[game.next_kind])

        score, level, lines = (game.score, game.level, game.lines) if game else (app.final_score, app.final_level, 0)
        y = box.bottom + 36
        for label, value in (("SCORE", score), ("LEVEL", level), ("LINES", lines)):
            self._text(label, self.small_font, DIM, topleft=(x, y))
            self._text(str(value), self.large_font, TEXT, topleft=(x, y + 20))
            y += 80

    def _overlay(self, height):
        rect = pygame.Rect(0, 0, BOARD_RECT.width - 20, height)
        rect.center = BOARD_RECT.center
        shade = pygame.Surface(rect.size, pygame.SRCALPHA)
        shade.fill((10, 11, 20, 225))
        self.screen.blit(shade, rect)
        pygame.draw.rect(self.screen, GRID, rect, 2)
        return rect

    def _paused(self):
        cx, cy = BOARD_RECT.center
        self._text("PAUSED", self.large_font, ACCENT, center=(cx, cy - 40))
        self._text("Esc / P  resume", self.small_font, TEXT, center=(cx, cy + 10))
        self._text("Q  quit to menu", self.small_font, TEXT, center=(cx, cy + 40))

    def _game_over(self, app):
        rect = self._overlay(240 if app.entering_initials else 180)
        cx = rect.centerx
        y = rect.top + 40
        self._text("GAME OVER", self.large_font, ACCENT, center=(cx, y))
        self._text(f"Score {app.final_score}", self.font, TEXT, center=(cx, y + 46))
        if app.entering_initials:
            self._text("New high score!", self.small_font, TEXT, center=(cx, y + 90))
            slots = "  ".join(app.initials[i] if i < len(app.initials) else "_" for i in range(3))
            self._text(slots, self.large_font, ACCENT, center=(cx, y + 130))
            self._text("Type initials, Enter", self.small_font, DIM, center=(cx, y + 172))
        else:
            self._text("Press Enter", self.small_font, DIM, center=(cx, y + 96))
