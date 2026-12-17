"""Check explicit navigation after the installed Start menu demo starts."""
import os
from playwright.sync_api import expect, sync_playwright


def main():
    if (os.name != "nt" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("GITHUB_REPOSITORY") != "jacobamason80-lab/Sentinel-AI"
            or os.getenv("GITHUB_REF") != "refs/heads/main"):
        raise SystemExit("Requires disposable Windows main build")
    with sync_playwright() as driver:
        browser = driver.chromium.launch(headless=False, channel="msedge",
                                         args=["--force-renderer-accessibility"])
        try:
            page = browser.new_page()
            page.set_default_timeout(10000)
            page.goto("http://127.0.0.1:8765/")
            expect(page.locator("#source")).to_have_text("Synthetic demo")
            expect(page.locator("#failed")).to_have_text("11")
            expect(page.locator("#locked")).to_have_text("1")
            page.keyboard.press("Tab")
            refresh = page.locator("#refresh")
            expect(refresh).to_be_focused()
            with page.expect_response("**/snapshot") as response:
                page.keyboard.press("Enter")
            assert response.value.status == 200
            expect(refresh).to_be_enabled()
            expect(refresh).to_be_focused()
            page.keyboard.press("Tab")
            page.keyboard.press("Space")
            expect(page.locator("#pause")).to_be_checked()
            tree = page.locator("main").aria_snapshot()
            assert 'checkbox "Pause automatic refresh" [checked]' in tree
            assert "Paused. Readings may be stale" in tree
            print("Explicit headed Edge demo, refresh, pause and accessibility tree passed")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
