"""Exercise local explanation contention without contacting a model or Windows."""
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

import httpx

import app


class ExplanationRecovery(IsolatedAsyncioTestCase):
    async def test_busy_timeout_and_retry(self):
        entered, release = Event(), Event()
        calls = []

        def model(data):
            calls.append((data["failed"], data["locked"]))
            if len(calls) == 1:
                entered.set()
                if not release.wait(15):
                    raise AssertionError("Test did not release simulated model")
                raise httpx.ReadTimeout("synthetic timeout")
            return "Check the synthetic counts."

        with TemporaryDirectory() as folder:
            history = Path(folder) / "demo.sqlite"
            dashboard = app.create_app(demo=True, ai=True, path=history)
            transport = httpx.ASGITransport(app=dashboard)
            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8765") as client:
                sample = (await client.get("/snapshot")).json()
                params = {"revision": sample["revision"]}
                headers = {"x-sentinel": "local"}

                async def request():
                    return await client.post("/explain", params=params, headers=headers)

                with patch.object(app, "read_explanation", side_effect=model):
                    first = asyncio.create_task(request())
                    try:
                        self.assertTrue(await asyncio.to_thread(entered.wait, 5))
                        busy = await asyncio.gather(*(request() for _ in range(8)))
                        self.assertEqual([r.status_code for r in busy], [429] * 8)
                        self.assertEqual(len(calls), 1)
                        report = await client.get("/report.pdf", params=params)
                        self.assertEqual(report.status_code, 200)
                        self.assertTrue(report.content.startswith(b"%PDF-"))
                    finally:
                        release.set()
                        failed = await first
                    self.assertEqual(failed.status_code, 503)
                    self.assertEqual(failed.json(), {"text": app.MODEL_ERROR})
                    retry = await request()
                    self.assertEqual(retry.status_code, 200)
                    self.assertEqual(retry.json(), {"text": "Check the synthetic counts."})
                    self.assertEqual(calls, [(sample["failed"], sample["locked"])] * 2)
            self.assertFalse(history.exists())
