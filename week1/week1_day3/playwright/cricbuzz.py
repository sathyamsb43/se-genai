from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError

# Save next to this script, whichever folder you run it from
SCREENSHOT_PATH = Path(__file__).resolve().parent / "score.png"
MATCH_CARD = 'a[href^="/live-cricket-scores/"]'
SCORE_SELECTOR = 'span[class*="font-medium"][class*="truncate"]'


with sync_playwright() as p:

    # Headed mode: Cricbuzz doesn't show match cards to headless Chrome
    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    try:
        print("Opening the Cricbuzz site...")

        page.goto(
            "https://www.cricbuzz.com/",
            wait_until="domcontentloaded",
            timeout=60000
        )

        print("Waiting for live cricket score...")

        # First match card that has a score (skips matches not started yet)
        card = page.locator(MATCH_CARD).filter(
            has=page.locator(f'{SCORE_SELECTOR}:text-matches("\\\\d")')
        ).first

        card.wait_for(
            state="visible",
            timeout=20000
        )

        # Card text, one item per line
        lines = card.inner_text().splitlines()
        print("lines", lines)
        title = card.get_attribute("title").strip()
        status = lines[-1]
        teams_and_scores = " ".join(lines[2:-1])

        print(teams_and_scores)
        print(f"{title} - {status}")

        # Open the match page and screenshot it
        print("\nOpening match page...")
        card.click()
        # Wait for the HTML only; the "load" event waits for every ad
        page.wait_for_url("**/live-cricket-scores/**", wait_until="domcontentloaded")
        page.wait_for_timeout(3000)  # let the scorecard fill in

        page.screenshot(path=SCREENSHOT_PATH)

        print(f"\nScreenshot saved as {SCREENSHOT_PATH}")

    except TimeoutError:
        print("No live score found within the waiting period.")
        page.screenshot(path=SCREENSHOT_PATH)
        print(f"Page screenshot saved as {SCREENSHOT_PATH}")

    except Exception as error:
        print(f"An unexpected error occurred: {error}")

    finally:
        browser.close()
