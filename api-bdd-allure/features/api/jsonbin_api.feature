Feature: JSONBin Public API CRUD
  # As a user of JSONBin public API
  # I want to be able to create, read, and delete bins
  # So that I can manage my data via API

  Background:
    Given I have a valid JSONBin API key

  @tag1
  Scenario Outline: Create a bin with additional fields
    When I create a new bin with data
      | key      | value         |
      | name     | <name>        |
      | email    | <email>       |
      | role     | <role>        |
      | active   | <active>      |
    Then the response status should be 200
    And the response should contain a bin id
    Examples:
      | name   | email               | role    | active |
      | Dave   | dave@example.com    | admin   | true   |
      | Eve    | eve@example.com     | user    | false  |

  @tag1
  Scenario: Create a bin with missing required fields
    When I create a new bin with data
      | key   | value   |
      | name  |         |
    Then the response status should not be 200

  @tag1
  Scenario: Create a bin with invalid email format
    When I create a new bin with data
      | key   | value   |
      | name  | Frank   |
      | email | not-an-email |
    Then the response status should not be 200

  @tag1
  Scenario: Read a non-existent bin
    When I read the bin with id non_existent_bin_id
    Then the response status should be 404

  @tag1
  Scenario: Delete a non-existent bin
    When I delete the bin with id non_existent_bin_id
    Then the response status should be 404

  @tag1
  Scenario: Create a bin with nested JSON data
    When I create a new bin with data
      | key     | value                                 |
      | name    | NestedUser                            |
      | profile | {"age":25,"country":"Nowhere"}        |
    Then the response status should be 200
    And the response should contain a bin id

  @tag2
  Scenario: Create a bin with numeric and boolean values
    When I create a new bin with data
      | key     | value   |
      | id      | 42      |
      | active  | true    |
    Then the response status should be 200
    And the response should contain a bin id

  @tag2
  Scenario: Create a bin with empty data
    When I create a new bin with data
    Then the response status should not be 200

  @tag2
  Scenario: Create a bin with special characters in fields
    When I create a new bin with data
      | key   | value         |
      | name  | !@#$%^&*()_+  |
      | email | test@ex.com   |
    Then the response status should be 200
    And the response should contain a bin id

  @tag2
  Scenario: Attempt to create a bin without an API key
    Given I do not have a JSONBin API key
    When I create a new bin with data
      | key   | value   |
      | name  | NoKey   |
    Then the response status should not be 200

  @tag2
  Scenario Outline: Create a new bin with different data
    When I create a new bin with data
      | key   | value   |
      | name  | <name>  |
      | email | <email> |
    Then the response status should be 200
    And the response should contain a bin id

    Examples:
      | name   | email               |
      | Alice  | alice@example.com   |
      | Bob    | bob@example.com     |
      | Carol  | carol@example.com   |

  @tag2
  Scenario: Read the last created bin
    And a bin has been created with id <bin_id>
    When I read the bin with id <bin_id>
    Then the response status should be 200
    And the response should contain the bin data

  @tag2
  Scenario: Delete the last created bin
    And a bin has been created with id <bin_id>
    When I delete the bin with id <bin_id>
    Then the response status should be 200
    And the bin should no longer exist
