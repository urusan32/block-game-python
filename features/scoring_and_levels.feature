Feature: Line clears, scoring, levels and speed

  Scenario Outline: Clearing lines scores by the number of lines times (level + 1)
    Given the pieces come in the order I
    And the starting level is <level>
    And a game has started
    And the bottom <lines> rows are full except column 5
    When the next gravity tick happens
    And the player presses X
    And the current piece is lowered until it rests
    And the next gravity tick happens
    Then the score is <score>
    And the lines cleared count is <lines>
    And the "<sound>" sound plays

    Examples:
      | level | lines | score | sound  |
      | 0     | 1     | 100   | clear  |
      | 0     | 2     | 300   | clear  |
      | 0     | 3     | 500   | clear  |
      | 0     | 4     | 800   | clear4 |
      | 3     | 4     | 3200  | clear4 |
      | 9     | 2     | 3000  | clear  |

  Scenario: Cleared rows disappear and the rows above move down
    Given the pieces come in the order I
    And a game has started
    And the bottom of the board is
      """
      ##........
      ###.###...
      ###.######
      """
    When the next gravity tick happens
    And the player presses X
    And the player presses Left 2 times
    And the player presses Space
    Then the bottom of the board looks like
      """
      ..........
      ..........
      ...#......
      ##.#......
      #######...
      """
    And the lines cleared count is 1

  Scenario: Every 10 lines raises the level, scored at the old level
    Given the pieces come in the order I
    And a game has started
    And 9 lines have been cleared
    And the bottom 1 rows are full except column 5
    When the next gravity tick happens
    And the player presses X
    And the current piece is lowered until it rests
    And the next gravity tick happens
    Then the score is 100
    And the level is 1
    And the gravity interval is 720 ms
    And the "levelup" sound plays

  Scenario: The starting level is added to the level from lines
    Given the starting level is 4
    And a game has started
    And 25 lines have been cleared
    Then the level is 6

  Scenario Outline: Gravity speeds up with the level
    Given the starting level is <level>
    And a game has started
    Then the gravity interval is <interval> ms

    Examples:
      | level | interval |
      | 0     | 800      |
      | 1     | 720      |
      | 5     | 380      |
      | 9     | 100      |

  Scenario Outline: Gravity at high levels
    Given a game has started
    And <lines> lines have been cleared
    Then the level is <level>
    And the gravity interval is <interval> ms

    Examples:
      | lines | level | interval |
      | 100   | 10    | 80       |
      | 120   | 12    | 80       |
      | 130   | 13    | 70       |
      | 150   | 15    | 70       |
      | 160   | 16    | 50       |
      | 300   | 30    | 50       |
