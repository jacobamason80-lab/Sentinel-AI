"""Test only the duplicate synthetic process on a disposable Windows runner."""
import ctypes as ct
from ctypes import wintypes as win
import os
from pathlib import Path
import subprocess
import time
import sys


class Key(ct.Structure):
    _fields_ = [("down", win.BOOL), ("repeat", win.WORD), ("vk", win.WORD),
                ("scan", win.WORD), ("char", win.WCHAR), ("state", win.DWORD)]


class Record(ct.Structure):
    _fields_ = [("kind", win.WORD), ("event", Key)]


def exercise(child, inspect_only=False):
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    kernel.FreeConsole()
    deadline = time.monotonic() + 25
    while not kernel.AttachConsole(child.pid):
        if time.monotonic() >= deadline or (not inspect_only and child.poll() is not None):
            raise RuntimeError("No separate duplicate console")
        time.sleep(0.1)
    handles = []

    def console_handle(name):
        # Standard streams may still point at CI pipes after AttachConsole.
        kernel.CreateFileW.restype = win.HANDLE
        handle = win.HANDLE(kernel.CreateFileW(name, win.DWORD(0xC0000000), 3, None, 3, 0, None))
        if handle.value == win.HANDLE(-1).value:
            raise RuntimeError("Cannot open isolated console")
        handles.append(handle)
        return handle

    try:
        output = console_handle("CONOUT$")
        if inspect_only:
            owners = (win.DWORD * 4)()
            if (kernel.GetConsoleProcessList(owners, 4) != 2
                    or set(owners[:2]) != {os.getpid(), child.pid}):
                raise RuntimeError("Expected isolated shortcut console")
            buffer = ct.create_unicode_buffer(8192)
            count = win.DWORD()
            if not kernel.ReadConsoleOutputCharacterW(output, buffer, len(buffer), 0, ct.byref(count)):
                raise RuntimeError("Could not inspect shortcut console")
            text = "".join(buffer[:count.value].split())
            if not all(item in text for item in ("Dashboard:http://127.0.0.1:8765/", "Ctrl+C",
                                                "pastetheaddressaboveintoyourbrowser")):
                raise RuntimeError("Missing manual browser guidance")
            if "Dashboardrequestedreadings" in text:
                return 0
            if "BrowserrequestsenttoWindows" in text:
                return 10
            return 11
        keyboard = console_handle("CONIN$")
        buffer = ct.create_unicode_buffer(8192)
        count = win.DWORD()
        while child.poll() is None and time.monotonic() < deadline:
            # COORD(0, 0) is a pair of zero 16-bit values passed by value.
            if not kernel.ReadConsoleOutputCharacterW(output, buffer, len(buffer), 0,
                                                       ct.byref(count)):
                raise RuntimeError("Could not inspect isolated console")
            screen = "".join(buffer[:count.value].split())
            if "PressEntertoclose." in screen:
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("Missing Enter prompt")
        if not all(word in screen for word in ("Sentinelcouldnotstart", "port8765", "Ctrl+C")):
            raise RuntimeError("Missing recovery instructions")
        if "Dashboard:" in screen:
            raise RuntimeError("Unexpected duplicate dashboard")
        time.sleep(0.5)
        # Never send input to a shared desktop or a pre-existing console.
        pids = (win.DWORD * 4)()
        if (child.poll() is not None or kernel.GetConsoleProcessList(pids, 4) != 2
                or set(pids[:2]) != {os.getpid(), child.pid}):
            raise RuntimeError("Unexpected console ownership")
        enter = (Record * 2)(*(Record(1, Key(down, 1, 13, 28, "\r", 0))
                               for down in (True, False)))
        if not kernel.WriteConsoleInputW(keyboard, enter, 2, ct.byref(count)) or count.value != 2:
            raise RuntimeError("Could not submit Enter")
        if child.wait(timeout=10) != 3:
            raise RuntimeError("Unexpected duplicate exit")
    finally:
        for handle in handles:
            kernel.CloseHandle(handle)
        kernel.FreeConsole()


def visible_demo(expected_pid=None):
    """Check all top-level browser windows before manual navigation."""
    import psutil
    user = ct.WinDLL("user32", use_last_error=True)
    user.MonitorFromWindow.restype = win.HANDLE
    found = []

    @ct.WINFUNCTYPE(win.BOOL, win.HWND, win.LPARAM)
    def visit(handle, _):
        hwnd = win.HWND(handle)
        pid = win.DWORD()
        user.GetWindowThreadProcessId(hwnd, ct.byref(pid))
        if expected_pid is not None and pid.value != expected_pid:
            return True
        try:
            if psutil.Process(pid.value).name().lower() not in ("msedge.exe", "chrome.exe", "firefox.exe"):
                return True
        except psutil.Error:
            return True
        if user.IsWindowVisible(hwnd) and not user.IsIconic(hwnd) and user.MonitorFromWindow(hwnd, 0):
            title = ct.create_unicode_buffer(256)
            user.GetWindowTextW(hwnd, title, len(title))
            if "Sentinel AI · Security overview" in title.value:
                found.append(True)
        return True

    if not user.EnumWindows(visit, 0):
        raise ct.WinError(ct.get_last_error())
    return bool(found)


def fresh_profiles():
    """Test manual recovery separately from the shell-selected browser."""
    from playwright.sync_api import expect, sync_playwright

    base = "http://127.0.0.1:8765/"
    with sync_playwright() as driver:
        for channel in ("msedge", "chrome"):
            # Each launch uses Playwright's new temporary user data directory.
            browser = driver.chromium.launch(channel=channel, headless=False)
            try:
                context = browser.new_context(service_workers="block")
                session = browser.new_browser_cdp_session()
                processes = session.send("SystemInfo.getProcessInfo")["processInfo"]
                pid = next(p["id"] for p in processes if p["type"] == "browser")
                session.detach()
                context.route("**/*", lambda r: r.continue_()
                              if r.request.url.startswith(base) else r.abort())
                page = context.new_page()
                page.goto(base)
                page.bring_to_front()
                expect(page.locator("#source")).to_have_text("Synthetic demo")
                page.locator("#pause").press("Space")
                expect(page.locator("#pause")).to_be_checked()
                deadline = time.monotonic() + 10
                while not visible_demo(pid):
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Fresh dashboard window not on monitor")
                    page.wait_for_timeout(200)
                print(f"Fresh {channel} profile visible, synthetic label and keyboard pause passed")
            finally:
                browser.close()


def main():
    if (os.name != "nt" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("GITHUB_REPOSITORY") != "jacobamason80-lab/Sentinel-AI"
            or os.getenv("GITHUB_REF") != "refs/heads/main"):
        raise SystemExit("Requires disposable Windows main build")
    if sys.argv[1:] == ["--fresh-profiles"]:
        fresh_profiles()
        return
    exe = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "SentinelAI" / "SentinelAI.exe"
    if len(sys.argv) == 3 and sys.argv[1] == "--inspect-demo":
        import psutil
        child = psutil.Process(int(sys.argv[2]))
        if Path(child.exe()) != exe or child.cmdline()[1:] != ["--open-browser"]:
            raise RuntimeError("Expected installed synthetic demo")
        observed = visible_demo()
        for _ in range(20):
            if observed:
                break
            time.sleep(.25)
            observed = visible_demo()
        print("Non-minimized Sentinel window on monitor observed" if observed else
              "Non-minimized Sentinel window on monitor unconfirmed", flush=True)
        raise SystemExit(exercise(child, inspect_only=True))
    with subprocess.Popen([str(exe), "--open-browser"], cwd=exe.parent,
                          creationflags=subprocess.CREATE_NEW_CONSOLE) as child:
        try:
            exercise(child)
        finally:
            if child.poll() is None:
                child.kill()


if __name__ == "__main__":
    main()
