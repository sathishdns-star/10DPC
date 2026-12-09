from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch (headless=False)  # Launch the browser in headless mode (no GUI)
    page = browser.new_page()
    page.goto("https://weather.com")
    browser.close()