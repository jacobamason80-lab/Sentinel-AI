"""Run after starting app.py in default synthetic mode."""
import sys
from pypdf import PdfReader
from playwright.sync_api import sync_playwright, expect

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
        assert "Received 128 KiB/s" in page.locator("#traffic").inner_text()
        assert page.locator("#failed").inner_text()=="11"
        assert "[Synthetic demo]" in page.locator("#handoff").input_value()
        assert page.locator("#events tr").count()==10
        assert "end excluded" in page.locator("#stamp").inner_text()
        assert len(page.locator("#events td").first.text_content()) == 19
        assert page.locator("#chart i").last.bounding_box() is None or page.locator("#chart i").last.bounding_box()["height"]==0
        assert page.locator("#chart i").nth(1).bounding_box()["height"]>0
        page.locator("#timeline summary").press("Enter")
        page.locator("#trend summary").press("Enter")
        assert "Longest gap: 1,425 min" in page.locator("#gap").inner_text()
        for name in ("Minute totals in UTC", "Recent security events",
                     "Hourly totals and coverage", "Daily totals"):
            expect(page.get_by_role("table", name=name, exact=True)).to_be_visible()
        assert page.locator("#hours tr").count()==24
        assert page.locator("#hourChart .missing").count()==23
        assert page.locator("#hourChart .partial").count()==1
        assert page.locator("#minutes tr").count()==15
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        toggle = page.get_by_role("checkbox",name="Pause automatic refresh")
        toggle.press("Space")
        assert toggle.is_checked()
        assert "Paused" in page.locator("#paused").inner_text()
        with page.expect_response("**/snapshot"):
            page.locator("#refresh").press("Enter")
        assert toggle.is_checked()
        expect(page.locator("#refresh")).to_be_enabled()
        with page.expect_response("**/snapshot"):
            toggle.press("Space")
        assert not toggle.is_checked()
        expect(page.locator("#refresh")).to_be_enabled()
        with page.expect_download() as download:
            page.locator("#pdf").click()
        assert download.value.path().read_bytes().startswith(b"%PDF")
        pages = PdfReader(str(download.value.path())).pages
        assert len(pages) == 1
        if "--contrast" in sys.argv:
            from check_layout import verify_page
            verify_page(pages[0])
        contents = pages[0].extract_text()
        assert "SYNTHETIC DEMO" in contents and "Received 128 KiB/s" in contents
        print(width,"passed")
    page.route("**/report.pdf?*",lambda route: route.fulfill(status=409,body="Expired"))
    page.locator("#pdf").click()
    page.get_by_text("Report unavailable. Refresh and try again.").wait_for(timeout=3000)
    page.unroute("**/report.pdf?*")
    page.route("**/report.pdf?*",lambda route: route.fulfill(
        status=200,content_type="application/pdf",body="%PDF-1.4 truncated"))
    with page.expect_response("**/report.pdf?*") as malformed:
        page.locator("#pdf").click()
    assert malformed.value.status == 200
    page.get_by_text("Report unavailable. Refresh and try again.").wait_for(timeout=3000)
    page.unroute("**/report.pdf?*")
    with page.expect_download(timeout=5000) as retry:
        page.locator("#pdf").click()
    assert len(PdfReader(str(retry.value.path())).pages) == 1
    # Use a complete demo body with a partial status to isolate HTTP handling.
    demo = page.request.get("http://127.0.0.1:8765/snapshot").body()
    page.route("**/snapshot", lambda route: route.fulfill(
        status=206, content_type="application/json", body=demo))
    page.locator("#refresh").click()
    page.locator("#panel").wait_for(state="hidden", timeout=3000)
    assert page.locator("#panel").get_attribute("data-revision") is None
    page.unroute("**/snapshot")
    page.locator("#refresh").click()
    page.locator("#panel").wait_for(timeout=3000)
    page.route("**/snapshot",lambda route: route.abort())
    page.locator("#refresh").click()
    page.locator("#panel").wait_for(state="hidden",timeout=3000)
    assert page.locator("#stamp").inner_text() == "No current sample"
    page.unroute("**/snapshot")
    page.locator("#refresh").click()
    page.locator("#panel").wait_for(timeout=3000)
    # Simulate an inaccessible Security channel without touching the real log.
    denied = page.request.get("http://127.0.0.1:8765/snapshot").json()
    denied.update(state="Permission denied", revision="denied", failed=None,
                  locked=None, ai=True, minutes=[], events=[], hours=[], days=[],
                  alerts=[], storage="No readings saved.")
    page.route("**/snapshot", lambda route: route.fulfill(json=denied))
    refresh = page.locator("#refresh")
    refresh.press("Enter")
    expect(page.locator("#status")).to_contain_text("Permission denied")
    expect(refresh).to_be_focused()
    for key in ("failed", "locked"):
        expect(page.locator("#" + key)).to_have_text("unknown")
    for key in ("pdf", "explain", "timeline", "trend"):
        expect(page.locator("#" + key)).to_be_hidden()
    expect(page.locator("#events tr")).to_have_count(0)
    assert "Failed sign-ins unknown" in page.locator("#handoff").input_value()
    page.unroute("**/snapshot")
    page.keyboard.press("Enter")
    expect(page.locator("#failed")).to_have_text("11")
    expect(page.locator("#pdf")).to_be_visible()
    expect(refresh).to_be_focused()
    if "--contrast" in sys.argv:
        page.emulate_media(forced_colors="active")
        page.goto("http://127.0.0.1:8765/")
        expect(page.locator("#failed")).to_have_text("11")
        assert page.evaluate("matchMedia('(forced-colors: active)').matches")
        tree = page.locator("main").aria_snapshot()
        for landmark in ('heading "Security overview"', 'checkbox "Pause automatic refresh"',
                         'table "Recent security events"', 'link "Download PDF summary"'):
            assert landmark in tree, landmark
        page.keyboard.press("Tab")
        expect(refresh).to_be_focused()
        assert refresh.evaluate("e => getComputedStyle(e).outlineWidth") == "3px"
        page.keyboard.press("Tab")
        expect(toggle).to_be_focused()
        page.keyboard.press("Space")
        expect(toggle).to_be_checked()
        page.keyboard.press("Tab")
        expect(page.locator("#timeline summary")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.get_by_role("table", name="Minute totals in UTC")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        def paint(selector):
            return page.locator(selector).first.evaluate("""e => {
                const s = getComputedStyle(e);
                return [s.backgroundColor, s.backgroundImage];
            }""")
        solid = paint("#chart i:last-child")
        hatch = paint("#chart i:first-child")
        gaps = paint("#hourChart .missing")
        assert solid == paint(".legend b") and solid[0] != paint("article")[0]
        assert hatch == paint(".legend em") and "gradient" in hatch[1]
        assert "gradient" in gaps[1] and gaps != hatch
        print("Forced colors and keyboard navigation passed")
    assert not errors, errors
    browser.close()
