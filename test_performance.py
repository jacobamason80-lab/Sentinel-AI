import json
import unittest

from fastapi.testclient import TestClient
import httpx
import psutil

import app
from check_performance import measure


class PerformanceChecks(unittest.TestCase):
    def test_summary(self):
        with TestClient(app.create_app(), base_url="http://127.0.0.1:8765") as client:
            result = measure(client, psutil.Process())
        self.assertEqual(result["snapshot"]["requests"], 100)
        self.assertEqual(result["report"]["requests"], 5)
        self.assertGreaterEqual(result["sampled_max_rss_bytes"], result["initial_rss_bytes"])
        for key in ("revision", "events", "minutes", "pid", "account"):
            self.assertNotIn(key, json.dumps(result))

    def test_measured_demo_matches_upload_schema(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from verify_preview import performance_hashes

        with TemporaryDirectory() as folder, TestClient(
                app.create_app(), base_url="http://127.0.0.1:8765") as client:
            for phase in ("clean", "upgrade"):
                data = measure(client, psutil.Process())
                data.update(phase=phase, source="c"*40, run_id="17", sha256="d"*64)
                (Path(folder)/f"performance-{phase}.json").write_text(json.dumps(data))
            hashes = performance_hashes(Path(folder), "c"*40, "17", "d"*64)
            self.assertEqual(len(hashes), 2)

    def test_refuse_live_or_invalid_reports(self):
        for demo, error in ((False, "synthetic"), (True, "Invalid report")):
            def reply(request):
                if request.url.path == "/snapshot":
                    return httpx.Response(200, json=dict(demo=demo, failed=11, locked=1,
                        minutes=[0]*15, revision="fixture", end=1800, state="OK", partial=False))
                self.assertTrue(demo)
                return httpx.Response(200, content=b"unavailable")
            with httpx.Client(transport=httpx.MockTransport(reply), base_url="http://test") as client:
                with self.assertRaisesRegex(ValueError, error):
                    measure(client, psutil.Process())

    def test_incomplete_and_mismatched_benchmark_reports(self):
        with TestClient(app.create_app(), base_url="http://127.0.0.1:8765") as client:
            sample = client.get("/snapshot").json()
            body = app.report(sample)
            wrong_time = app.report(sample | {"end": sample["end"] - 60})
            wrong_count = app.report(sample | {"failed": 12})
        for status, mime, extra, payload in (
                (206, "application/pdf", {}, body),
                (200, "application/pdf", {"Content-Range":"bytes 0-99/200"}, body),
                (200, "text/plain", {}, body),
                (200, "application/pdf", {}, b"%PDF-truncated"),
                (200, "application/pdf", {}, wrong_time),
                (200, "application/pdf", {}, wrong_count)):
            def reply(request):
                if request.url.path == "/snapshot":
                    return httpx.Response(200, json=sample)
                self.assertEqual(request.url.params["revision"], sample["revision"])
                return httpx.Response(status, headers={"Content-Type":mime, **extra}, content=payload)
            with self.subTest(status=status, mime=mime), httpx.Client(
                    transport=httpx.MockTransport(reply), base_url="http://test") as client:
                with self.assertRaisesRegex(ValueError, "Invalid report"):
                    measure(client, psutil.Process())

    def test_partial_snapshot_rejected_before_measurement(self):
        def reply(request):
            return httpx.Response(206, json={"demo": True})
        with httpx.Client(transport=httpx.MockTransport(reply), base_url="http://test") as client:
            with self.assertRaisesRegex(ValueError, "complete synthetic"):
                measure(client, psutil.Process())
