"""Browser handoff tests with a synthetic listener and no real browser."""
from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import Mock, patch

import uvicorn
import app


class LaunchTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.open = Mock()
        self.server = app.DashboardServer(uvicorn.Config(app.create_app()), self.open)
        listener = Mock()
        self.socket = Mock()
        self.socket.getsockname.return_value = ("127.0.0.1", 8765)
        listener.sockets = [self.socket]
        self.server.servers = [listener]
        self.startup = self.enterContext(patch.object(uvicorn.Server, "startup"))
        self.output = self.enterContext(redirect_stdout(StringIO()))

    async def test_ready(self):
        self.server.started = True
        await self.server.startup()
        self.server.browser_thread.join(timeout=2)
        self.startup.assert_awaited_once()
        self.assertIn("Browser request sent to Windows", self.output.getvalue())
        self.assertTrue(self.server.config.app.state.awaiting_dashboard)
        self.open.assert_called_once_with("http://127.0.0.1:8765/")

    async def test_hidden_tab_recovery(self):
        self.server.started = True
        await self.server.startup()
        self.server.browser_thread.join(timeout=2)
        lines = self.output.getvalue().splitlines()
        self.assertIn("http://127.0.0.1:8765/", lines[0])
        self.assertIn("check the Sentinel AI tab", lines[1])
        self.assertIn("paste the address above", lines[1])

    async def test_stalled_shell_does_not_hold_startup(self):
        import asyncio
        from threading import Event
        release = Event()
        self.open.side_effect = lambda url: release.wait(5)
        self.server.started = True
        try:
            await asyncio.wait_for(self.server.startup(), timeout=2)
            self.assertTrue(self.server.browser_thread.daemon)
            self.assertTrue(self.server.browser_thread.is_alive())
            self.assertIn("paste the address", self.output.getvalue())
        finally:
            release.set()
            if self.server.browser_thread:
                self.server.browser_thread.join(timeout=2)

    async def test_thread_unavailable(self):
        self.server.started = True
        with patch("app.Thread.start", side_effect=RuntimeError("private fixture")):
            await self.server.startup()
        self.open.assert_not_called()
        self.assertIn("manually", self.output.getvalue())
        self.assertNotIn("private fixture", self.output.getvalue())

    async def test_busy_port(self):
        self.startup.side_effect = OSError("occupied")
        with self.assertRaises(OSError):
            await self.server.startup()
        self.open.assert_not_called()

    async def test_inactive_or_mismatched(self):
        await self.server.startup()
        self.server.started = True
        self.server.should_exit = True
        await self.server.startup()
        self.server.should_exit = False
        for address in [("127.0.0.1", 8766), ("0.0.0.0", 8765)]:
            self.socket.getsockname.return_value = address
            await self.server.startup()
        self.open.assert_not_called()

    async def test_browser_unavailable(self):
        self.server.started = True
        self.open.side_effect = OSError("private fixture")
        await self.server.startup()
        self.server.browser_thread.join(timeout=2)
        self.assertIn("manually", self.output.getvalue())
        self.assertIn("http://127.0.0.1:8765/", self.output.getvalue())
        self.assertNotIn("private fixture", self.output.getvalue())
        self.assertFalse(self.server.should_exit)

    async def test_headless_default(self):
        self.server.started = True
        self.server.opener = None
        await self.server.startup()
        self.assertEqual(self.output.getvalue(), "")


class OccupiedListenerTests(unittest.TestCase):
    def test_second_process_exits_without_browser_handoff(self):
        import socket
        import subprocess
        import sys
        from pathlib import Path

        # Own an ephemeral loopback listener so this test never contacts a
        # running dashboard or relies on port 8765 being free.
        child = """
import sys
import app
import uvicorn

def unexpected_open(url):
    print("unexpected browser handoff", flush=True)

app.DashboardServer(uvicorn.Config(app.create_app(), host="127.0.0.1",
                    port=int(sys.argv[1]), access_log=False), unexpected_open).run()
"""
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            port = listener.getsockname()[1]
            result = subprocess.run(
                [sys.executable, "-c", child, str(port)],
                cwd=Path(__file__).resolve().parent, capture_output=True, timeout=20)
            self.assertEqual(result.returncode, 3)
            self.assertIn(b"bind", result.stderr.lower())
            self.assertNotIn(b"unexpected browser handoff", result.stdout)
            self.assertNotIn(b"Dashboard:", result.stdout)
            with socket.create_connection(("127.0.0.1", port), timeout=2):
                listener.settimeout(2)
                connection, _ = listener.accept()
                connection.close()


class LaunchOptions(unittest.TestCase):
    def test_reject_shortened_modes_before_initialization(self):
        from contextlib import redirect_stderr
        for args in (["--l"], ["--liv"], ["--oll"], ["--open"],
                     ["--live", "--fixture-private"], ["--ollama=fixture-private"]):
            with self.subTest(args=args), patch.object(app, "create_app") as create, \
                    patch.object(app, "DashboardServer") as server, redirect_stderr(StringIO()) as output:
                with self.assertRaises(SystemExit) as error:
                    app.main(args)
                self.assertEqual(error.exception.code, 2)
                self.assertNotIn("fixture-private", output.getvalue())
                create.assert_not_called()
                server.assert_not_called()

    def test_explicit_modes_only(self):
        for args, demo, ai in (([], True, False), (["--live"], False, False),
                               (["--ollama"], True, True), (["--live", "--ollama"], False, True)):
            with self.subTest(args=args), patch.object(app, "create_app") as create, \
                    patch.object(app, "DashboardServer") as server:
                app.main(args)
                create.assert_called_once_with(demo, ai)
                server.return_value.run.assert_called_once_with()


class StartupRecovery(unittest.TestCase):
    def launch(self, shortcut, stream, code=3, started=False):
        server = Mock(started=started)
        server.run.side_effect = SystemExit(code)
        with redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as error:
            app.run_dashboard(server, shortcut, stream)
        self.assertEqual(error.exception.code, code)
        return output.getvalue()

    def test_shortcut_keeps_guidance_visible(self):
        stream = Mock()
        stream.isatty.return_value = True
        message = self.launch(True, stream)
        stream.readline.assert_called_once_with()
        for text in ("port 8765", "Ctrl+C", "Press Enter", "unknown listener"):
            self.assertIn(text, message)
        self.assertNotIn("http://", message)

    def test_no_pause_for_scripts_or_missing_console(self):
        for shortcut, tty in [(True, False), (False, True)]:
            stream = Mock()
            stream.isatty.return_value = tty
            self.assertNotIn("Press Enter", self.launch(shortcut, stream))
            stream.readline.assert_not_called()
        self.assertIn("could not start", self.launch(True, None))

    def test_no_prompt_on_other_exits(self):
        stream = Mock()
        self.assertEqual(self.launch(True, stream, code=0), "")
        self.assertEqual(self.launch(True, stream, started=True), "")
        stream.readline.assert_not_called()

    def test_interrupted_console_preserves_exit_code(self):
        stream = Mock()
        stream.readline.side_effect = OSError("private fixture")
        self.assertNotIn("private fixture", self.launch(True, stream))


class DashboardReceipt(unittest.TestCase):
    def test_only_first_successful_browser_request_reports(self):
        from fastapi.testclient import TestClient

        dashboard = app.create_app()
        headers = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Dest": "empty"}
        with TestClient(dashboard, base_url="http://127.0.0.1:8765") as client, \
                redirect_stdout(StringIO()) as output:
            client.get("/snapshot", headers=headers)
            dashboard.state.awaiting_dashboard = True
            client.get("/snapshot")
            client.get("/", headers=headers)
            client.get("/snapshot", headers={**headers, "Sec-Fetch-Dest": "document"})
            denied = client.get("/snapshot", headers={**headers, "Origin": "https://example.invalid"})
            self.assertEqual(denied.status_code, 403)
            self.assertEqual(output.getvalue(), "")
            for _ in range(2):
                self.assertEqual(client.get("/snapshot", headers=headers).status_code, 200)
            self.assertEqual(output.getvalue().strip(), "Dashboard requested readings. Keep this console open.")
