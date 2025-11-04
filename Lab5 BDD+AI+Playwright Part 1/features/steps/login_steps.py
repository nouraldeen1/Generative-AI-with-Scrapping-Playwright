from behave import given, when, then

@given('the user is on the login page')
def step_user_on_login_page(context):
    context.page.goto("https://webdriveruniversity.com/Login-Portal/index.html")

@when('the user enters valid credentials')
def step_user_enters_valid_credentials(context):
    context.page.fill('input[type="text"]', 'valid_username')
    context.page.fill('input[type="password"]', 'valid_password')
    context.page.click('button[type="submit"]')

@then('the user should be logged in successfully')
def step_user_logged_in_successfully(context):
    assert context.page.url == "https://example.com/dashboard"

@when('the user enters invalid password')
def step_user_enters_invalid_password(context):
    context.page.fill('input[type="text"]', 'valid_username')
    context.page.fill('input[type="password"]', 'incorrect_password')
    context.page.click('button[type="submit"]')

@then('an error message should be displayed')
def step_error_message_displayed(context):
    assert context.page.inner_text('div#error-message') == "Incorrect password"

@when('the user submits the form with empty fields')
def step_user_submits_form_with_empty_fields(context):
    context.page.click('button[type="submit"]')

@then('validation errors should be shown for both fields')
def step_validation_errors_displayed(context):
    assert context.page.inner_text('div#validation-error-username') == "Username is required"
    assert context.page.inner_text('div#validation-error-password') == "Password is required"

@when('the user focuses on the password field')
def step_user_focuses_on_password_field(context):
    context.page.focus('input[type="password"]')

@then('the password input should be masked')
def step_password_input_masked(context):
    password_input = context.page.query_selector('input[type="password"]')
    assert password_input.get_attribute('type') == "password"

@when('the user clicks on the Forgot Password link')
def step_user_clicks_forgot_password_link(context):
    context.page.click('a#forgot-password-link')

@then('the user should be redirected to the password recovery page')
def step_user_redirected_to_password_recovery_page(context):
    assert context.page.url == "https://example.com/forgot-password"