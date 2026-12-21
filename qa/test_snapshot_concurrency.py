"""Run from the project root with python -m unittest discover -s qa -p test_snapshot_concurrency.py"""
import asyncio
from collections import Counter
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx
from pypdf import PdfReader

import app


class SnapshotConcurrency(unittest.TestCase):
    def test_reports_follow_selected_minute(self):
        asyncio.run(self.exercise())

    async def exercise(self):
        start = 1798761480  # Cross midnight UTC during the test.
        now = start
        clock = SimpleNamespace(time=lambda: now, monotonic=lambda: now - start)
        sample = app.sample
        revisions = []
        windows = {}
        with TemporaryDirectory() as root, patch.object(app, "time", clock), \
                patch.object(app, "sample", side_effect=lambda demo: sample(demo, now)) as reads, \
                patch.object(app, "report", wraps=app.report) as reports:
            server = app.create_app(demo=True, path=Path(root) / "history.sqlite")
            transport = httpx.ASGITransport(app=server)
            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8765",
                                         trust_env=False) as client:
                for minute in range(10):
                    now = start + minute * 60
                    requested = revisions[-2:] * 4
                    calls = [client.get("/snapshot") for _ in range(24)]
                    calls.extend(client.get("/report.pdf", params={"revision": rev})
                                 for rev in requested)
                    results = await asyncio.gather(*calls)
                    for response in results:
                        self.assertEqual(response.headers["cache-control"], "no-store")
                    current = results[0].json()
                    for response in results[:24]:
                        self.assertEqual(response.status_code, 200)
                        self.assertEqual(response.json(), current)
                    self.assertEqual(current["end"], now)
                    self.assertNotIn(current["revision"], revisions)
                    self.assertEqual(reads.call_count, minute + 1)
                    begin = datetime.fromtimestamp(now - 900, timezone.utc)
                    end = datetime.fromtimestamp(now, timezone.utc)
                    windows[current["revision"]] = (
                        f"15 minutes {begin:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M} UTC (end excluded)"
                    )
                    for rev, response in zip(requested, results[24:], strict=True):
                        if rev == revisions[-1]:
                            self.assertEqual(response.status_code, 200)
                            self.assertTrue(response.content.startswith(b"%PDF-"))
                            self.assertTrue(response.content.rstrip().endswith(b"%%EOF"))
                            pdf = PdfReader(BytesIO(response.content), strict=True)
                            self.assertEqual(len(pdf.pages), 1)
                            page = " ".join(pdf.pages[0].extract_text().split())
                            self.assertIn("SYNTHETIC DEMO", page)
                            self.assertIn(windows[rev], page)
                            self.assertNotIn(windows[current["revision"]], page)
                            self.assertIn("Failed sign-ins 11 Account lockouts 1", page)
                            self.assertIn("PRIVATE / Aggregate data only", page)
                        else:
                            self.assertEqual(response.status_code, 409)
                    revisions.append(current["revision"])
            rendered = Counter((call.args[0]["revision"], call.args[0]["end"])
                               for call in reports.call_args_list)
            expected = Counter({(rev, start + i * 60): 4
                                for i, rev in enumerate(revisions[:-1])})
            self.assertEqual(rendered, expected)
            self.assertEqual(list(Path(root).iterdir()), [])
