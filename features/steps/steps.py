import random

from behave import given, step, then, use_step_matcher, when

from blockgame.app import MAIN_MENU_ITEMS, App
from blockgame.game import HEIGHT, WIDTH
from blockgame.pieces import KINDS, BagRandomizer, SequenceRandomizer
from blockgame.scores import Entry

KEY_NAMES = {"Left": "left", "Right": "right", "Up": "up", "Down": "down", "Enter": "enter",
             "Esc": "esc", "Space": "space", "Backspace": "backspace"}


# --- helpers ---------------------------------------------------------------

def get_app(context):
    if context.app is None:
        def randomizer():
            if context.piece_order:
                return SequenceRandomizer(context.piece_order)
            return BagRandomizer(random.Random(1))
        context.app = App(context.scores_path, randomizer)
    return context.app


def game(context):
    return get_app(context).game


def collect_sounds(context):
    context.sounds.extend(context.app.drain_sounds())


def key(name):
    return KEY_NAMES.get(name, name.lower())


def advance(context, ms):
    app = get_app(context)
    for _ in range(ms):
        app.update(1)
    collect_sounds(context)


def picture(g):
    rows = [["#" if cell is not None else "." for cell in row] for row in g.board]
    if g.current is not None:
        for r, c in g.current.cells():
            if 0 <= r < HEIGHT:
                rows[r][c] = "@"
    return ["".join(row) for row in rows]


def text_rows(context):
    return [line.strip() for line in context.text.strip().splitlines()]


def set_rows(g, first_row, rows):
    for i, line in enumerate(rows):
        assert len(line) == WIDTH, f"board rows must be {WIDTH} wide: {line!r}"
        g.board[first_row + i] = [None if ch == "." else "#" for ch in line]


def remember_position(context):
    current = game(context).current
    context.start_position = (current.row, current.col) if current else None


# --- setup -----------------------------------------------------------------

@given("the pieces come in the order {order}")
def step_piece_order(context, order):
    context.piece_order = [k.strip() for k in order.split(",")]


@given("the starting level is {level:d}")
def step_start_level(context, level):
    get_app(context).options.start_level = level


@given("the main menu is shown")
def step_main_menu(context):
    assert get_app(context).state == "main menu"


@given("a game has started")
def step_game_started(context):
    get_app(context).start_game()
    remember_position(context)


@given("the top of the board is")
def step_top_of_board(context):
    set_rows(game(context), 0, text_rows(context))


@given("the bottom of the board is")
def step_bottom_of_board(context):
    rows = text_rows(context)
    set_rows(game(context), HEIGHT - len(rows), rows)


@given("the bottom {n:d} rows are full except column {column:d}")
def step_bottom_rows_full(context, n, column):
    line = "".join("." if c == column else "#" for c in range(WIDTH))
    set_rows(game(context), HEIGHT - n, [line] * n)


@given("{n:d} lines have been cleared")
def step_lines_cleared(context, n):
    game(context).lines = n


@given("the player's score is {score:d}")
def step_score(context, score):
    game(context).score = score


@step("the current piece is lowered until it rests")
def step_lower_until_rests(context):
    g = game(context)
    while g.fits(g.current.moved(drow=1)):
        g.current = g.current.moved(drow=1)
    g.gravity_timer = 0
    remember_position(context)


@given("the high score file contains")
def step_write_score_file(context):
    with open(context.scores_path, "w", encoding="utf-8") as f:
        f.write(context.text + "\n")


@given("there is no high score file")
def step_no_score_file(context):
    pass


@given("a bag randomizer with seed {seed:d}")
def step_bag(context, seed):
    context.randomizer = BagRandomizer(random.Random(seed))


# --- actions ---------------------------------------------------------------

@when("{n:d} pieces are drawn")
def step_draw_pieces(context, n):
    context.drawn = [context.randomizer.next() for _ in range(n)]


@when("{ms:d} ms pass")
def step_time_passes(context, ms):
    advance(context, ms)


@when("the next gravity tick happens")
def step_next_tick(context):
    g = game(context)
    advance(context, g.tick_interval - g.gravity_timer)


@when("the player presses {name} {n:d} times")
def step_press_n(context, name, n):
    for _ in range(n):
        step_press(context, name)


@step("the player presses {name}")
def step_press(context, name):
    app = get_app(context)
    previous_game = app.game
    app.key_down(key(name))
    app.key_up(key(name))
    collect_sounds(context)
    if app.game is not None and app.game is not previous_game:
        remember_position(context)


@when("the player holds {name}")
def step_hold(context, name):
    get_app(context).key_down(key(name))
    collect_sounds(context)


@when("the player releases {name}")
def step_release(context, name):
    get_app(context).key_up(key(name))
    collect_sounds(context)


@when('the player types "{letters}"')
def step_type(context, letters):
    for ch in letters:
        step_press(context, ch)


@when("the next piece spawns")
def step_spawn(context):
    game(context).spawn()
    context.app.update(0)
    collect_sounds(context)


@when("the game ends")
def step_game_ends(context):
    set_rows(game(context), 0, [".#.#.#.#.#", "#.#.#.#.#."])
    step_spawn(context)


# --- checks ----------------------------------------------------------------

@then("each group of 7 consecutive pieces contains every shape once")
def step_check_bags(context):
    for i in range(0, len(context.drawn), 7):
        assert sorted(context.drawn[i:i + 7]) == sorted(KINDS), context.drawn[i:i + 7]


@then("the top of the board looks like")
def step_check_top(context):
    expected = text_rows(context)
    actual = picture(game(context))[:len(expected)]
    assert actual == expected, "\n" + "\n".join(actual)


@then("the bottom of the board looks like")
def step_check_bottom(context):
    expected = text_rows(context)
    actual = picture(game(context))[-len(expected):]
    assert actual == expected, "\n" + "\n".join(actual)


@then("the score is {score:d}")
def step_check_score(context, score):
    assert game(context).score == score, game(context).score


@then("the level is {level:d}")
def step_check_level(context, level):
    assert game(context).level == level, game(context).level


@then("the lines cleared count is {n:d}")
def step_check_lines(context, n):
    assert game(context).lines == n, game(context).lines


@then("the gravity interval is {ms:d} ms")
def step_check_interval(context, ms):
    assert game(context).gravity_interval == ms, game(context).gravity_interval


@then("the current piece is {kind}")
def step_check_current(context, kind):
    assert game(context).current.kind == kind, game(context).current.kind


@then("the next piece shown is {kind}")
def step_check_next(context, kind):
    assert game(context).next_kind == kind, game(context).next_kind


@then("the game is over")
def step_check_game_over(context):
    assert game(context) is None or game(context).game_over
    assert context.app.state == "game over", context.app.state


@then("the game is not over")
def step_check_not_over(context):
    assert not game(context).game_over


@then("the screen is {screen}")
def step_check_screen(context, screen):
    assert get_app(context).state == screen, get_app(context).state


@then("the play area is {visibility}")
def step_check_play_area(context, visibility):
    assert get_app(context).play_area_visible == (visibility == "visible")


@then('the "{sound}" sound plays')
def step_check_sound(context, sound):
    assert sound in context.sounds, context.sounds


@then('the "{sound}" sound does not play')
def step_check_no_sound(context, sound):
    assert sound not in context.sounds, context.sounds


@then("no sound effects play")
def step_check_silence(context):
    assert context.sounds == [], context.sounds


@then("the main menu shows {items}")
def step_check_menu_items(context, items):
    assert MAIN_MENU_ITEMS == [i.strip() for i in items.split(",")], MAIN_MENU_ITEMS


@then('the option "{name}" is {value}')
def step_check_option(context, name, value):
    assert get_app(context).option_text(name) == value, get_app(context).option_text(name)


@then('the music playing is the "{track}" theme')
def step_check_music(context, track):
    assert get_app(context).music_track == track, get_app(context).music_track


@then("no music plays")
def step_check_no_music(context):
    assert get_app(context).music_track is None, get_app(context).music_track


@then("the app has exited")
def step_check_exit(context):
    assert not get_app(context).running


@then("the final score shown is {score:d}")
def step_check_final_score(context, score):
    assert get_app(context).final_score == score, get_app(context).final_score


@then("the player is asked for initials")
def step_check_asked(context):
    assert get_app(context).entering_initials


@then("the player is not asked for initials")
def step_check_not_asked(context):
    assert not get_app(context).entering_initials


@then('the entered initials are "{initials}"')
def step_check_initials(context, initials):
    assert get_app(context).initials == initials, get_app(context).initials


@then("the high score list is")
def step_check_score_list(context):
    expected = [Entry(row["initials"], int(row["score"]), int(row["level"])) for row in context.table]
    actual = get_app(context).scores.entries
    assert actual == expected, actual


@then("the high score list is empty")
def step_check_score_list_empty(context):
    assert get_app(context).scores.entries == []


@then("entry number {n:d} is highlighted")
def step_check_highlight(context, n):
    assert get_app(context).highlight == n - 1, get_app(context).highlight


@then("the high score file contains")
def step_check_score_file(context):
    with open(context.scores_path, encoding="utf-8") as f:
        actual = f.read().splitlines()
    assert actual == text_rows(context), actual


use_step_matcher("re")


@then(r"the piece has moved (?P<n>\d+) columns? (?P<direction>left|right)")
def step_check_moved_columns(context, n, direction):
    moved = game(context).current.col - context.start_position[1]
    expected = int(n) * (1 if direction == "right" else -1)
    assert moved == expected, moved


@then(r"the piece has moved down (?P<n>\d+) rows?")
def step_check_moved_rows(context, n):
    moved = game(context).current.row - context.start_position[0]
    assert moved == int(n), moved


use_step_matcher("parse")
