"""
cricbuzz_score.py
Week 1 · Day 3 · Task 1 - Capture a live cricket score with Playwright.

What it does:
  1. Opens the Cricbuzz home page (https://www.cricbuzz.com/) with Playwright's sync API.
  2. Waits (no fixed sleep) for the Australia vs New Zealand match tile to show a score.
  3. Clicks the match tile and waits until the match page URL loads:
     https://www.cricbuzz.com/live-cricket-scores/151217/aus-vs-nz-1st-test-new-zealand-tour-of-australia-2026-27
  4. Waits for the match page header, then prints the score line, e.g. "AUS 205/3 (54)".
  5. Prints the live status, e.g. "Day 1: 2nd Session".
  6. Takes a screenshot of the match page and saves it as score.png.
  7. If the match is not on the page, it says so and exits with code 1 (no crash).

Run headed first (you can watch it):   python cricbuzz_score.py
Then confirm headless works too:       python cricbuzz_score.py --headless
"""
import re
import sys

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

HOME_URL = "https://www.cricbuzz.com/"
MATCH_URL_GLOB = "**/live-cricket-scores/151217/**"  # the match page the tile opens
WAIT_MS = 15_000  # maximum time to wait for an element, not a fixed sleep
# Headless Chrome identifies itself as "HeadlessChrome", and some sites serve it a
# different page. A normal desktop user agent makes headless and headed runs match.
DESKTOP_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# ---------------------------------------------------------------------------
# SELECTORS - found by inspecting the page myself (see the evidence notes).
#
# Home page tile (inspected at https://www.cricbuzz.com/):
#   Tile link:  <a href="/live-cricket-scores/151217/aus-vs-nz-1st-test-new-zealand-tour-of-australia-2026-27"
#                class="w-[300px] wb:w-[250px] bg-cbWhite flex flex-col p-3 gap-1"
#                title="Australia vs New Zealand, 1st Test">
#     The match ID 151217 is in the href, and it also appears in the nav-bar link to the
#     same match. The tile is the one that also contains the team score spans.
#   Team score:  <span class="font-medium wb:font-semibold text-cbTxtPrim ... w-1/2 truncate">141-3</span>
#     The other team's span is empty until it bats, so the script waits for a digit.
#     "w-1/2" contains "/", so the selector avoids class names with it.
#
# Match page (inspected at the match page URL, after clicking the tile):
#   Header row:  <div class="flex flex-row font-bold text-xl">
#                  <div class="mr-2">AUS</div>
#                  <div class="flex"> 205 / 3  <div class="font-bold text-lg ml-1">(54)</div> </div>
#                </div>
#     Its text reads "AUS 205/3 (54)": team, score and overs. Overs are in brackets.
#   Status:      <div class="text-cbTxtLive">Day 1: 2nd Session</div>
#
# Checked in the DevTools console before use (home page):
#   [...document.querySelectorAll('a[href*="151217"]')].filter(a => a.querySelector('span.font-medium.truncate')).length  -> 1
# ---------------------------------------------------------------------------
MATCH_CARD_SELECTOR = 'a[href*="151217"]'                 # every link to this match
SCORE_SELECTOR = "span.font-medium.truncate"              # team score spans inside the tile
MATCH_HEADER_SELECTOR = "div.flex.flex-row.font-bold.text-xl"  # header row: team, score, overs
MATCH_STATUS_SELECTOR = "div.text-cbTxtLive"              # live status on the match page


def selectors_are_set() -> bool:
    return all(
        "TODO" not in s
        for s in (MATCH_CARD_SELECTOR, SCORE_SELECTOR, MATCH_HEADER_SELECTOR, MATCH_STATUS_SELECTOR)
    )


def capture_score(headless: bool) -> int:
    with sync_playwright() as p:
        # channel="chromium" runs the full Chromium build in headless mode, the same
        # engine as a headed run. The default headless build can render sites differently.
        browser = p.chromium.launch(
            headless=headless,
            channel="chromium",
            args=["--disable-blink-features=AutomationControlled"],
        )
        context = browser.new_context(
            user_agent=DESKTOP_USER_AGENT,
            viewport={"width": 1280, "height": 900},
        )
        page = context.new_page()
        step = "1. find the match tile on the home page"
        try:
            # 1. Home page: find the match tile that has the team scores.
            page.goto(HOME_URL, wait_until="domcontentloaded")
            tile = (
                page.locator(MATCH_CARD_SELECTOR)
                .filter(has=page.locator(SCORE_SELECTOR))
                .first
            )
            tile.wait_for(state="visible", timeout=WAIT_MS)

            # 2. Wait until a team score has digits in it: the match has started.
            step = "2. wait for the team score in the tile"
            tile.locator(SCORE_SELECTOR).filter(has_text=re.compile(r"\d")).first.wait_for(
                state="visible", timeout=WAIT_MS
            )

            # 3. Click the tile and wait for the match page to load.
            step = "3. click the tile and load the match page"
            tile.click()
            # wait_until="commit" returns as soon as the match URL is reached. The default
            # waits for the full page load, which the ad-heavy match page may not finish in
            # time. The header wait in step 4 confirms the content has arrived.
            page.wait_for_url(MATCH_URL_GLOB, wait_until="commit", timeout=WAIT_MS)
            print(f"Opened match page: {page.url}")

            # 4. Read the header: team, score and overs, e.g. "AUS 205/3 (54)".
            step = "4. wait for the score header on the match page"
            header = page.locator(MATCH_HEADER_SELECTOR).first
            header.wait_for(state="visible", timeout=WAIT_MS)
            print(" ".join(header.inner_text().split()))

            # 5. Live status, e.g. "Day 1: 2nd Session".
            status = page.locator(MATCH_STATUS_SELECTOR).first.inner_text().strip()
            print(status)

            # 6. Screenshot of the match page.
            page.screenshot(path="score.png")
            print("saved score.png")
            return 0

        except PlaywrightTimeout:
            # Say which step failed, and save what the browser saw so the cause is visible.
            print(f"Timed out at step {step} (waited {WAIT_MS // 1000}s).")
            page.screenshot(path="debug_home.png")
            tile_count = page.locator(MATCH_CARD_SELECTOR).count()
            print(f"Tiles matching {MATCH_CARD_SELECTOR}: {tile_count}")
            if tile_count:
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
        sys.exit("Selectors are not set yet. Inspect the page and fill the TODO selectors, then run again.")
    headless = "--headless" in sys.argv
    sys.exit(capture_score(headless))


if __name__ == "__main__":
    main()
