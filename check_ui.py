"""Run after starting app.py in default synthetic mode."""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on("pageerror",lambda error: errors.append(str(error)))
    page.on("request",lambda req: None if req.url.startswith("http://127.0.0.1:8765/") else errors.append("external request"))
    for width in [1280,375,320]:
        page.set_viewport_size({"width":width,"height":800})
        page.goto("http://127.0.0.1:8765/")
        page.locator("#panel").wait_for(timeout=4000)
        assert page.locator("#source").inner_text()=="Synthetic demo"
        assert page.locator("#failed").inner_text()=="11"
        assert "[Synthetic demo]" in page.locator("#handoff").input_value()
        assert page.locator("#events tr").count()==10
        assert page.locator("#chart i").last.bounding_box() is None or page.locator("#chart i").last.bounding_box()["height"]==0
        assert page.locator("#chart i").nth(1).bounding_box()["height"]>0
        page.locator("#timeline summary").press("Enter")
        page.locator("#trend summary").press("Enter")
        assert page.locator("#hours tr").count()==24
        assert page.locator("#hourChart .missing").count()==23
        assert page.locator("#hourChart .partial").count()==1
        assert page.locator("#minutes tr").count()==15
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        with page.expect_download() as download:
            page.locator("#pdf").click()
        assert download.value.path().read_bytes().startswith(b"%PDF")
        print(width,"passed")
    page.route("**/report.pdf?*",lambda route: route.fulfill(status=409,body="Expired"))
    page.locator("#pdf").click()
    page.get_by_text("Report unavailable. Refresh and try again.").wait_for(timeout=3000)
    page.unroute("**/report.pdf?*")
    page.route("**/snapshot",lambda route: route.abort())
    page.locator("#refresh").click()
    page.locator("#panel").wait_for(state="hidden",timeout=3000)
    page.unroute("**/snapshot")
    page.locator("#refresh").click()
    page.locator("#panel").wait_for(timeout=3000)
    assert not errors, errors
    browser.close()
