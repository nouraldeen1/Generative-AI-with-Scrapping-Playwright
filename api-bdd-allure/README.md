# API BDD Allure Project for JSONBin

This project contains BDD scenarios for testing the public API of JSONBin (https://jsonbin.io/) using Behave.

## Setup



1. (Recommended) Create and activate a virtual environment in this folder:

   **On Windows (PowerShell or Command Prompt):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate
   # If you get an execution policy error, run:
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\Activate
   ```

   **On Linux or WSL:**
   ```sh
   python3 -m venv venv
   . venv/bin/activate
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Set your JSONBin API key in a `.env` file in this folder:
   ```
   JSONBIN_API_KEY=your_api_key_here
   ```

3. Run the tests using the provided runner (which loads the .env automatically and generates Allure results):
   ```
   python custom_runner.py
   ```
   This will run your tests with Allure reporting enabled. If any test fails, the runner will attempt to save the API response or failure context as a text file 'screenshot' in the `allure-results` folder, which will be visible in the Allure report.

## Project Structure

- `features/api/jsonbin_api.feature`: BDD scenarios for JSONBin API
- `features/api/steps/jsonbin_api_steps.py`: Step definitions
- `requirements.txt`: Python dependencies

---

Allure reporting is integrated by default in the runner. To view the report after running tests:

1. Make sure you have the Allure CLI installed and available in your PATH.
2. Run:
   ```
   allure serve allure-results
   ```
   This will open the Allure report in your browser, including any failure context as attachments.
