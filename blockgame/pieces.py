"""Piece shapes, rotation states and the piece randomizers."""

import random

KINDS = "IOTSZJL"

# Each shape is (box size, cells in the starting rotation as (row, col) in the box).
# Starting rotations keep the piece within the top two rows of its box
# (the I piece sits in box row 1, see SPAWN_POSITIONS).
SHAPES = {
    "I": (4, [(1, 0), (1, 1), (1, 2), (1, 3)]),
    "O": (2, [(0, 0), (0, 1), (1, 0), (1, 1)]),
    "T": (3, [(0, 1), (1, 0), (1, 1), (1, 2)]),
    "S": (3, [(0, 1), (0, 2), (1, 0), (1, 1)]),
    "Z": (3, [(0, 0), (0, 1), (1, 1), (1, 2)]),
    "J": (3, [(0, 0), (1, 0), (1, 1), (1, 2)]),
    "L": (3, [(0, 2), (1, 0), (1, 1), (1, 2)]),
}


def _rotation_states(size, cells):
    states = [sorted(cells)]
    for _ in range(3):
        # Rotate clockwise within the box.
        cells = [(c, size - 1 - r) for r, c in cells]
        states.append(sorted(cells))
    return states


# ROTATIONS[kind][state] -> list of (row, col) offsets within the box.
# State 0 is the starting rotation; state + 1 is a clockwise turn.
ROTATIONS = {kind: _rotation_states(*shape) for kind, shape in SHAPES.items()}

# Board position (row, col) of each piece's box when it spawns, so that the
# piece lies in the top two rows and is centred on columns 3-6.
SPAWN_POSITIONS = {kind: (-1 if kind == "I" else 0, 4 if kind == "O" else 3) for kind in KINDS}


class BagRandomizer:
    """Deals pieces from shuffled bags that each hold all 7 shapes once."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self._bag = []

    def next(self):
        if not self._bag:
            self._bag = list(KINDS)
            self.rng.shuffle(self._bag)
        return self._bag.pop()


class SequenceRandomizer:
    """Deals a fixed sequence of pieces, repeating it forever (used by tests)."""

    def __init__(self, kinds):
        self.kinds = list(kinds)
        self._index = 0

    def next(self):
        kind = self.kinds[self._index % len(self.kinds)]
        self._index += 1
        return kind
