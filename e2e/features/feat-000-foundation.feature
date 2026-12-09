Feature: FEAT-000 React Webpack Foundation

  @FEAT-000 @FAC-001
  Scenario: Open the task list without signing in
    Given the app is available
    When I open the home page
    Then I see "My tasks" without being asked to sign in
