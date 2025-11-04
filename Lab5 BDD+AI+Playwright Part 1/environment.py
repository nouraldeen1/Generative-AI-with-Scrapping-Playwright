from playwright.sync_api import sync_playwright, Playwright, Browser, Page
from behave.runner import Context
import json
import logging
import os

#Set up logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Define a custom context class to add type hints
class CustomContext(Context):
    playwright: Playwright # Represents the Playwright instance
    browser: Browser # Represents the browser instance
    page: Page # Represents the page instance

def before_all(context: CustomContext):
   # This function is called before all tests start
   logger.info("Starting Playwright....")
   # Load environment variables from env.json (prefer repo root, fall back to config/)
   env_path_candidates = ['env.json', os.path.join('config', 'env.json')]
   env_vars = {}
   for p in env_path_candidates:
       try:
           with open(p, 'r') as file:
               env_vars = json.load(file)
           break
       except Exception:
           continue

   # Access variables, provide sensible defaults
   browser_type = str(env_vars.get("browser", "chromium")).lower()
   headless_mode = bool(env_vars.get("headless", False))

   # Start Playwright
   try:
       context.playwright = sync_playwright().start()
   except Exception as exc:
       logger.exception("Failed to start Playwright: %s", exc)
       raise

   # Map friendly browser names to Playwright launcher calls
   try:
       if browser_type in ("chromium", "chrome"):
           context.browser = context.playwright.chromium.launch(headless=headless_mode, args=["--start-maximized"])
       elif browser_type in ("msedge", "edge"):
           # Try launching Edge via the msedge channel; if unavailable, fall back to plain chromium
           try:
               context.browser = context.playwright.chromium.launch(channel="msedge", headless=headless_mode, args=["--start-maximized"])
           except Exception as exc:
               logger.warning("Failed to launch msedge channel (%s). Falling back to chromium: %s", browser_type, exc)
               context.browser = context.playwright.chromium.launch(headless=headless_mode, args=["--start-maximized"])
       elif browser_type in ("firefox",):
           context.browser = context.playwright.firefox.launch(headless=headless_mode, args=["--start-maximized"])
       elif browser_type in ("webkit",):
           context.browser = context.playwright.webkit.launch(headless=headless_mode)
       else:
           raise ValueError(f"Invalid browser '{browser_type}' specified in env.json; expected one of chromium, chrome, msedge/edge, firefox, webkit")
   except Exception:
       # If browser launch fails, ensure we stop Playwright if it was started
       try:
           if hasattr(context, 'playwright') and context.playwright:
               context.playwright.stop()
       except Exception:
           pass
       raise

def before_scenario(context: CustomContext, scenario):
    # This function is called before each scenario
    logger.info(f"Starting Scenario: {scenario.name}")
    context.page = context.browser.new_page(no_viewport=True) # Create a new page for the scenario

def after_scenario(context: CustomContext, scenario):
    # This function is called after each scenario   
    logger.info(f"Ending Scenario: {scenario.name}")
    context.page.close()

def after_all(context: CustomContext):
    # This function is called after all tests have finished
    logger.info("Stopping Playwright....")
    # Close browser/playwright only if they were successfully created
    try:
        if hasattr(context, 'browser') and context.browser:
            context.browser.close()
    except Exception:
        logger.exception("Error closing browser")
    try:
        if hasattr(context, 'playwright') and context.playwright:
            context.playwright.stop()
    except Exception:
        logger.exception("Error stopping Playwright")