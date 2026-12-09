#!/usr/bin/env python3
"""
daily_report_bot.py - PyAutoGUI bot for the daily status report (macOS, Numbers).

Steps it follows:
  1. Open Chrome.
  2. Open a new tab.
  3. Search "Weather in chennai".
  4. Find the "Chennai, Tamil Nadu, India Weather forecast" result.
  5. Click it and land on the AccuWeather page.
  6. Screenshot the landing page.
  7. Open Numbers.
  8. Create a new row: date & time, fetched temperature, comment.
  9. Save the sheet as daily_report_YYYY-MM-DD.xlsx.
 10. Screenshot the sheet and save it as pyautogui_outcome.png.

Setup before the first run:
  * pip install pyautogui pyperclip opencv-python
  * Give Terminal (or your IDE) Accessibility and Screen Recording permission.
  * Put a crop of the search result link in the same folder as this file,
    named accuweather_result.png (see the note at RESULT_IMAGE). Without it,
    the bot opens the AccuWeather URL directly and logs a warning.

Run:    python3 daily_report_bot.py
Keep hands off the mouse and keyboard while it runs.
Moving the mouse into a screen corner stops the bot (PyAutoGUI fail-safe).
"""

import datetime as dt
import logging
import os
import platform
import re
import subprocess
import sys
import time

import pyautogui
import pyperclip

# ---------------- settings you may want to change ----------------
REPORT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "daily_reports")
HERE = os.path.dirname(os.path.abspath(__file__))

SEARCH_QUERY = "Weather in chennai"
LANDING_URL = "https://www.accuweather.com/en/in/chennai/206671/weather-forecast/206671"
# A small screenshot of the "Chennai, Tamil Nadu, India Weather forecast" link on
# the Google results page, taken once on your Mac and saved next to this file.
# The bot looks for it on screen and clicks it. Retina displays can need a
# fresh crop taken at the same zoom level.
RESULT_IMAGE = os.path.join(HERE, "accuweather_result.png")
COMMENT = "Chennai weather is going to be awesome"
HEADER = ["Timestamp", "Temperature C", "Comment"]

APP_LAUNCH_WAIT = 6      # seconds for an app to open after the Spotlight search
PAGE_LOAD_WAIT = 5       # seconds for a web page to finish loading
CLIPBOARD_TIMEOUT = 6    # seconds to wait for the clipboard to fill
MATCH_TRIES = 3          # times to look for the search result on screen

# ---------------- platform details ----------------
OS = platform.system()   # "Darwin" (macOS), "Windows", "Linux"
MOD = "command" if OS == "Darwin" else "ctrl"
CHROME = "Google Chrome"
NUMBERS = "Numbers"
TEMP_RE = re.compile(r"Current Weather.*?(-?\d+)\s*°", re.S)
ANY_TEMP_RE = re.compile(r"(-?\d+)\s*°")
SENTINEL = "<<clipboard-empty>>"

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("daily_report_bot")

pyautogui.FAILSAFE = True   # slam the mouse into a corner to abort
pyautogui.PAUSE = 0.4       # small pause after every PyAutoGUI call


class BotStop(RuntimeError):
    """Raised when the bot cannot continue safely."""


def pause(seconds, why=""):
    if why:
        log.info("%s (%ds)", why, seconds)
    time.sleep(seconds)


# ---------------- opening and focusing apps ----------------
def frontmost_app():
    result = subprocess.run(
        ["osascript", "-e",
         'tell application "System Events" to get name of first process whose frontmost is true'],
        capture_output=True, text=True)
    return result.stdout.strip()


def launch_app(name):
    """Open an app with macOS 'open -a'. Cmd+Space was not reliable on this Mac, so keystrokes went to Terminal."""
    subprocess.run(["open", "-a", name], check=False)
    pause(APP_LAUNCH_WAIT, f"waiting for {name} to open")


def focus_app(name, tries=5):
    """Bring the app to the front and confirm it. Keys are only typed after this returns True."""
    for attempt in range(1, tries + 1):
        subprocess.run(["osascript", "-e", f'tell application "{name}" to activate'])
        pause(1)
        if frontmost_app() == name:
            return True
        log.warning("%s is not in front yet (attempt %d of %d)", name, attempt, tries)
        pause(2)
    return False


# ---------------- clipboard helpers ----------------
def wait_for_clipboard(timeout=CLIPBOARD_TIMEOUT):
    end = time.time() + timeout
    while time.time() < end:
        text = pyperclip.paste()
        if text and text != SENTINEL:
            return text
        time.sleep(0.3)
    return ""


# ---------------- Step 1-2: Chrome and a new tab ----------------
def open_chrome_and_new_tab():
    launch_app(CHROME)
    if not focus_app(CHROME):
        raise BotStop("Chrome did not come to the front, so the bot stopped before typing anything.")
    pyautogui.hotkey(MOD, "t")         # new tab
    pause(1.5, "new tab opening")


# ---------------- Step 3-5: search and open the AccuWeather page ----------------
def search_weather():
    pyautogui.hotkey(MOD, "l")         # address bar (Chrome also uses it for search)
    pause(0.5)
    pyautogui.write(SEARCH_QUERY, interval=0.03)
    pyautogui.press("enter")
    pause(PAGE_LOAD_WAIT, f"searching for '{SEARCH_QUERY}'")


def locate_on_screen(image_path):
    try:
        return pyautogui.locateCenterOnScreen(image_path, confidence=0.8)
    except NotImplementedError:
        # confidence matching needs opencv-python; exact matching works without it
        return pyautogui.locateCenterOnScreen(image_path)


def open_landing_page():
    """Click the AccuWeather result from the search page. Falls back to the URL if it cannot be found."""
    if os.path.exists(RESULT_IMAGE):
        for attempt in range(1, MATCH_TRIES + 1):
            spot = locate_on_screen(RESULT_IMAGE)
            if spot:
                pyautogui.click(spot)
                pause(PAGE_LOAD_WAIT, "opening the AccuWeather page")
                return
            log.warning("Search result not on screen yet (attempt %d of %d)", attempt, MATCH_TRIES)
            pause(2)
    else:
        log.warning("No %s found, so the bot will open the AccuWeather URL directly.", RESULT_IMAGE)

    log.warning("Opening the AccuWeather page by URL instead of clicking the search result.")
    pyautogui.hotkey(MOD, "l")
    pause(0.5)
    pyautogui.write(LANDING_URL, interval=0.02)
    pyautogui.press("enter")
    pause(PAGE_LOAD_WAIT, "loading the AccuWeather page")


def screenshot_landing_page():
    pause(1, "letting the landing page finish drawing")
    path = os.path.join(REPORT_DIR, "accuweather_landing_page.png")
    pyautogui.screenshot().save(path)
    log.info("Saved landing page screenshot: %s", path)


def read_current_temperature():
    """Close any overlay, select all on the landing page, copy, and find the current temperature."""
    width, height = pyautogui.size()
    for attempt in range(1, 4):
        pyautogui.press("escape")          # closes most cookie/ad overlays
        pause(0.5)
        pyautogui.click(width // 4, height // 4)  # a plain spot on the page, away from the centre
        pause(0.5)
        pyperclip.copy(SENTINEL)
        pyautogui.hotkey(MOD, "a")
        pause(0.5)
        pyautogui.hotkey(MOD, "c")
        text = wait_for_clipboard()
        match = TEMP_RE.search(text) or ANY_TEMP_RE.search(text)
        if match:
            return int(match.group(1)), text
        if text:
            log.warning("Copied text had no temperature (attempt %d of 3): %r", attempt, text[:120])
        else:
            log.warning("Clipboard never changed, so Cmd+C did not reach the page (attempt %d of 3)", attempt)
        pause(PAGE_LOAD_WAIT)
    fail_png = os.path.join(REPORT_DIR, "copy_failed_screen.png")
    pyautogui.screenshot().save(fail_png)
    raise BotStop(f"Could not copy the current temperature. Screenshot of what the bot saw: {fail_png}")


# ---------------- Step 7-8: Numbers and the new row ----------------
def type_values(values):
    """Type one row. Tab moves across cells; Enter finishes and returns to the row's first column."""
    for i, value in enumerate(values):
        pyautogui.write(str(value), interval=0.03)
        if i < len(values) - 1:
            pyautogui.press("tab")
    pyautogui.press("enter")
    pause(0.5)


def open_numbers_blank_sheet():
    launch_app(NUMBERS)
    if not focus_app(NUMBERS):
        raise BotStop("Numbers did not come to the front, so the bot stopped before typing anything.")
    pyautogui.hotkey(MOD, "n")         # Numbers template chooser
    pause(3, "template chooser opening")
    pyautogui.press("enter")           # first template is Blank; check it is highlighted
    pause(3, "blank sheet opening")


def write_row(temperature):
    timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    type_values(HEADER)
    type_values([timestamp, temperature, COMMENT])


# ---------------- Step 9: save as xlsx ----------------
def export_as_excel(path_without_ext):
    """File > Export To > Excel, picked by menu name so it does not depend on screen position."""
    script = (
        'tell application "System Events" to tell process "Numbers" to '
        'click menu item "Excel…" of menu "Export To" of menu item "Export To" of menu "File" of menu bar 1'
    )
    subprocess.run(["osascript", "-e", script], check=False)
    pause(2, "export sheet opening")
    pyautogui.press("enter")           # Next…
    pause(2, "save sheet opening")
    pyautogui.hotkey(MOD, "a")
    pyautogui.write(path_without_ext, interval=0.02)
    pyautogui.press("enter")
    pause(4, "exporting to Excel")


# ---------------- Step 10: screenshot ----------------
def screenshot_sheet(png_path):
    pause(1, "letting the sheet render")
    pyautogui.screenshot().save(png_path)


# ---------------- main ----------------
def main():
    os.makedirs(REPORT_DIR, exist_ok=True)
    today = dt.datetime.now().strftime("%Y-%m-%d")
    xlsx_path = os.path.join(REPORT_DIR, f"daily_report_{today}.xlsx")
    outcome_png = os.path.join(REPORT_DIR, "pyautogui_outcome.png")

    log.info("Step 1-2: open Chrome and a new tab")
    open_chrome_and_new_tab()

    log.info("Step 3: search '%s'", SEARCH_QUERY)
    search_weather()

    log.info("Step 4-5: open the AccuWeather result")
    open_landing_page()

    log.info("Step 6: screenshot the landing page")
    screenshot_landing_page()

    log.info("Fetching the current temperature from the page")
    temperature, raw = read_current_temperature()
    log.info("Temperature found: %s C (page text starts: %r)", temperature, raw[:60])

    log.info("Step 7-8: open Numbers and write the row")
    open_numbers_blank_sheet()
    write_row(temperature)

    log.info("Step 9: save as %s", os.path.basename(xlsx_path))
    export_as_excel(os.path.splitext(xlsx_path)[0])

    log.info("Step 10: screenshot the sheet")
    screenshot_sheet(outcome_png)

    log.info("Done. Workbook: %s", xlsx_path)
    log.info("Done. Screenshot: %s", outcome_png)


if __name__ == "__main__":
    try:
        main()
    except pyautogui.FailSafeException:
        log.error("Stopped: the mouse was moved into a screen corner (fail-safe).")
        sys.exit(1)
    except BotStop as exc:
        log.error("Stopped: %s", exc)
        sys.exit(1)
    except KeyboardInterrupt:
        log.error("Stopped by user.")
        sys.exit(1)
