"""
cricbuzz_score.py
Week 1 · Day 3 · Task 1 - Capture a live cricket score with Playwright.

What it does:
  1. Opens the Cricbuzz home page (https://www.cricbuzz.com/) with Playwright's sync API.
  2. Waits (no fixed sleep) until the Australia vs New Zealand match card
     and its score line are visible.
  3. Prints the score text to the terminal.
  4. Saves a screenshot of that match card as score.png.
  5. If no such match is live, it says so clearly and exits with code 1
     instead of crashing with a stack trace.

Run headed first (you can watch it):   python cricbuzz_score.py
Then confirm headless works too:       python cricbuzz_score.py --headless
"""
import re
import sys

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

URL = "https://www.cricbuzz.com/"
TEAM_A = "Australia"
TEAM_B = "New Zealand"
WAIT_MS = 15_000  # maximum time to wait for the element, not a fixed sleep

# ---------------------------------------------------------------------------
# SELECTORS - found by inspecting the page myself (see the evidence notes).
#
# How I found them (fill in the TODO lines before running):
#   1. Opened https://www.cricbuzz.com/ in Chrome while the Australia vs New Zealand
#      match was live. The live match carousel is on the home page.
#   2. Right-clicked the match card -> Inspect.
#      Element seen:   <a href="/live-cricket-scores/151217/aus-vs-nz-1st-test-new-zealand-tour-of-australia-2026-27"
#                       class="w-[300px] wb:w-[250px] bg-cbWhite flex flex-col p-3 gap-1"
#                       title="Australia vs New Zealand, 1st Test">
#      The team names live in the title attribute, so the selector matches on it.
#      Class names with [ ] and : need escaping in CSS, so an attribute selector is used.
#      Status seen on the card: <span class="text-cbLive ..."> "Day 1: 2nd Session"
#   3. Expanded the card's "flex flex-col gap-3 my-2" div and inspected the score.
#      Team score (AUS):  <span class="font-medium wb:font-semibold text-cbTxtPrim ... w-1/2 truncate">141-3</span>
#      Team score (NZ):   <span class="font-medium wb:font-semibold text-cbTxtSec ... w-1/2 truncate"></span>  (empty, not batted yet)
#      Both share "font-medium" and "truncate", so the selector is span.font-medium.truncate.
#      Status line:       <span class="text-cbLive ..."> "Day 1: 2nd Session"</span>  -> STATUS_SELECTOR
#      Note: "w-1/2" contains "/", so the selector avoids it.
#   4. Checked each one in the DevTools console before pasting it here:
#        document.querySelectorAll('a[title*="Australia vs New Zealand"]').length
#        document.querySelector('a[title*="Australia vs New Zealand"]').innerText
#      Result: (paste what the console printed)
# ---------------------------------------------------------------------------
MATCH_CARD_SELECTOR = 'a[title*="Australia vs New Zealand"]'   # match card, found by inspect
SCORE_SELECTOR = "span.font-medium.truncate"                   # team score spans inside the card
STATUS_SELECTOR = "span.text-cbLive"                           # live status, e.g. "Day 1: 2nd Session"


def selectors_are_set() -> bool:
    return "TODO" not in MATCH_CARD_SELECTOR and "TODO" not in SCORE_SELECTOR and "TODO" not in STATUS_SELECTOR


def capture_score(headless: bool) -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        try:
            page.goto(URL, wait_until="domcontentloaded")

            # The card's title attribute already names both teams, so the
            # selector alone picks the right match.
            card = page.locator(MATCH_CARD_SELECTOR).first
            # Wait for the element to appear and be visible (auto-waiting).
            card.wait_for(state="visible", timeout=WAIT_MS)

            # Wait until a team score has digits in it. The match has started only
            # then (the other team's span is empty until it bats).
            scores = card.locator(SCORE_SELECTOR)
            scores.filter(has_text=re.compile(r"\d")).first.wait_for(
                state="visible", timeout=WAIT_MS
            )

            # Collect the non-empty team score lines and the live status.
            team_scores = [s.inner_text().strip() for s in scores.all()]
            team_scores = [t for t in team_scores if t]
            status = card.locator(STATUS_SELECTOR).first.inner_text().strip()

            print(" | ".join(team_scores))
            print(status)

            card.screenshot(path="score.png")
            print("saved score.png")
            return 0

        except PlaywrightTimeout:
            # Timed out: either the match is not on the page, or a selector is wrong.
            # Count the matching cards so the two cases can be told apart.
            cards_found = page.locator(f'a[title*="{TEAM_A}"]').count()
            page.screenshot(path="debug_home.png")
            print(f"Timed out after {WAIT_MS // 1000}s waiting for the {TEAM_A} vs {TEAM_B} score.")
            print(f"Cards with '{TEAM_A}' in the title on the page: {cards_found}")
            if cards_found == 0:
                print("No such match card is on the home page right now (the match may be over or not listed).")
            else:
                print("The card is there but the score did not match the selectors. Check SCORE_SELECTOR.")
            print("Saved debug_home.png so you can see what the browser loaded.")
            return 1
        finally:
            browser.close()


def main() -> None:
    if not selectors_are_set():
        sys.exit(
            "Selectors are not set yet. Inspect the page, fill MATCH_CARD_SELECTOR "
            "and SCORE_SELECTOR, then run again."
        )
    headless = "--headless" in sys.argv
    sys.exit(capture_score(headless))


if __name__ == "__main__":
    main()
