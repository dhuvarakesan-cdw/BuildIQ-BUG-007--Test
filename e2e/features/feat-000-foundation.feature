Feature: FEAT-000 Scheduling Application Foundation

  @FEAT-000 @FAC-001
  Scenario: The patient entry is available and the scheduling API is healthy
    Given the scheduling application is running in isolated preview
    When a patient opens the scheduling home page
    Then the page displays "Clinic Online Scheduling"
    When the health endpoint is requested with GET at "/api/health"
    Then the response has HTTP status 200
    And the JSON body contains only a "status" field with the value "ok"
