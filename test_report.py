import shutil
import unittest
from io import BytesIO

from fastapi.testclient import TestClient
import app

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None


@unittest.skipUnless(PdfReader, "Install pypdf to check exported text")
class ReportTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app.create_app(), base_url="http://127.0.0.1:8765")
        self.data = self.client.get("/snapshot").json()

    def read(self, content):
        pages = PdfReader(BytesIO(content)).pages
        self.assertEqual(len(pages), 1)
        return pages[0].extract_text()

    def test_full_page_geometry(self):
        from check_layout import verify_page
        self.data.update(days=[[i*86400, 2880000, 2880000, 1440] for i in range(8, 0, -1)],
                         partial=True, failed=2000, locked=0, state="Limited to newest 2000 events")
        self.data["alerts"].extend(["No active interface reported. Check local adapter status.",
                                    "Check Security log coverage. Saved counts may exceed current readings."])
        page = PdfReader(BytesIO(app.report(self.data))).pages[0]
        verify_page(page)
        self.assertEqual(page.extract_text().count("2,880,000"), 16)

    def test_midnight_window(self):
        import monitor
        sample = monitor.sample(True, 86700)
        self.data.update(sample)
        text = self.read(app.report(self.data))
        self.assertIn("1970-01-01 23:50 to 1970-01-02 00:05 UTC (end excluded)", text)

    def test_selected_demo(self):
        revision = self.data["revision"]
        result = self.client.get("/report.pdf", params={"revision": revision})
        self.assertEqual(result.status_code, 200)
        text = self.read(result.content)
        for expected in ("SYNTHETIC DEMO", "15 of 1,440", "Longest gap: 1,425 min", "Received 128 KiB/s", "Sent 32 KiB/s"):
            self.assertIn(expected, text)
        self.assertNotIn(str(revision), text)

    def test_partial_sample_and_eight_dates(self):
        self.data.update(demo=False, partial=True, failed=2000, locked=0,
                         state="Limited to newest 2000 events", links=None,
                         traffic={"reason": "Traffic counters unavailable."},
                         days=[[i*86400, 2880000, 0, 1440] for i in range(8, 0, -1)],
                         account="private-test-account")
        text = self.read(app.report(self.data))
        for expected in ("at least 2000", "excluded from saved history", "Unknown", "Traffic counters unavailable.",
                         "1970-01-02", "1970-01-09", "Limited to newest 2000 events"):
            self.assertIn(expected, text)
        self.assertEqual(text.count("2,880,000"), 8)
        self.assertNotIn("private-test-account", text)

    def test_zero_counts_depend_on_coverage(self):
        for key in ("failed", "locked"):
            with self.subTest(key=key):
                self.data.update(partial=True, failed=2000, locked=2000, state="Limited")
                self.data[key] = 0
                text = self.read(app.report(self.data))
                self.assertEqual(text.count("Unknown"), 1)
                self.assertNotIn("at least 0", text)
                self.assertIn("at least 2000", text)
                self.data.update(partial=False, state="OK")
                text = self.read(app.report(self.data))
                self.assertNotIn("Unknown", text)
                self.assertNotIn("excluded from saved history", text)

    def test_storage_failure(self):
        self.data.update(storage="History unavailable", hours=[], days=[])
        text = self.read(app.report(self.data))
        self.assertIn("History unavailable", text)
        self.assertIn("No saved daily readings", text)
        self.assertNotIn("of 1,440", text)
        self.assertNotIn("Longest gap", text)

    def test_retained_history_warning(self):
        self.data.update(storage=app.RETAINED, state="Counts fell on reread")
        text = self.read(app.report(self.data))
        self.assertIn(app.RETAINED, text)
        self.assertIn("Counts fell on reread", text)

@unittest.skipUnless(shutil.which("node"), "Node required for simulated export")
class ExportContract(unittest.TestCase):
    def test_demo_pdf_accepted_by_dashboard(self):
        import subprocess
        from pathlib import Path
        with TestClient(app.create_app(), base_url="http://127.0.0.1:8765") as client:
            result = client.get("/report.pdf")
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.headers["content-type"], "application/pdf")
            subprocess.run(["node", "check_render.cjs", "--pdf-stdin"],
                           cwd=Path(__file__).parent, input=result.content,
                           stdout=subprocess.DEVNULL, check=True, timeout=10)

    def test_dashboard_accepts_snapshot_responses(self):
        import json
        import subprocess
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as folder:
            for demo, state, rows in [(True, "OK", []), (False, "Permission denied", []),
                                      (False, "Limited to newest 2000 events", [(4625, 1799)] * 2000)]:
                with self.subTest(state=state), patch("app.time.time", return_value=1800), \
                     patch("monitor.windows_events", return_value=(state, rows)), \
                     patch("monitor.psutil.net_if_stats", return_value={}), \
                     TestClient(app.create_app(demo, path=Path(folder)/"db.sqlite"),
                                base_url="http://127.0.0.1:8765") as client:
                    result = client.get("/snapshot")
                    self.assertEqual(result.status_code, 200)
                    self.assertEqual(result.json()["state"], state)
                    payload = dict(headers=dict(result.headers), body=result.text)
                    subprocess.run(["node", "check_render.cjs", "--snapshot-stdin"],
                                   cwd=Path(__file__).parent, input=json.dumps(payload).encode(),
                                   check=True, timeout=10)
