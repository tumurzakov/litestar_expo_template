Feature: Company Management
  As a user
  I want to manage companies
  So that I can track company information

  Background:
    Given the system is ready

  Scenario: Create a new company
    Given I want to create a company
    When I create a company with name "Acme Corp"
    Then the company should be created with name "Acme Corp"
    And the company should have a valid ID

  Scenario: Update company name
    Given a company exists with name "Acme Corp"
    When I update the company name to "Acme Corporation"
    Then the company name should be "Acme Corporation"

  Scenario: Get company by ID
    Given a company exists with name "Acme Corp"
    When I retrieve the company by ID
    Then I should get a company with name "Acme Corp"

  Scenario: List all companies
    Given companies exist in the system
    When I list all companies
    Then I should get a list of companies

