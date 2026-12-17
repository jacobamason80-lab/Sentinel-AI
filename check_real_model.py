"""Disposable Windows CI only. Never bundle or install a model for the user."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

import psutil
from playwright.sync_api import sync_playwright, expect

from check_model_ui import BASE

MODEL = "llama3.2:3b"
HOST = "127.0.0.1:11434"


def download(root):
    url = "https://api.github.com/repos/ollama/ollama/releases/tags/v0.40.23"
    with urllib.request.urlopen(url, timeout=30) as response:
        release = json.load(response)
    name = "ollama-windows-amd64.zip"
    asset = next(a for a in release["assets"] if a["name"] == name)
    link = asset["browser_download_url"]
    if not link.startswith("https://github.com/ollama/ollama/releases/download/"):
        raise ValueError("Unexpected release origin")
    archive = root / name
    with urllib.request.urlopen(link, timeout=90) as src, archive.open("wb") as dst:
        shutil.copyfileobj(src, dst, 1024 * 1024)
    with archive.open("rb") as src:
        digest = hashlib.file_digest(src, "sha256").hexdigest()
    if (asset.get("digest") != "sha256:" + digest
            or digest != "c43626a8ce01eb4c7b87cc2feca472871ce4acf040c8a3ddccde176e02af8358"):
        raise ValueError("Ollama release checksum mismatch")
    print("Ollama", release["tag_name"], "verified SHA256", digest, flush=True)
    with zipfile.ZipFile(archive) as package:
        package.extractall(root)
    archive.unlink()
    return root / "ollama.exe"


@contextmanager
def listener(cmd, env, port):
    with subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as child:
        try:
            process = psutil.Process(child.pid)
            deadline = time.monotonic() + 40
            while child.poll() is None and time.monotonic() < deadline:
                if any(c.status == psutil.CONN_LISTEN and c.laddr == ("127.0.0.1", port)
                       for c in process.net_connections(kind="tcp")):
                    yield
                    return
                time.sleep(.25)
            raise RuntimeError(f"Test process did not own loopback port {port}")
        finally:
            if child.poll() is None:
                children = process.children(recursive=True)
                child.kill()
                for descendant in children:
                    try:
                        descendant.kill()
                    except psutil.NoSuchProcess:
                        pass
                psutil.wait_procs(children, timeout=10)


def exercise():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(BASE) else r.abort())
        page.goto(BASE)
        expect(page.locator("#source")).to_have_text("Synthetic demo")
        page.locator("#pause").check()
        expect(page.locator("#failed")).to_have_text("11")
        button = page.get_by_role("button", name="Explain with local Ollama")
        start = time.monotonic()
        with page.expect_response("**/explain?*", timeout=30000) as response:
            button.press("Enter")
        if response.value.status != 200:
            raise RuntimeError(f"Real model HTTP {response.value.status} after {time.monotonic()-start:.1f}s")
        expect(button).to_be_enabled()
        note = page.locator("#note")
        prefix = "Verify independently. "
        value = note.text_content()
        if not value.startswith(prefix) or not value[len(prefix):].strip() or note.locator("*").count():
            raise RuntimeError("Expected a plain text explanation with verification warning")
        expect(page.locator("#failed")).to_have_text("11")
        print(f"Real model UI passed in {time.monotonic()-start:.1f}s, {len(value)-len(prefix)} characters")
        browser.close()


def main():
    if (os.name != "nt" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("GITHUB_ACTIONS") != "true"):
        raise RuntimeError("Requires disposable hosted Windows")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        exe = download(root)
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "TEMP", "TMP", "PATH", "LOCALAPPDATA",
                                         "WINDIR", "PROGRAMDATA", "NUMBER_OF_PROCESSORS", "PATHEXT")}
        env.update(OLLAMA_HOST=HOST, OLLAMA_MODELS=str(root / "models"), OLLAMA_NO_CLOUD="1",
                   OLLAMA_NUM_PARALLEL="1", USERPROFILE=tmp, HOME=tmp)
        with listener([exe, "serve"], env, 11434):
            subprocess.run([exe, "pull", MODEL], env=env, timeout=420, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with client.open(f"http://{HOST}/api/tags", timeout=10) as response:
                digest = next(m["digest"] for m in json.load(response)["models"] if m["name"] == MODEL)
            if digest != "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72":
                raise ValueError("Unexpected model version")
            print("Ollama model verified", digest, flush=True)
            request = urllib.request.Request(f"http://{HOST}/api/generate",
                data=json.dumps(dict(model=MODEL, prompt="", stream=False)).encode(),
                headers={"Content-Type": "application/json"})
            try:
                with client.open(request, timeout=90) as response:
                    if json.load(response).get("done") is not True:
                        raise RuntimeError("Model preload incomplete")
            except urllib.error.HTTPError as exc:
                detail = exc.read(4096).lower()
                flags = [key for key in ("memory", "runner", "library", "load", "cuda", "model",
                         "not found", "access", "process", "exit status", "unsupported", "cpu")
                         if key.encode() in detail]
                raise RuntimeError(f"Ollama preload HTTP {exc.code}, categories {flags}") from None
            print("Ollama preload passed", flush=True)
            app = Path(env["LOCALAPPDATA"]) / "Programs/SentinelAI/SentinelAI.exe"
            with listener([app, "--ollama"], os.environ.copy(), 8765):
                exercise()


if __name__ == "__main__":
    main()
