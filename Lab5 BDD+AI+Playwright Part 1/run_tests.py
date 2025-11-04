# Import Playwright's synchronous API for browser automation
from playwright.sync_api import sync_playwright

# Define a test function to automate website navigation
def test_navigation():
    # Start a Playwright session
    with sync_playwright() as p:
        # Launch a Chromium browser instance (headless=False means it will open visibly)
        # "--start-maximized" starts the browser window in full screen
        browser = p.chromium.launch(headless=False, args=["--start-maximized"])

        # Open a new browser tab (page)
        # no_viewport=True ensures the page is not resized (keeps full screen)
        page = browser.new_page(no_viewport=True)

        # Navigate to the target website (Contact Us page)
        page.goto("https://webdriveruniversity.com/Contact-Us/contactus.html")

        # Print the current page title in the console
        print("Page Title: ", page.title())

        # Close the browser after finishing
        browser.close()

# Entry point — runs the test when the script is executed directly
if __name__ == "__main__":
    test_navigation()