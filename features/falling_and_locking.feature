Feature: Falling, soft drop, hard drop and locking
  Pieces fall one row per gravity tick. A piece locks only on a gravity tick
  where it cannot move down, so it can still be slid away before that tick.

  Scenario: A piece falls one row per gravity tick
    Given the pieces come in the order T
    And a game has started
    When 799 ms pass
    Then the piece has moved down 0 rows
    When 1 ms pass
    Then the piece has moved down 1 row

  Scenario: A resting piece locks on the next gravity tick
    Given the pieces come in the order O
    And a game has started
    And the bottom of the board is
      """
      ....##....
      """
    And the current piece is lowered until it rests
    When 799 ms pass
    Then the bottom of the board looks like
      """
      ....@@....
      ....@@....
      ....##....
      """
    When 1 ms pass
    Then the bottom of the board looks like
      """
      ....##....
      ....##....
      ....##....
      """
    And the "lock" sound plays
    And the top of the board looks like
      """
      ....@@....
      ....@@....
      """

  Scenario: Sliding a resting piece off the stack before the tick keeps it falling
    Given the pieces come in the order O
    And a game has started
    And the bottom of the board is
      """
      ....##....
      """
    And the current piece is lowered until it rests
    When the player presses Right 2 times
    And 800 ms pass
    Then the bottom of the board looks like
      """
      ..........
      ......@@..
      ....##@@..
      """

  Scenario: Holding Down soft drops a row every 50 ms for 1 point per row
    Given the pieces come in the order T
    And a game has started
    When the player holds Down
    And 500 ms pass
    Then the piece has moved down 10 rows
    And the score is 10

  Scenario: A soft-dropped piece still locks on a failed tick
    Given the pieces come in the order T
    And a game has started
    When the player holds Down
    And 900 ms pass
    Then the piece has moved down 18 rows
    When 50 ms pass
    Then the bottom of the board looks like
      """
      ....#.....
      ...###....
      """
    And the score is 18

  Scenario: Releasing Down returns to normal speed
    Given the pieces come in the order T
    And a game has started
    When the player holds Down
    And 100 ms pass
    And the player releases Down
    And 700 ms pass
    Then the piece has moved down 2 rows

  Scenario: Hard drop drops and locks immediately for 2 points per row
    Given the pieces come in the order T
    And a game has started
    When the player presses Space
    Then the bottom of the board looks like
      """
      ....#.....
      ...###....
      """
    And the score is 36
