"""
cricbuzz_score.py
Week 1 · Day 3 · Task 1 - Capture a live cricket score with Playwright.

What it does:
  1. Opens the Cricbuzz home page (https://www.cricbuzz.com/) with Playwright's sync API.
  2. Waits (no fixed sleep) for the Australia vs New Zealand match tile and its score.
  3. Prints the score and the live status to the terminal.
  4. Clicks the match tile and waits until the match page URL loads:
     https://www.cricbuzz.com/live-cricket-scores/151217/aus-vs-nz-1st-test-new-zealand-tour-of-australia-2026-27
  5. Takes a screenshot of the match page and saves it as score.png.
  6. If the match is not on the page, it says so and exits with code 1 (no crash).

Run headed first (you can watch it):   python cricbuzz_score.py
Then confirm headless works too:       python cricbuzz_score.py --headless
"""
import re
import sys

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

HOME_URL = "https://www.cricbuzz.com/"
MATCH_URL_GLOB = "**/live-cricket-scores/151217/**"  # the match page the tile opens
TEAM_A = "Australia"
TEAM_B = "New Zealand"
WAIT_MS = 15_000  # maximum time to wait for an element, not a fixed sleep

# ---------------------------------------------------------------------------
# SELECTORS - found by inspecting the page myself (see the evidence notes).
#
# How I found them (all on the home page, https://www.cricbuzz.com/):
#   1. Opened the home page in Chrome while the Australia vs New Zealand match was live.
#      The live match carousel is on the home page.
#   2. Right-clicked the match tile -> Inspect.
#      Element seen:   <a href="/live-cricket-scores/151217/aus-vs-nz-1st-test-new-zealand-tour-of-australia-2026-27"
#                       class="w-[300px] wb:w-[250px] bg-cbWhite flex flex-col p-3 gap-1"
#                       title="Australia vs New Zealand, 1st Test">
#      The team names live in the title attribute, so the selector matches on it.
#      Class names with [ ] and : need escaping in CSS, so an attribute selector is used.
#      Status seen on the tile: <span class="text-cbLive ..."> "Day 1: 2nd Session"</span>
#   3. Expanded the tile's "flex flex-col gap-3 my-2" div and inspected the score.
#      Team score (AUS):  <span class="font-medium wb:font-semibold text-cbTxtPrim ... w-1/2 truncate">141-3</span>
#      Team score (NZ):   <span class="font-medium wb:font-semibold text-cbTxtSec ... w-1/2 truncate"></span>  (empty, not batted yet)
#      Both share "font-medium" and "truncate", so the selector is span.font-medium.truncate.
#      Note: "w-1/2" contains "/", so the selector avoids it.
#   4. Checked each one in the DevTools console before pasting it here:
#        document.querySelectorAll('a[title*="Australia vs New Zealand"]').length
#        document.querySelector('a[title*="Australia vs New Zealand"]').innerText
#      Result: (paste what the console printed)
# ---------------------------------------------------------------------------
MATCH_CARD_SELECTOR = 'a[href*="151217"]'   # the match ID is in every link to this match (tile, nav bar, etc.)
SCORE_SELECTOR = "span.font-medium.truncate"                   # team score spans inside the tile
STATUS_SELECTOR = "span.text-cbLive"                           # live status, e.g. "Day 1: 2nd Session"


def selectors_are_set() -> bool:
    return all("TODO" not in s for s in (MATCH_CARD_SELECTOR, SCORE_SELECTOR, STATUS_SELECTOR))


def capture_score(headless: bool) -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        step = "1. find the match tile on the home page"
        try:
            # 1. Home page: find the match tile.
            page.goto(HOME_URL, wait_until="domcontentloaded")
            # Several links point to this match (nav bar, carousel tile, ...). Keep only
            # the one that contains the team score spans: that is the carousel tile.
            card = (
                page.locator(MATCH_CARD_SELECTOR)
                .filter(has=page.locator(SCORE_SELECTOR))
                .first
            )
            card.wait_for(state="visible", timeout=WAIT_MS)

            # 2. Wait until a team score has digits in it. The match has started
            #    only then (the other team's span is empty until it bats).
            step = "2. wait for the team score in the tile"
            scores = card.locator(SCORE_SELECTOR)
            scores.filter(has_text=re.compile(r"\d")).first.wait_for(
                state="visible", timeout=WAIT_MS
            )
            team_scores = []
            for s in scores.all():
                score_text = s.inner_text().strip()
                if not score_text:
                    continue  # the other team has not batted yet
                # The team code (AUS / NZ) is in the sibling block on the same row.
                team_code = (
                    s.locator("xpath=preceding-sibling::div")
                    .locator("span:visible")
                    .first.inner_text()
                    .strip()
                )
                team_scores.append(f"{team_code} {score_text}")
            status = card.locator(STATUS_SELECTOR).first.inner_text().strip()

            print(" | ".join(team_scores))
            print(status)

            # 3. Click the tile and wait for the match page to load.
            step = "3. click the tile and load the match page"
            card.click()
            page.wait_for_url(MATCH_URL_GLOB, timeout=WAIT_MS)
            page.wait_for_load_state("domcontentloaded")
            print(f"Opened match page: {page.url}")

            # 4. Screenshot of the match page.
            page.screenshot(path="score.png")
            print("saved score.png")
            return 0

        except PlaywrightTimeout:
            # Say which step failed, and save what the browser saw so the cause is visible.
            print(f"Timed out at step {step} (waited {WAIT_MS // 1000}s).")
            page.screenshot(path="debug_home.png")
            tile_html = page.locator(MATCH_CARD_SELECTOR).count()
            print(f"Tiles matching {MATCH_CARD_SELECTOR}: {tile_html}")
            if tile_html:
                html = page.locator(MATCH_CARD_SELECTOR).first.evaluate("el => el.outerHTML")
                with open("debug_tile.html", "w", encoding="utf-8") as f:
                    f.write(html)
                print("Saved debug_tile.html (the tile's HTML) and debug_home.png.")
            else:
                print("No tile with that match ID is on the page. Saved debug_home.png.")
            return 1
        finally:
            browser.close()


def main() -> None:
    if not selectors_are_set():
        sys.exit(
            "Selectors are not set yet. Inspect the page, fill MATCH_CARD_SELECTOR, "
            "SCORE_SELECTOR and STATUS_SELECTOR, then run again."
        )
    headless = "--headless" in sys.argv
    sys.exit(capture_score(headless))


if __name__ == "__main__":
    main()
