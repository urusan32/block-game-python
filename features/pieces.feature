Feature: Pieces and spawning
  Pieces come from a bag of 7 and appear centred in the top two rows.
  If the start position is blocked, nearby columns are tried; if none fit, the game ends.

  Scenario: Every group of 7 pieces contains each shape once
    Given a bag randomizer with seed 42
    When 70 pieces are drawn
    Then each group of 7 consecutive pieces contains every shape once

  Scenario: The next piece is shown
    Given the pieces come in the order T, S, Z
    And a game has started
    Then the current piece is T
    And the next piece shown is S

  Scenario Outline: Pieces spawn centred in the top two rows
    Given the pieces come in the order <piece>
    And a game has started
    Then the top of the board looks like
      """
      <row 0>
      <row 1>
      ..........
      """

    Examples:
      | piece | row 0      | row 1      |
      | I     | ...@@@@... | .......... |
      | O     | ....@@.... | ....@@.... |
      | T     | ....@..... | ...@@@.... |
      | S     | ....@@.... | ...@@..... |
      | Z     | ...@@..... | ....@@.... |
      | J     | ...@...... | ...@@@.... |
      | L     | .....@.... | ...@@@.... |

  Scenario: A blocked start position shifts the piece to the nearest free columns
    Given the pieces come in the order O, T
    And a game has started
    And the top of the board is
      """
      ..........
      ....#.....
      """
    When the next piece spawns
    Then the top of the board looks like
      """
      ..@.......
      .@@@#.....
      """

  Scenario: The game ends when a piece locks and the next one has no room
    Given the pieces come in the order O
    And a game has started
    And the top of the board is
      """
      .#.#...#.#
      #.#.....#.
      #########.
      """
    When the player presses Space
    Then the game is over
    And the "gameover" sound plays
