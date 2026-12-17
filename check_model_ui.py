"""Exercise a synthetic demo and a disposable loopback model fixture only."""
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread
from time import monotonic, sleep

from playwright.sync_api import sync_playwright, expect
from test_ollama import Fixture, ThreadingHTTPServer
import psutil

BASE = "http://127.0.0.1:8765/"
PROMPT = ("Explain these 15-minute totals in plain English. Failed logins 11, "
          "lockouts 1. Give one safe verification step, no commands. "
          "Do not infer compromise. Under 70 words.")


class Model(Fixture):
    def do_POST(self):
        self.server.paths.append(self.path)
        if self.server.hold:
            self.server.requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.server.entered.set()
            self.server.release.wait(35)
            return
        super().do_POST()


def exercise(server, browser):
    page = browser.new_page(viewport={"width": 320, "height": 700})
    errors = []
    page.on("pageerror", lambda _: errors.append("script"))
    def local(route):
        if route.request.url.startswith(BASE):
            route.continue_()
        else:
            errors.append("non-dashboard request")
            route.abort()
    page.route("**/*", local)
    page.goto(BASE)
    expect(page.locator("#source")).to_have_text("Synthetic demo")
    page.locator("#pause").check()
    button = page.get_by_role("button", name="Explain with local Ollama")
    note = page.locator("#note")
    expect(note).to_have_attribute("role", "status")
    failure = "No usable reply. Check local Ollama and the installed model, then try again."
    reply = "<b>Check the synthetic example</b>"
    server.entered, server.release = Event(), Event()
    server.hold = True
    start = monotonic()
    try:
        with page.expect_response("**/explain?*", timeout=30000) as response:
            button.press("Enter")
            assert server.entered.wait(5)
            expect(button).to_be_disabled()
            with page.expect_download(timeout=10000) as pdf:
                page.locator("#pdf").press("Enter")
            assert pdf.value.path().read_bytes().startswith(b"%PDF")
            assert monotonic() - start < 18
        elapsed = monotonic() - start
        assert response.value.status == 503 and 19 <= elapsed < 25
        expect(note).to_have_text(failure)
        expect(button).to_be_enabled()
        expect(page.locator("#failed")).to_have_text("11")
        print(f"Simulated stalled service released after {elapsed:.1f}s, concurrent PDF passed")
    finally:
        server.hold = False
        server.release.set()
    for status, body, wanted in [
        (503, b'{}', failure),
        (200, b'{"done":false,"response":"incomplete"}', failure),
        (200, json.dumps(dict(done=True, response=reply)).encode(), "Verify independently. " + reply)
    ]:
        server.status, server.body = status, body
        with page.expect_response("**/explain?*") as response:
            button.press("Enter")
        assert response.value.status == (503 if wanted == failure else 200)
        expect(button).to_be_enabled()
        expect(button).to_be_focused()
        expect(note).to_have_text(wanted)
        assert not note.locator("b").count()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        expect(page.locator("#failed")).to_have_text("11")
        if status == 503:
            with page.expect_download() as pdf:
                page.locator("#pdf").press("Enter")
            assert pdf.value.path().read_bytes().startswith(b"%PDF")
    assert server.paths == ["/api/generate"] * 4
    expected = dict(model="llama3.2:3b", prompt=PROMPT, stream=False, options={"num_predict": 140})
    if server.requests != [expected] * 4 or errors:
        raise AssertionError("Unexpected requests or script errors")
    page.close()


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    env = os.environ.copy()
    if os.name == "nt":
        if env.get("RUNNER_ENVIRONMENT") != "github-hosted" or env.get("GITHUB_ACTIONS") != "true":
            raise RuntimeError("Requires disposable hosted Windows")
        root = Path(env["SYSTEMROOT"])
        env["PATH"] = os.pathsep.join(map(str, (root / "System32", root)))
        cmd = [str(Path(env["LOCALAPPDATA"]) / "Programs/SentinelAI/SentinelAI.exe")]
        options = {}
    else:
        cmd = [sys.executable, "app.py"]
        options = {}
    with ThreadingHTTPServer(("127.0.0.1", 11434), Model, bind_and_activate=False) as server:
        server.allow_reuse_address = False
        server.server_bind()
        server.server_activate()
        server.requests, server.paths = [], []
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with subprocess.Popen(cmd + ["--ollama"], env=env, stdout=subprocess.DEVNULL) as proc:
                try:
                    deadline = monotonic() + 30
                    while True:
                        if proc.poll() is not None or monotonic() > deadline:
                            raise RuntimeError("Demo did not start")
                        if any(c.status == psutil.CONN_LISTEN and c.laddr == ("127.0.0.1", 8765)
                               for c in psutil.Process(proc.pid).net_connections(kind="tcp")):
                            break
                        sleep(0.2)
                    with sync_playwright() as p:
                        browser = p.chromium.launch(**options)
                        exercise(server, browser)
                        browser.close()
                finally:
                    if proc.poll() is None:
                        proc.kill()
        finally:
            server.shutdown()
            thread.join()
    print("Synthetic model failure, PDF availability, retry and aggregate-only prompt passed")


if __name__ == "__main__":
    run()
