#!/usr/bin/env python3
"""
daily_report_bot.py - fully automatic daily status report (macOS).

Steps, with no manual intervention:
  1. Open Chrome and a new tab (PyAutoGUI keys).
  2. Search "Weather in chennai".
  3. Screenshot the Google results page (no click on the page).
  4. Copy the page text and read Chennai's temperature from it.
  5. Write the report workbook daily_report_YYYY-MM-DD.xlsx with:
       row: run-time date & time | temperature | comment
       the results-page screenshot inserted as a picture below the row.
  6. Open the workbook in Numbers and verify the saved file has the row.
  7. Screenshot the Numbers sheet as pyautogui_outcome.png (PyAutoGUI).

Why step 5 writes the file instead of typing into Numbers: Numbers' window
buttons and menus are not reachable by keystrokes or accessibility clicks
reliably on this Mac, and the saved .xlsx is the same deliverable.

Setup (once):
  pip install pyautogui pyperclip openpyxl pillow
  Give Terminal (or your IDE) Accessibility and Screen Recording permission.

Run:  python3 daily_report_bot.py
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
from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image as XLImage

# ---------------- settings you may want to change ----------------
REPORT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "daily_reports")
SEARCH_QUERY = "Weather in chennai"
CITY_MARKER = "chennai"
COMMENT = "Chennai weather is going to be awesome"
HEADER = ["Timestamp", "Temperature C", "Comment"]

APP_LAUNCH_WAIT = 6      # seconds for an app to open
PAGE_LOAD_WAIT = 5       # seconds for a web page to finish loading
CLIPBOARD_TIMEOUT = 6    # seconds to wait for the clipboard to fill
NUMBERS_OPEN_WAIT = 8    # seconds for Numbers to show the opened file

# ---------------- platform details ----------------
OS = platform.system()   # "Darwin" (macOS), "Windows", "Linux"
MOD = "command" if OS == "Darwin" else "ctrl"
CHROME = "Google Chrome"
NUMBERS = "Numbers"
TEMP_RE = re.compile(r"(-?\d+)\s*°\s*C\b")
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


# ---------------- Steps 1-3: Chrome, search, screenshot ----------------
def open_chrome_and_search():
    launch_app(CHROME)
    if not focus_app(CHROME):
        raise BotStop("Chrome did not come to the front, so the bot stopped before typing anything.")
    pyautogui.hotkey(MOD, "t")         # new tab
    pause(1.5, "new tab opening")
    pyautogui.hotkey(MOD, "l")         # address bar (Chrome also uses it for search)
    pause(0.5)
    pyautogui.write(SEARCH_QUERY, interval=0.03)
    pyautogui.press("enter")
    pause(PAGE_LOAD_WAIT, f"searching for '{SEARCH_QUERY}'")


def screenshot_to(path, why):
    pause(1, why)
    pyautogui.screenshot().save(path)
    log.info("Saved screenshot: %s", path)


# ---------------- Step 4: read the temperature from the results page ----------------
def read_temperature_from_results():
    """Select all on the results page (no mouse click), copy, and find Chennai's temperature."""
    for attempt in range(1, 4):
        pyautogui.press("escape")       # closes any pop-up
        pause(0.5)
        pyperclip.copy(SENTINEL)
        pyautogui.hotkey(MOD, "a")
        pause(0.5)
        pyautogui.hotkey(MOD, "c")
        text = wait_for_clipboard()
        if text:
            # Take the first temperature that comes after the word "Chennai" on the page.
            start = text.lower().find(CITY_MARKER)
            match = TEMP_RE.search(text, start) if start >= 0 else None
            if match:
                return int(match.group(1)), text
            log.warning("No temperature after '%s' (attempt %d of 3)", CITY_MARKER, attempt)
        else:
            log.warning("Clipboard never changed, so Cmd+C did not reach the page (attempt %d of 3)", attempt)
        pause(PAGE_LOAD_WAIT)
    raise BotStop("Could not find Chennai's temperature on the results page. See google_results_page.png.")


# ---------------- Step 5: write the workbook with the row and the screenshot ----------------
def write_workbook(xlsx_path, png_path, temperature):
    timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    wb = Workbook()
    ws = wb.active
    ws.title = "Daily Report"
    ws.append(HEADER)
    ws.append([timestamp, temperature, COMMENT])

    picture = XLImage(png_path)
    scale = 600 / picture.width          # fit the screenshot to 600 px wide
    picture.width, picture.height = 600, int(picture.height * scale)
    ws.add_image(picture, "A4")
    wb.save(xlsx_path)
    log.info("Saved workbook: %s", xlsx_path)


# ---------------- Step 6: open in Numbers and verify the saved file ----------------
def verify_workbook(xlsx_path, temperature):
    sheet = load_workbook(xlsx_path).active
    rows = [[cell.value for cell in row] for row in sheet.iter_rows()]
    for row in rows:
        if COMMENT in row and any(isinstance(v, (int, float)) and abs(v - temperature) < 0.01 for v in row):
            return
    raise BotStop(f"The saved workbook has no row with the temperature and comment. Rows: {rows}")


def open_in_numbers(xlsx_path):
    subprocess.run(["open", "-a", NUMBERS, xlsx_path], check=False)
    pause(NUMBERS_OPEN_WAIT, "opening the workbook in Numbers")
    if not focus_app(NUMBERS):
        raise BotStop("Numbers did not come to the front, so the sheet could not be captured.")


# ---------------- Step 7: screenshot of the Numbers sheet ----------------
def screenshot_sheet(png_path):
    pause(2, "letting the sheet render")
    pyautogui.screenshot().save(png_path)
    log.info("Saved sheet screenshot: %s", png_path)


# ---------------- main ----------------
def main():
    os.makedirs(REPORT_DIR, exist_ok=True)
    today = dt.datetime.now().strftime("%Y-%m-%d")
    xlsx_path = os.path.join(REPORT_DIR, f"daily_report_{today}.xlsx")
    results_png = os.path.join(REPORT_DIR, "google_results_page.png")
    outcome_png = os.path.join(REPORT_DIR, "pyautogui_outcome.png")

    log.info("Steps 1-2: open Chrome, open a new tab, search '%s'", SEARCH_QUERY)
    open_chrome_and_search()

    log.info("Step 3: screenshot the results page")
    screenshot_to(results_png, "letting the results page finish drawing")

    log.info("Step 4: read Chennai's temperature from the results page")
    temperature, raw = read_temperature_from_results()
    log.info("Temperature found: %s C (text near it: %r)", temperature, raw[:60])

    log.info("Step 5: write the workbook with the row and the screenshot")
    write_workbook(xlsx_path, results_png, temperature)

    log.info("Step 6: check the saved workbook and open it in Numbers")
    verify_workbook(xlsx_path, temperature)
    open_in_numbers(xlsx_path)

    log.info("Step 7: screenshot the Numbers sheet")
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
