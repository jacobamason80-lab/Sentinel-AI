"""Check explicit navigation after the installed Start menu demo starts."""
import os
import subprocess
import check_sol_ui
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
            page = browser.new_page(service_workers="block")
            base = "http://127.0.0.1:8765/"
            blocked = []
            offline = False

            def restrict(route):
                if not route.request.url.startswith(base):
                    blocked.append(True)
                    route.abort()
                elif offline:
                    route.abort("internetdisconnected")
                else:
                    route.continue_()

            page.context.route("**/*", restrict)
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
            assert response.value.headers["cache-control"] == "no-store"
            assert response.value.headers["referrer-policy"] == "no-referrer"
            denied = page.context.request.get(base + "snapshot", max_redirects=0,
                                              headers={"Origin": "https://example.invalid"})
            assert denied.status == 403 and not denied.body()
            assert denied.headers["cache-control"] == "no-store"
            handoff = page.locator("#handoff")
            assert "Synthetic demo" in handoff.input_value()
            expect(refresh).to_have_accessible_name("Refresh")
            subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-File",
                            "windows/accessibility.ps1"], check=True, timeout=45)
            pdf = page.locator("#pdf")
            pdf.focus()
            expect(pdf).to_be_focused()
            offline = True
            # Trigger a failed read without first shifting focus to the button.
            page.evaluate("refresh()")
            expect(refresh).to_be_focused()
            expect(page.locator("#source")).to_have_text("Disconnected")
            expect(page.locator("#panel")).to_be_hidden()
            assert not handoff.input_value()
            assert not page.locator("#failed").text_content()
            assert page.locator("#pdf").get_attribute("href") is None
            expect(page.locator("#events tr, #minutes tr, #chart div")).to_have_count(0)
            expect(refresh).to_be_enabled()
            offline = False
            page.keyboard.press("Enter")
            expect(refresh).to_be_focused()
            expect(page.locator("#failed")).to_have_text("11")
            assert "Synthetic demo" in handoff.input_value()
            expect(page.locator("#pdf")).to_be_visible()
            assert page.evaluate("localStorage.length === 0 && sessionStorage.length === 0")
            assert not blocked
            print("Installed Edge simulated offline recovery and page privacy checks passed")
        finally:
            browser.close()
        check_sol_ui.verify(driver)



if __name__ == "__main__":
    main()
