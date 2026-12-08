"""Manual Playwright smoke test. Install playwright and Chromium separately."""
from playwright.sync_api import sync_playwright

def main(url="http://localhost:8501"):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(url)
        page.get_by_text("Briefly").first.wait_for()
        browser.close()

if __name__ == "__main__":
    main()
