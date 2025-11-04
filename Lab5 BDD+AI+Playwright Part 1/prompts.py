prompts = {
    "login": """
    "You are an expert QA Engineer specializing in Behavior-Driven Development (BDD) using the Gherkin language and Python's Behave framework.
    Task: Based on the common elements of a standard web login form (Username field, Password field, Submit button, Error message area, 'Forgot Password' link), generate a complete Gherkin feature file named login.feature.
    
    Constraints:

    The feature file must contain exactly 5 distinct Scenarios.
    The scenarios must cover the following test categories:

    Scenario 1: Positive Test (Success) - Logging in with valid credentials.

    Scenario 2: Negative Test (Invalid Password) - Using a valid username but an incorrect password.

    Scenario 3: Validation Test (Empty Fields) - Attempting to submit the form with both fields left empty.

    Scenario 4: Security Feature - Testing that the password field masks the input (i.e., password visibility).

    Scenario 5: Link Verification - Checking for the presence and functionality of the 'Forgot Password' link.

    The feature file must start with a descriptive Feature: block and use clean, unambiguous Given/When/Then syntax.
    this is the summary of the login page i want to test scrapped with real names and ids"
    """

}