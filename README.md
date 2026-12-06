# Block Game

An original falling-block puzzle game written in Python with pygame. Steer the
falling pieces, complete rows to clear them, and see how long you can last as the
pieces fall faster. All the music and sound effects are original chiptunes
generated in code, so the game ships with no audio files.

The full game rules are in [`design.txt`](design.txt).

## Requirements

- Python 3 (developed on 3.12)
- [pygame](https://www.pygame.org/) 2.x, to run the game
- [behave](https://behave.readthedocs.io/), to run the tests

No other libraries are needed. In particular the audio does **not** need numpy.

### Installing on Ubuntu / Debian

```
sudo apt install python3-pygame python3-behave
```

### Installing with pip (other platforms)

```
python3 -m pip install pygame behave
```

## Running

From the repository root:

```
python3 main.py
```

Nothing needs building or compiling. The window appears straight away, but the
music is generated at startup, so expect a pause of about a second before it starts.

### Controls

| Key | Action |
| --- | --- |
| Left / Right | Move sideways (hold to repeat) |
| Down | Soft drop (hold) |
| Space | Hard drop |
| Z | Rotate counter-clockwise |
| X or Up | Rotate clockwise |
| Esc or P | Pause / resume |
| Q (while paused) | Quit to the main menu |

In menus use Up / Down to choose, Enter to select and Esc to go back. In
Options, Left / Right change the selected value.

### Scoring

| Lines cleared at once | Points |
| --- | --- |
| 1 | 100 × (level + 1) |
| 2 | 300 × (level + 1) |
| 3 | 500 × (level + 1) |
| 4 | 800 × (level + 1) |

Soft drop scores 1 point per row and hard drop 2 points per row. The level goes
up every 10 lines, and each level makes the pieces fall faster.

### High scores

The top 10 scores are saved to `scores.txt` next to `main.py` (or next to the
executable, if the game has been packaged). Each line is `INITIALS SCORE LEVEL`,
for example `ABC 12400 7`. To reset the high scores, delete the file. It is
listed in `.gitignore`.

## Testing

The tests are high-level Gherkin scenarios in `features/`, run with behave:

```
behave                                    # everything
behave features/scoring_and_levels.feature  # one feature
behave -n "Hard drop"                     # scenarios whose name matches
```

The tests drive the game logic directly. They don't open a window or play
sound, and the whole suite runs in well under a second.

Many scenarios describe the board as a picture, using one character per cell:

```
Then the bottom of the board looks like
  """
  ..........
  ......@@..
  ....##@@..
  """
```

`.` is an empty cell, `#` is a locked block and `@` is the piece currently
falling. In step text, columns are numbered 0-9 from the left.

## Project layout

```
main.py                  Entry point: window, main loop, keyboard mapping
blockgame/
  pieces.py              Shapes, rotation states, bag-of-7 randomizer
  game.py                Rules of one game: gravity, locking, moving, rotating, scoring
  app.py                 Screens and menus: main menu, pause, game over, options
  scores.py              High score list and scores.txt reading/writing
  audio.py               Chiptune music and sound effect synthesis, pygame playback
  render.py              Drawing every screen with pygame
features/
  *.feature              Gherkin scenarios
  steps/steps.py         Step definitions
  environment.py         Per-scenario setup (temporary high score file)
design.txt               The game design spec
```

`pieces.py`, `game.py`, `app.py` and `scores.py` don't import pygame. Only
`main.py`, `render.py` and `audio.py` use it.

## Packaging (optional)

The game runs straight from source. To make a standalone executable you could
use a tool such as PyInstaller (`pyinstaller --onefile main.py`). This hasn't
been tried yet. The code already handles packaging: in a packaged build,
`scores.txt` is stored next to the executable.
