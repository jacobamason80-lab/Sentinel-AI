"""Run from the project root with python -m unittest discover -s qa -p test_snapshot_concurrency.py"""
import asyncio
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx

import app


class SnapshotConcurrency(unittest.TestCase):
    def test_reports_follow_selected_minute(self):
        asyncio.run(self.exercise())

    async def exercise(self):
        start = 1800000000
        now = start
        clock = SimpleNamespace(time=lambda: now, monotonic=lambda: now - start)
        sample = app.sample
        revisions = []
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
                    for rev, response in zip(requested, results[24:], strict=True):
                        if rev == revisions[-1]:
                            self.assertEqual(response.status_code, 200)
                            self.assertTrue(response.content.startswith(b"%PDF-"))
                            self.assertTrue(response.content.rstrip().endswith(b"%%EOF"))
                        else:
                            self.assertEqual(response.status_code, 409)
                    revisions.append(current["revision"])
            rendered = Counter((call.args[0]["revision"], call.args[0]["end"])
                               for call in reports.call_args_list)
            expected = Counter({(rev, start + i * 60): 4
                                for i, rev in enumerate(revisions[:-1])})
            self.assertEqual(rendered, expected)
            self.assertEqual(list(Path(root).iterdir()), [])
