"""Disposable hosted Windows only. Verify screen reader text without transcripts."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import tempfile
import time
import urllib.request

import psutil
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8765/"
URL = "https://download.nvaccess.org/releases/2025.3.3/nvda_2025.3.3.exe"
# Microsoft winget-pkgs NVAccess.NVDA 2025.3.3
SHA = "15b5e9864032565e7f895e4d80d767f180db0ec264e892240e675c426cfca921"

PLUGIN = """
from pathlib import Path
import globalPluginHandler
import re
from speech.extensions import pre_speech
from synthDriverHandler import pre_synthSpeak

root = Path(__file__).resolve().parent
def match(stage, sequence):
    text = " ".join(part for part in sequence if isinstance(part, str)).lower()
    text = " ".join(re.findall("[a-z]+", text))
    for key, phrase in (("paused", "readings may be stale"),
                        ("offline", "local service unavailable"),
                        ("restored", "local service reconnected")):
        if phrase in text:
            (root / (stage + key)).touch()

def requested(speechSequence, **kwargs):
    match("requested-", speechSequence)

def dispatched(speechSequence, **kwargs):
    match("dispatched-", speechSequence)

class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self):
        super().__init__()
        pre_speech.register(requested)
        pre_synthSpeak.register(dispatched)
        (root / "ready").touch()

    def terminate(self):
        pre_speech.unregister(requested)
        pre_synthSpeak.unregister(dispatched)
        super().terminate()
"""

CONFIG = """[general]
language = en
showWelcomeDialogAtStartup = False
saveConfigurationOnExit = False
[update]
autoCheck = False
startupNotification = False
allowUsageStats = False
askedAllowUsageStats = True
[development]
enableScratchpadDir = True
"""


def prepare(root):
    installer = root / "reader.exe"
    with urllib.request.urlopen(URL, timeout=60) as response, installer.open("wb") as dest:
        shutil.copyfileobj(response, dest)
    with installer.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != SHA:
            raise RuntimeError("Screen reader digest mismatch")
    portable = root / "reader"
    silent = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([installer, "--create-portable-silent", f"--portable-path={portable}",
                    "--minimal", "--no-logging"], check=True, timeout=150, **silent)
    config = portable / "userConfig"
    markers = config / "scratchpad/globalPlugins"
    markers.mkdir(parents=True, exist_ok=True)
    (markers / "sentinelCheck.py").write_text(PLUGIN, encoding="utf-8")
    (config / "nvda.ini").write_text(CONFIG, encoding="utf-8")
    return portable / "nvda.exe", markers


def check(exe, markers):
    silent = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    reader = subprocess.Popen([exe, "--minimal", "--no-logging"], **silent)
    try:
        deadline = time.monotonic() + 45
        while not (markers / "ready").exists():
            if time.monotonic() > deadline or reader.poll() is not None:
                raise RuntimeError("NVDA observer did not start")
            time.sleep(.25)
        print("NVDA portable observer ready", flush=True)
        with sync_playwright() as driver:
            browser = driver.chromium.launch(headless=False, channel="msedge",
                                              args=["--force-renderer-accessibility"])
            page = browser.new_page(service_workers="block")
            page.route("**/*", lambda route: route.continue_()
                       if route.request.url.startswith(BASE) else route.abort())
            page.goto(BASE)
            page.bring_to_front()
            expect(page.locator("#source")).to_have_text("Synthetic demo")
            page.locator("#pause").focus()
            page.wait_for_timeout(3500)
            page.keyboard.press("Space")
            expect(page.locator("#pause")).to_be_checked()
            page.wait_for_timeout(4500)
            def interrupt(route):
                route.abort("internetdisconnected")

            page.route("**/snapshot", interrupt)
            page.locator("#refresh").press("Enter")
            expect(page.locator("#source")).to_have_text("Disconnected")
            page.wait_for_timeout(4500)
            page.unroute("**/snapshot", interrupt)
            page.locator("#refresh").press("Enter")
            expect(page.locator("#status")).to_contain_text("Local service reconnected")
            page.wait_for_timeout(4500)
            browser.close()
        for stage in ("requested", "dispatched"):
            seen = [key for key in ("paused", "offline", "restored")
                    if (markers / f"{stage}-{key}").exists()]
            print(f"NVDA {stage} matches {seen}", flush=True)
            if stage == "requested" and len(seen) != 3:
                raise RuntimeError("Incomplete NVDA announcement verification")
            if stage == "dispatched" and len(seen) != 3:
                print("NVDA synthesizer dispatch unverified", flush=True)
        # Independent SAPI test, never forward arbitrary desktop content.
        command = """
        $ErrorActionPreference = 'Stop'
        Add-Type -AssemblyName System.Speech
        $voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
        try {
            foreach ($phrase in @('Readings may be stale', 'Local service unavailable',
                                   'Local service reconnected')) {
                $audio = New-Object System.IO.MemoryStream
                try {
                    $voice.SetOutputToWaveStream($audio)
                    $voice.Speak($phrase)
                    $voice.SetOutputToNull()
                    if ($audio.Length -lt 1000) { throw 'No audio' }
                } finally { $audio.Dispose() }
            }
        } finally { $voice.Dispose() }
        """
        result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive",
                                 "-Command", command], timeout=40, **silent)
        if result.returncode:
            raise RuntimeError("Independent Windows speech synthesis unavailable")
        print("Independent Windows speech synthesis passed for three fixed phrases")
    finally:
        if reader.poll() is None:
            try:
                subprocess.run([exe, "--quit", "--no-logging"], timeout=15, **silent)
                reader.wait(timeout=15)
            except subprocess.TimeoutExpired:
                if reader.poll() is None:
                    reader.kill()
                    reader.wait(timeout=10)


if __name__ == "__main__":
    if (os.name != "nt" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("GITHUB_REPOSITORY") != "jacobamason80-lab/Sentinel-AI"
            or os.getenv("GITHUB_REF") != "refs/heads/main"):
        raise SystemExit("Requires disposable Windows main build")
    if any((p.info["name"] or "").lower() == "nvda.exe" for p in psutil.process_iter(["name"])):
        raise SystemExit("Existing screen reader present")
    # A hosted browser can hold an accessibility DLL until VM disposal.
    # The directory contains only portable binaries, config and fixed flags.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        check(*prepare(Path(folder)))
