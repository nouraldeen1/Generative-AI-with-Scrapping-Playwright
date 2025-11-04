from playwright.sync_api import sync_playwright  # Import Playwright for browser automation
from openai_utils import generate_text     # Import custom function to generate text using OpenAI

def test_navigation():
    """Test navigation to a sample website using Playwright."""
    with sync_playwright() as p:
        # Launch a Chromium browser instance (visible window, maximized)
        browser = p.chromium.launch(headless=False, args=["--start-maximized"])  # Maximize browser window
        # Create a new browser page (tab) without a fixed viewport size
        page = browser.new_page(no_viewport=True)  # Max browser window
        # Navigate to the Contact Us page of WebDriver University
        page.goto("https://webdriveruniversity.com/Contact-Us/contactus.html")
        # Print the title of the loaded web page
        print("Page Title: ", page.title())
        # Close the browser
        browser.close()

def test_openai():
    """Test OpenAI text generation using a predefined prompt."""
    # Define a text prompt for OpenAI to generate a Gherkin test scenario
    prompt = "Write a simple Gherkin scenario for testing a login form."
    # Print the generated text response from OpenAI
    print(generate_text(prompt))        

if __name__ == "__main__":
    # Run the Playwright navigation test
    test_navigation()

    # Test OpenAI integration   
    print("\nRunning OpenAI integration test...")
    test_openai()     
