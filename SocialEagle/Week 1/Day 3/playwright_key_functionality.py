from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # Launch the browser in headless mode (no GUI)
    page = browser.new_page()
    page.goto("https://google.com")
    browser.close()

page.goto("https://weather.com")
page.screenshot(path="weather_screenshot.png")  # Take a screenshot of the page

page.click ("text=Full Forecast")  # Click on the "Full Forecast" link  
page.screencast

