"""The rules of a single game of Block Game. No pygame dependency.

Time is measured in milliseconds and supplied through update(dt).
"""

from .pieces import ROTATIONS, SPAWN_POSITIONS, BagRandomizer

WIDTH = 10
HEIGHT = 20

GRAVITY_BY_LEVEL = [800, 720, 630, 550, 470, 380, 300, 220, 130, 100]
SOFT_DROP_INTERVAL = 50
AUTO_REPEAT_DELAY = 170
AUTO_REPEAT_INTERVAL = 50
LINE_CLEAR_POINTS = {1: 100, 2: 300, 3: 500, 4: 800}
SOFT_DROP_POINTS_PER_ROW = 1
HARD_DROP_POINTS_PER_ROW = 2
ROTATION_KICKS = (0, -1, 1, -2, 2)
LINES_PER_LEVEL = 10


def gravity_interval(level):
    if level < len(GRAVITY_BY_LEVEL):
        return GRAVITY_BY_LEVEL[level]
    if level <= 12:
        return 80
    if level <= 15:
        return 70
    return 50


def spawn_offsets():
    """Column offsets tried when spawning: 0, -1, +1, -2, +2, ..."""
    yield 0
    for distance in range(1, WIDTH):
        yield -distance
        yield distance


class Piece:
    __slots__ = ("kind", "rotation", "row", "col")

    def __init__(self, kind, rotation, row, col):
        self.kind = kind
        self.rotation = rotation
        self.row = row
        self.col = col

    def cells(self):
        return [(self.row + r, self.col + c) for r, c in ROTATIONS[self.kind][self.rotation]]

    def moved(self, drow=0, dcol=0, rotation=None):
        return Piece(
            self.kind,
            self.rotation if rotation is None else rotation,
            self.row + drow,
            self.col + dcol,
        )


class Game:
    def __init__(self, start_level=0, randomizer=None):
        self.board = [[None] * WIDTH for _ in range(HEIGHT)]
        self.randomizer = randomizer or BagRandomizer()
        self.start_level = start_level
        self.score = 0
        self.lines = 0
        self.game_over = False
        self.events = []  # sound/game events for the front end: "move", "rotate", ...
        self.current = None
        self.gravity_timer = 0
        self.soft_drop = False
        self._held_directions = []  # -1 / +1, most recently pressed last
        self._repeat_timer = 0
        self._repeating = False
        self.next_kind = self.randomizer.next()
        self.spawn()

    # --- derived values -------------------------------------------------

    @property
    def level(self):
        return self.start_level + self.lines // LINES_PER_LEVEL

    @property
    def gravity_interval(self):
        return gravity_interval(self.level)

    @property
    def tick_interval(self):
        if self.soft_drop:
            return min(self.gravity_interval, SOFT_DROP_INTERVAL)
        return self.gravity_interval

    def fits(self, piece):
        for r, c in piece.cells():
            if not (0 <= r < HEIGHT and 0 <= c < WIDTH):
                return False
            if self.board[r][c] is not None:
                return False
        return True

    # --- piece lifecycle -----------------------------------------------

    def spawn(self, kind=None):
        """Release the next piece (or the given kind) at the top of the board.

        Returns False, and ends the game, if there is no room for it.
        """
        if kind is None:
            kind = self.next_kind
            self.next_kind = self.randomizer.next()
        row, col = SPAWN_POSITIONS[kind]
        start = Piece(kind, 0, row, col)
        self.gravity_timer = 0
        for offset in spawn_offsets():
            candidate = start.moved(dcol=offset)
            if self.fits(candidate):
                self.current = candidate
                return True
        self.current = None
        self.game_over = True
        self.events.append("gameover")
        return False

    def _lock(self):
        for r, c in self.current.cells():
            self.board[r][c] = self.current.kind
        self.current = None
        self.events.append("lock")

        full_rows = [r for r in range(HEIGHT) if all(cell is not None for cell in self.board[r])]
        if full_rows:
            old_level = self.level
            for r in full_rows:
                del self.board[r]
                self.board.insert(0, [None] * WIDTH)
            cleared = len(full_rows)
            self.score += LINE_CLEAR_POINTS[cleared] * (old_level + 1)
            self.lines += cleared
            self.events.append("clear4" if cleared == 4 else "clear")
            if self.level > old_level:
                self.events.append("levelup")

        self.spawn()

    # --- player actions -------------------------------------------------

    def move(self, dcol):
        if self.current is None:
            return False
        candidate = self.current.moved(dcol=dcol)
        if self.fits(candidate):
            self.current = candidate
            self.events.append("move")
            return True
        return False

    def rotate(self, direction):
        """Rotate clockwise (direction=1) or counter-clockwise (direction=-1)."""
        if self.current is None:
            return False
        rotation = (self.current.rotation + direction) % 4
        for kick in ROTATION_KICKS:
            candidate = self.current.moved(dcol=kick, rotation=rotation)
            if self.fits(candidate):
                self.current = candidate
                self.events.append("rotate")
                return True
        return False

    def hard_drop(self):
        if self.current is None:
            return
        rows = 0
        while self.fits(self.current.moved(drow=1)):
            self.current = self.current.moved(drow=1)
            rows += 1
        self.score += rows * HARD_DROP_POINTS_PER_ROW
        self._lock()

    def tick(self):
        """One gravity tick: move down a row, or lock if that is not possible."""
        if self.current is None:
            return
        below = self.current.moved(drow=1)
        if self.fits(below):
            self.current = below
            if self.soft_drop:
                self.score += SOFT_DROP_POINTS_PER_ROW
        else:
            self._lock()

    # --- held keys ------------------------------------------------------

    def press(self, action):
        if self.game_over:
            return
        if action in ("left", "right"):
            direction = -1 if action == "left" else 1
            if direction in self._held_directions:
                return
            self._held_directions.append(direction)
            self._repeat_timer = 0
            self._repeating = False
            self.move(direction)
        elif action == "down":
            if not self.soft_drop:
                self.soft_drop = True
                # At most one immediate tick when soft drop starts.
                self.gravity_timer = min(self.gravity_timer, self.tick_interval)

    def release(self, action):
        if action in ("left", "right"):
            direction = -1 if action == "left" else 1
            if direction not in self._held_directions:
                return
            was_active = self._held_directions[-1] == direction
            self._held_directions.remove(direction)
            if was_active:
                self._repeat_timer = 0
                self._repeating = False
        elif action == "down":
            self.soft_drop = False

    def release_all(self):
        self._held_directions = []
        self._repeat_timer = 0
        self._repeating = False
        self.soft_drop = False

    # --- time -----------------------------------------------------------

    def update(self, dt):
        if self.game_over:
            return

        if self._held_directions:
            direction = self._held_directions[-1]
            self._repeat_timer += dt
            if not self._repeating and self._repeat_timer >= AUTO_REPEAT_DELAY:
                self._repeat_timer -= AUTO_REPEAT_DELAY
                self._repeating = True
                self.move(direction)
            if self._repeating:
                while self._repeat_timer >= AUTO_REPEAT_INTERVAL:
                    self._repeat_timer -= AUTO_REPEAT_INTERVAL
                    self.move(direction)

        self.gravity_timer += dt
        while not self.game_over and self.gravity_timer >= self.tick_interval:
            self.gravity_timer -= self.tick_interval
            self.tick()
