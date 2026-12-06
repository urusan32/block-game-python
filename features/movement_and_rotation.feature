Feature: Moving and rotating
  Left/Right move the piece and repeat after 170 ms, then every 50 ms.
  Rotation tries column offsets 0, -1, +1, -2, +2 and does nothing if none fit.

  Scenario: Holding a direction auto-repeats
    Given the pieces come in the order T
    And a game has started
    When the player holds Right
    Then the piece has moved 1 column right
    When 169 ms pass
    Then the piece has moved 1 column right
    When 1 ms pass
    Then the piece has moved 2 columns right
    When 50 ms pass
    Then the piece has moved 3 columns right
    When the player releases Right
    And 400 ms pass
    Then the piece has moved 3 columns right

  Scenario: Tapping a direction moves once
    Given the pieces come in the order T
    And a game has started
    When the player presses Left
    And 300 ms pass
    Then the piece has moved 1 column left
    And the "move" sound plays

  Scenario: A piece can't move through a wall
    Given the pieces come in the order T
    And a game has started
    When the player presses Left 5 times
    Then the piece has moved 3 columns left

  Scenario: Rotating clockwise with X
    Given the pieces come in the order T
    And a game has started
    When the player presses X
    Then the top of the board looks like
      """
      ....@.....
      ....@@....
      ....@.....
      """
    And the "rotate" sound plays

  Scenario: Rotating clockwise with Up
    Given the pieces come in the order T
    And a game has started
    When the player presses Up
    Then the top of the board looks like
      """
      ....@.....
      ....@@....
      ....@.....
      """

  Scenario: Rotating counter-clockwise with Z
    Given the pieces come in the order T
    And a game has started
    When the player presses Z
    Then the top of the board looks like
      """
      ....@.....
      ...@@.....
      ....@.....
      """

  Scenario: The top of the board blocks an I piece from standing up at spawn
    Given the pieces come in the order I
    And a game has started
    When the player presses X
    Then the top of the board looks like
      """
      ...@@@@...
      ..........
      """
    When the next gravity tick happens
    And the player presses X
    Then the top of the board looks like
      """
      .....@....
      .....@....
      .....@....
      .....@....
      """

  Scenario: Rotation next to a wall shifts the piece sideways
    Given the pieces come in the order I
    And a game has started
    When the next gravity tick happens
    And the player presses X
    And the player presses Left 5 times
    And the player presses X
    Then the top of the board looks like
      """
      ..........
      ..........
      @@@@......
      ..........
      """

  Scenario: Rotation that fits nowhere does nothing
    Given the pieces come in the order T
    And a game has started
    And the top of the board is
      """
      ..........
      ..........
      #########.
      """
    When the player presses Z
    Then the top of the board looks like
      """
      ....@.....
      ...@@@....
      #########.
      """
