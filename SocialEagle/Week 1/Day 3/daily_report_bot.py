#!/usr/bin/env python3
"""
daily_report_bot.py - PyAutoGUI bot for the daily status report.

What it does, in order:
  1. Opens Chrome, loads a public weather page, selects all, copies the text,
     and reads the temperature from the clipboard.
  2. Opens Microsoft Excel, creates a new workbook, and types a header row and
     one data row: run-time date & time | temperature | comment.
  3. Saves daily_report_YYYY-MM-DD.xlsx and a screenshot of the sheet.

Run:
    python daily_report_bot.py
    python daily_report_bot.py --city Madurai --comment "Site visit day"

Keep hands off the mouse and keyboard while it runs.
Moving the mouse into a screen corner stops the bot (PyAutoGUI fail-safe).
"""
import pyperclip; 
import argparse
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

try:
    import pygetwindow as gw  # used for window focus checks on Windows
except ImportError:
    gw = None

# ---------------- settings you may want to change ----------------
REPORT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "daily_reports")
DEFAULT_CITY = "Chennai"
WEATHER_URL = "https://wttr.in/{city}?format=3"  # one plain-text line, easy to copy

APP_LAUNCH_WAIT = 6      # seconds for an app to open after the search
PAGE_LOAD_WAIT = 5       # seconds for a web page to finish loading
COPY_RETRIES = 3         # copy again if the clipboard has no temperature yet
CLIPBOARD_TIMEOUT = 6    # seconds to wait for the clipboard to fill
HEADER = ["Timestamp", "Temperature C", "Comment"]

# ---------------- platform details ----------------
OS = platform.system()   # "Darwin" (macOS), "Windows", "Linux"
MOD = "command" if OS == "Darwin" else "ctrl"
APPS = {
    "chrome": {"mac": "Google Chrome", "win": "Chrome", "title": "Google Chrome"},
    "excel":  {"mac": "Microsoft Excel", "win": "Excel", "title": "Excel"},
}
TEMP_RE = re.compile(r"([+-]?\d+(?:\.\d+)?)\s*°\s*C")
SENTINEL = "<<clipboard-empty>>"

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("daily_report_bot")

pyautogui.FAILSAFE = True   # slam the mouse into a corner to abort
pyautogui.PAUSE = 0.4       # small pause after every PyAutoGUI call


def app_name(key):
    return APPS[key]["mac"] if OS == "Darwin" else APPS[key]["win"]


def pause(seconds, why=""):
    if why:
        log.info("%s (%ds)", why, seconds)
    time.sleep(seconds)


# ---------------- opening and focusing apps ----------------
def frontmost_mac():
    result = subprocess.run(
        ["osascript", "-e",
         'tell application "System Events" to get name of first process whose frontmost is true'],
        capture_output=True, text=True)
    return result.stdout.strip()


def launch_app(key):
    """Open an app the way a person does: Spotlight on macOS, Start search on Windows."""
    if OS == "Darwin":
        pyautogui.hotkey("command", "space")
    else:
        pyautogui.press("win")
    pause(1, "search box opening")
    pyautogui.write(app_name(key), interval=0.05)
    pause(1.5)
    pyautogui.press("enter")
    pause(APP_LAUNCH_WAIT, f"waiting for {app_name(key)} to open")


def focus_app(key, tries=5):
    """Bring the app to the front and confirm it. Keys are only typed after this returns True."""
    for attempt in range(1, tries + 1):
        if OS == "Darwin":
            subprocess.run(["osascript", "-e", f'tell application "{app_name(key)}" to activate'])
            pause(1)
            if frontmost_mac() == app_name(key):
                return True
        elif gw is not None:
            wins = gw.getWindowsWithTitle(APPS[key]["title"])
            if wins:
                win = wins[0]
                if win.isMinimized:
                    win.restore()
                try:
                    win.activate()
                except Exception:
                    pass  # Windows sometimes refuses focus; the check below decides
                pause(1)
                if win.isActive:
                    return True
        log.warning("%s is not in front yet (attempt %d of %d)", app_name(key), attempt, tries)
        pause(2)
    return False


# ---------------- Chrome: fetch the data ----------------
def wait_for_clipboard(timeout=CLIPBOARD_TIMEOUT):
    end = time.time() + timeout
    while time.time() < end:
        text = pyperclip.paste()
        if text and text != SENTINEL:
            return text
        time.sleep(0.3)
    return ""


def fetch_temperature(city):
    """Load the weather page, select all, copy, and parse the temperature."""
    url = WEATHER_URL.format(city=city)
    pyautogui.hotkey(MOD, "l")          # focus the address bar
    pause(0.5)
    pyautogui.write(url, interval=0.02)
    pyautogui.press("enter")
    pause(PAGE_LOAD_WAIT, f"loading {url}")

    width, height = pyautogui.size()
    pyautogui.click(width // 2, height // 2)  # click plain page text so keys go to the page

    for attempt in range(1, COPY_RETRIES + 1):
        pyperclip.copy(SENTINEL)
        pyautogui.hotkey(MOD, "a")
        pause(0.5)
        pyautogui.hotkey(MOD, "c")
        text = wait_for_clipboard()
        match = TEMP_RE.search(text)
        if match:
            return float(match.group(1)), text.strip()
        log.warning("No temperature found (attempt %d of %d); the page may still be loading",
                    attempt, COPY_RETRIES)
        pause(PAGE_LOAD_WAIT)
    raise RuntimeError("Could not copy the temperature from the page.")


def make_comment(temp):
    """Short comment picked from the temperature. Use --comment to write your own."""
    if temp >= 35:
        return "Very hot - stay hydrated"
    if temp >= 25:
        return "Good for outdoor activities"
    if temp >= 18:
        return "Pleasant - carry a light layer"
    return "Cool - dress warmly"


# ---------------- Excel: write the row and save ----------------
def type_values(values):
    """Type one row. Tab moves across cells; Enter finishes and returns to the row's first column."""
    for i, value in enumerate(values):
        pyautogui.write(str(value), interval=0.03)
        pyautogui.press("delete")  # clears any AutoComplete suggestion Excel offers
        if i < len(values) - 1:
            pyautogui.press("tab")
    pyautogui.press("enter")
    pause(0.5)


def save_as(path):
    pyautogui.hotkey(MOD, "shift", "s")  # Save As
    pause(2, "save dialog opening")
    pyautogui.write(path, interval=0.02)  # a full path works in both macOS and Windows dialogs
    pyautogui.press("enter")
    pause(3, "saving workbook")


def write_report_row(path, row):
    launch_app("excel")
    if not focus_app("excel"):
        raise RuntimeError("Excel did not come to the front, so the bot stopped before typing anything.")
    pyautogui.hotkey(MOD, "n")           # new blank workbook
    pause(2, "creating a new workbook")
    type_values(HEADER)
    type_values(row)
    save_as(path)


def screenshot_sheet(png_path):
    pause(1, "letting the sheet render")
    pyautogui.screenshot().save(png_path)


def next_free_path(path):
    """Keep the date in the name. A second run on the same day gets _run2, _run3, ..."""
    base, ext = os.path.splitext(path)
    candidate, n = path, 2
    while os.path.exists(candidate):
        candidate = f"{base}_run{n}{ext}"
        n += 1
    return candidate


# ---------------- main ----------------
def main():
    parser = argparse.ArgumentParser(description="Daily status report bot (PyAutoGUI)")
    parser.add_argument("--city", default=DEFAULT_CITY, help="city for the weather reading")
    parser.add_argument("--comment", help="your own comment; if omitted, one is chosen from the temperature")
    args = parser.parse_args()

    os.makedirs(REPORT_DIR, exist_ok=True)
    today = dt.datetime.now().strftime("%Y-%m-%d")
    xlsx_path = next_free_path(os.path.join(REPORT_DIR, f"daily_report_{today}.xlsx"))
    png_path = os.path.splitext(xlsx_path)[0] + "_sheet.png"

    log.info("Step 1 of 3: Chrome - fetching the temperature for %s", args.city)
    launch_app("chrome")
    if not focus_app("chrome"):
        raise RuntimeError("Chrome did not come to the front, so the bot stopped before typing anything.")
    temp, raw = fetch_temperature(args.city)
    log.info("Copied from the page: %r", raw)
    comment = args.comment or make_comment(temp)

    log.info("Step 2 of 3: Excel - writing the row")
    row = [dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"{temp:g}", comment]
    write_report_row(xlsx_path, row)

    log.info("Step 3 of 3: screenshot of the final sheet")
    screenshot_sheet(png_path)

    log.info("Done. Workbook: %s", xlsx_path)
    log.info("Done. Screenshot: %s", png_path)


if __name__ == "__main__":
    try:
        main()
    except pyautogui.FailSafeException:
        log.error("Stopped: the mouse was moved into a screen corner (fail-safe).")
        sys.exit(1)
    except RuntimeError as exc:
        log.error("Stopped: %s", exc)
        sys.exit(1)
    except KeyboardInterrupt:
        log.error("Stopped by user.")
        sys.exit(1)
