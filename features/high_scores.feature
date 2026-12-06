Feature: Game over and high scores

  Scenario: A top 10 score asks for initials and is saved
    Given there is no high score file
    And the starting level is 2
    And a game has started
    And the player's score is 1234
    When the game ends
    Then the game is over
    And the final score shown is 1234
    And the player is asked for initials
    And no music plays
    When the player types "abx"
    And the player presses Backspace
    And the player types "c"
    Then the entered initials are "ABC"
    When the player presses Enter
    Then the screen is high scores
    And the high score list is
      | initials | score | level |
      | ABC      | 1234  | 2     |
    And entry number 1 is highlighted
    And the high score file contains
      """
      ABC 1234 2
      """
    When the player presses Esc
    Then the screen is main menu

  Scenario: Initials are limited to three letters and need all three
    Given a game has started
    When the game ends
    And the player types "ab"
    And the player presses Enter
    Then the screen is game over
    When the player types "cde"
    Then the entered initials are "ABC"

  Scenario: A new score is placed in order and highlighted
    Given the high score file contains
      """
      AAA 5000 4
      BBB 3000 2
      CCC 1000 1
      """
    And a game has started
    And the player's score is 4000
    When the game ends
    And the player types "new"
    And the player presses Enter
    Then the high score list is
      | initials | score | level |
      | AAA      | 5000  | 4     |
      | NEW      | 4000  | 0     |
      | BBB      | 3000  | 2     |
      | CCC      | 1000  | 1     |
    And entry number 2 is highlighted
    And the high score file contains
      """
      AAA 5000 4
      NEW 4000 0
      BBB 3000 2
      CCC 1000 1
      """

  Scenario: A score outside the top 10 just returns to the menu
    Given the high score file contains
      """
      AAA 1000 1
      BBB 1000 1
      CCC 1000 1
      DDD 1000 1
      EEE 1000 1
      FFF 1000 1
      GGG 1000 1
      HHH 1000 1
      III 1000 1
      JJJ 1000 1
      """
    And a game has started
    And the player's score is 50
    When the game ends
    Then the final score shown is 50
    And the player is not asked for initials
    When the player presses Enter
    Then the screen is main menu

  Scenario: Viewing the high scores from the main menu
    Given the high score file contains
      """
      AAA 100 0
      BBB 300 1
      """
    And the main menu is shown
    When the player presses Down
    And the player presses Enter
    Then the screen is high scores
    And the high score list is
      | initials | score | level |
      | BBB      | 300   | 1     |
      | AAA      | 100   | 0     |
    When the player presses Enter
    Then the screen is main menu

  Scenario: A missing high score file means an empty list
    Given there is no high score file
    And the main menu is shown
    Then the high score list is empty

  Scenario: Unreadable lines are skipped and only the top 10 are kept
    Given the high score file contains
      """
      AAA 100 0
      this line is junk
      BBB 1200 3
      CC 500 1
      DDD -5 1
      EEE 900 2
      FFF 800 2
      GGG 700 2
      HHH 600 1
      III 500 1
      JJJ 400 1
      KKK 300 1
      LLL 200 0
      MMM 1100 3
      """
    And the main menu is shown
    Then the high score list is
      | initials | score | level |
      | BBB      | 1200  | 3     |
      | MMM      | 1100  | 3     |
      | EEE      | 900   | 2     |
      | FFF      | 800   | 2     |
      | GGG      | 700   | 2     |
      | HHH      | 600   | 1     |
      | III      | 500   | 1     |
      | JJJ      | 400   | 1     |
      | KKK      | 300   | 1     |
      | LLL      | 200   | 0     |
