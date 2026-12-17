"""Browser handoff on a disposable hosted demo. No user profile or SOL installation."""
from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from playwright.sync_api import expect

REVISION = "025ce3c424c45043a6d05cfe1823475fce0ac07a"
BASE = f"https://raw.githubusercontent.com/jacobamason80-lab/SOL-AI-Assistant/{REVISION}/"
PINS = {
    "sol.py": "fbd67ee93402a0facc5de1b1420098d14b43e8cb4f7967d7834b0ced38ae6caf",
    "helpdesk.html": "5e3392e182fe5631ab5036f60e5a6bf64ac2739f7d8040c67688cb91f9f963a7",
    "diagnostics.py": "527665fc3abc617bd991394f9a410cc26d82317f00cb4dfe3db6fb8f73086caa",
    "tickets.py": "178bd120df5b224ba22ca52085ceb2e92260435677df26fc9267dd5a0e293844",
}


def fetch(name):
    with urlopen(BASE + name, timeout=15) as response:
        return response.read(65537)


@contextmanager
def desk(root, read):
    for name, digest in PINS.items():
        data = read(name).replace(b"\r\n", b"\n")
        if sha256(data).hexdigest() != digest:
            raise ValueError("SOL release file mismatch")
        (root / name).write_bytes(data)
    env = dict(os.environ, LOCALAPPDATA=str(root), XDG_DATA_HOME=str(root))
    with subprocess.Popen([sys.executable, "-E", "-s", "sol.py", "--no-browser"],
                          cwd=root, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as child:
        try:
            line = child.stdout.readline()
            match = re.match(rb"SOL is running at (http://127\.0\.0\.1:\d+/) ", line)
            if not match:
                raise RuntimeError("SOL did not start")
            yield match[1].decode("ascii")
        finally:
            if child.poll() is None:
                child.terminate()
            try:
                child.wait(5)
            except subprocess.TimeoutExpired:
                child.kill()


def verify(driver, read=fetch, executable=None):
    with TemporaryDirectory() as folder, desk(Path(folder), read) as base:
        browser = driver.chromium.launch(headless=True, executable_path=executable)
        try:
            context = browser.new_context(service_workers="block")
            allowed = {"http://127.0.0.1:8765/" + path for path in
                       ("", "snapshot", "ui/app.js", "ui/style.css")}
            allowed.update([base + "helpdesk", base + "tickets"])
            context.route("**/*", lambda r: r.continue_() if r.request.url in allowed else r.abort())
            page = context.new_page()
            page.set_default_timeout(10000)
            page.goto("http://127.0.0.1:8765/")
            expect(page.locator("#source")).to_have_text("Synthetic demo")
            page.locator("#pause").check()
            page.get_by_text("Prepare a SOL help desk note", exact=True).press("Enter")
            note = page.locator("#handoff")
            text = note.input_value()
            if not re.fullmatch(
                r"\[Synthetic demo\] Sentinel AI · 15 minutes ending "
                r"\d{4}-\d\d-\d\dT\d\d:\d\d:00\.000Z · OK · Failed sign-ins 11 · "
                r"Lockouts 1\. Please review authentication activity\.", text):
                raise ValueError("Unexpected synthetic note")
            note.press("Control+a")
            note.press("Control+c")
            page.goto(base + "helpdesk")
            page.locator("#new").click()
            page.locator('[name="title"]').fill("Synthetic authentication review")
            description = page.locator('[name="description"]')
            description.press("Control+v")
            if description.input_value() != text:
                raise ValueError("Synthetic ticket text mismatch")
            page.locator("#submit").click()
            entry = page.locator("#list strong")
            expect(entry).to_have_text("Synthetic authentication review")
            page.reload()
            entry.click()
            if description.input_value() != text:
                raise ValueError("Synthetic ticket text mismatch")
            expect(page.locator('[name="priority"]')).to_have_value("Normal")
            expect(page.locator('[name="status"]')).to_have_value("Open")
            if not (Path(folder) / "SOL" / "tickets.sqlite3").is_file():
                raise RuntimeError("Missing disposable ticket database")
            print("Synthetic browser copy, SOL source save and reopen passed")
        finally:
            browser.close()
