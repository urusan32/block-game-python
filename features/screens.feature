Feature: Menus, pausing and options

  Scenario: The main menu
    Given the main menu is shown
    Then the main menu shows Start, High Scores, Options, Exit
    And the music playing is the "menu" theme

  Scenario: Starting a game
    Given the main menu is shown
    When the player presses Enter
    Then the screen is playing
    And the play area is visible
    And the music playing is the "game" theme

  Scenario: Exiting
    Given the main menu is shown
    When the player presses Up
    And the player presses Enter
    Then the app has exited

  Scenario: Pausing hides the play area and stops time
    Given the main menu is shown
    When the player presses Enter
    And the player presses Esc
    Then the screen is paused
    And the play area is hidden
    When 2000 ms pass
    Then the piece has moved down 0 rows
    When the player presses P
    Then the screen is playing
    And the play area is visible

  Scenario: P also pauses
    Given a game has started
    When the player presses P
    Then the screen is paused

  Scenario: Quitting to the main menu from pause
    Given a game has started
    When the player presses Esc
    And the player presses Q
    Then the screen is main menu
    And the music playing is the "menu" theme

  Scenario: Q does nothing while playing
    Given a game has started
    When the player presses Q
    Then the screen is playing

  Scenario: Choosing a starting level in the options
    Given the main menu is shown
    When the player presses Down 2 times
    And the player presses Enter
    Then the screen is options
    When the player presses Down 3 times
    And the player presses Right 3 times
    Then the option "Starting level" is 3
    When the player presses Esc
    And the player presses Up 2 times
    And the player presses Enter
    Then the screen is playing
    And the level is 3
    And the gravity interval is 550 ms

  Scenario: Option values stay within their range
    Given the main menu is shown
    When the player presses Down 2 times
    And the player presses Enter
    Then the option "Music volume" is 7
    When the player presses Down
    And the player presses Right 5 times
    Then the option "Music volume" is 10
    When the player presses Left 12 times
    Then the option "Music volume" is 0
    When the player presses Down 2 times
    And the player presses Left
    Then the option "Starting level" is 0
    When the player presses Right 12 times
    Then the option "Starting level" is 9

  Scenario: Turning the music off
    Given the main menu is shown
    When the player presses Down 2 times
    And the player presses Enter
    And the player presses Enter
    Then the option "Music" is Off
    And no music plays

  Scenario: Turning sound effects off
    Given the main menu is shown
    When the player presses Down 2 times
    And the player presses Enter
    And the player presses Down 2 times
    And the player presses Right
    Then the option "Sound effects" is Off
    When the player presses Esc
    And the player presses Up 2 times
    And the player presses Enter
    And the player presses Left
    And the player presses Space
    Then no sound effects play

  Scenario: Back leaves the options
    Given the main menu is shown
    When the player presses Down 2 times
    And the player presses Enter
    And the player presses Up
    And the player presses Enter
    Then the screen is main menu
