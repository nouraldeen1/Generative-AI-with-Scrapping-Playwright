from behave import given, when, then
from playwright.sync_api import Page
from behave.runner import Context

# Define a custom context class to add type hints
class CustomContext(Context):
    page: Page

@given('I am on the Contact Us form')
def navigate_to_contact_us_form(context: CustomContext):
    context.page.goto("https://webdriveruniversity.com/Contact-Us/contactus.html")

@when('I fill in the "{field}" field with "{value}"')
def fill_in_field(context: CustomContext, field, value):
    field_selector = f'[name="{field}"]'
    context.page.wait_for_selector(field_selector)
    context.page.fill(field_selector, value)

@when('I click on the "{button}" button')
def click_button(context, button):
    print("TO DO!")

@then('I should see the success message saying "{message}"')
def verify_success_message(context, message):
    print("TO DO!")

@then('I should see an error message saying "{message}"')
def verify_error_message(context, message):
    print("TO DO!")

@then('all fields should be cleared')
def verify_all_fields_cleared(context):
    print("TO DO!")