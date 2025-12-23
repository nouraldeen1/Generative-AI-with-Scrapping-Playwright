import requests
import os
from dotenv import load_dotenv
from behave import given, when, then

API_BASE = "https://api.jsonbin.io/v3/b"
BIN_ID = None
BIN_DATA = None

@given('I have a valid JSONBin API key')
def step_impl(context):
    load_dotenv()
    api_key = os.getenv('JSONBIN_API_KEY')
    assert api_key, "API key must be set in .env file as JSONBIN_API_KEY."
    context.api_key = api_key


@when('I create a new bin with data')
def step_impl(context):
    global BIN_ID, BIN_DATA
    BIN_DATA = {row['key']: row['value'] for row in context.table} if hasattr(context, 'table') and context.table else {}
    headers = {
        'Content-Type': 'application/json'
    }
    # Use API key if present in context
    if hasattr(context, 'api_key') and context.api_key:
        headers['X-Master-Key'] = context.api_key
    response = requests.post(API_BASE, json=BIN_DATA, headers=headers)
    context.response = response
    if response.status_code == 200:
        BIN_ID = response.json()['metadata']['id']
        context.bin_id = BIN_ID

@then('the response status should not be 200')
def step_impl(context):
    assert context.response.status_code != 200, f"Expected non-200, got {context.response.status_code}"


# For scenario outline steps with parameterized bin_id
from behave import step

@step('I read the bin with id {bin_id}')
def step_read_bin_with_id(context, bin_id):
    headers = {}
    if hasattr(context, 'api_key') and context.api_key:
        headers['X-Master-Key'] = context.api_key
    response = requests.get(f"{API_BASE}/{bin_id}", headers=headers)
    context.response = response

@step('I delete the bin with id {bin_id}')
def step_delete_bin_with_id(context, bin_id):
    headers = {}
    if hasattr(context, 'api_key') and context.api_key:
        headers['X-Master-Key'] = context.api_key
    response = requests.delete(f"{API_BASE}/{bin_id}", headers=headers)
    context.response = response

@given('I do not have a JSONBin API key')
def step_impl(context):
    context.api_key = None

@then('the response status should be 200')
def step_impl(context):
    assert context.response.status_code == 200, f"Expected 200, got {context.response.status_code}"

@then('the response should contain a bin id')
def step_impl(context):
    assert 'metadata' in context.response.json()
    assert 'id' in context.response.json()['metadata']

@given('a bin has been created with id <bin_id>')
def step_impl(context):
    global BIN_ID
    assert BIN_ID, "A bin must have been created in a previous step."
    context.bin_id = BIN_ID

@when('I read the bin with id <bin_id>')
def step_impl(context):
    headers = {'X-Master-Key': context.api_key}
    response = requests.get(f"{API_BASE}/{context.bin_id}", headers=headers)
    context.response = response

@then('the response should contain the bin data')
def step_impl(context):
    data = context.response.json()['record']
    assert data == BIN_DATA

@when('I delete the bin with id <bin_id>')
def step_impl(context):
    headers = {'X-Master-Key': context.api_key}
    response = requests.delete(f"{API_BASE}/{context.bin_id}", headers=headers)
    context.response = response

@then('the bin should no longer exist')
def step_impl(context):
    headers = {'X-Master-Key': context.api_key}
    response = requests.get(f"{API_BASE}/{context.bin_id}", headers=headers)
    assert response.status_code == 404
