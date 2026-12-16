"""Synthetic HTTP endpoint on an ephemeral loopback port. No model required."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

import app
from monitor import sample


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.server.requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        if getattr(self.server, "stall", False):
            self.server.release.wait(5)
            return
        self.send_response(self.server.status)
        self.send_header("Content-Type", getattr(self.server, "media", "application/json"))
        if getattr(self.server, "ranged", False):
            self.send_header("Content-Range", "bytes 0-44/80")
        self.send_header("Location","/redirected")
        self.end_headers()
        self.wfile.write(self.server.body)


class LocalModel(TestCase):
    def setUp(self):
        server = self.server = ThreadingHTTPServer(("127.0.0.1",0), Fixture)
        server.requests = []
        server.status = 200
        server.body = b'{"response":"Fixture explanation","done":true}'
        thread = Thread(target=server.serve_forever,args=(0.02,),daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join,2)
        self.addCleanup(server.shutdown)
        self.enterContext(patch.object(app,"OLLAMA_URL",
            f"http://127.0.0.1:{server.server_port}/api/generate"))
        self.data = sample(True)
        self.data["events"] = ["fixture-private"]

    def test_aggregate_only(self):
        self.assertEqual(app.explain(self.data),"Fixture explanation")
        payload, = self.server.requests
        self.assertEqual(set(payload),{"model","prompt","stream","options"})
        self.assertIn("Failed logins 11, lockouts 1",payload["prompt"])
        self.assertNotIn("fixture-private",str(payload))
        self.assertFalse(payload["stream"])

    def test_display_controls_and_recovery(self):
        with TestClient(app.create_app(ai=True), base_url="http://127.0.0.1:8765") as client:
            def ask(text):
                self.server.body = json.dumps({"response":text,"done":True}).encode()
                return client.post("/explain", headers={"x-sentinel":"local"})
            for char in ("\x00", "\x1b", "\x85", "\u202e", "\u2066"):
                with self.subTest(code=ord(char)):
                    result = ask("fixture" + char + "private")
                    self.assertEqual(result.status_code, 503)
                    self.assertIn("unavailable", result.json()["text"])
                    self.assertNotIn("private", result.text)
            valid = "Check counts.\n\tReview café sign-ins."
            result = ask(valid)
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json()["text"], valid)

    def test_partial_and_ambiguous_responses_then_recovery(self):
        normal = self.server.body
        with TestClient(app.create_app(ai=True), base_url="http://127.0.0.1:8765") as client:
            revision = client.get("/snapshot").json()["revision"]
            def ask():
                return client.post("/explain", params={"revision":revision},
                                   headers={"x-sentinel":"local"})
            for status, ranged, media, body in (
                    (206, False, "application/json", normal),
                    (200, True, "application/json", normal),
                    (200, False, "text/html", normal),
                    (200, False, "application/json", b'{"done":false,"done":true,"response":"fixture"}'),
                    (200, False, "application/json", b'{"done":true,"response":"x","response":"fixture"}'),
                    (200, False, "application/json", b'{"done":true,"score":NaN,"response":"fixture"}')):
                with self.subTest(status=status, ranged=ranged, media=media, body=body):
                    self.server.status, self.server.ranged = status, ranged
                    self.server.media, self.server.body = media, body
                    reply = ask()
                    self.assertEqual(reply.status_code, 503)
                    self.assertEqual(reply.json(), {"text":app.MODEL_ERROR})
                    self.assertEqual(client.get("/report.pdf", params={"revision":revision}).status_code, 200)
            self.server.media = "Application/JSON; charset=utf-8"
            self.server.body = normal
            self.assertEqual(ask().json(), {"text":"Fixture explanation"})

    def test_redirect_refused(self):
        self.server.status = 307
        self.assertIn("unavailable",app.explain(self.data))
        self.assertEqual(len(self.server.requests),1)

    def test_header_stall_releases_model_slot(self):
        self.server.release = Event()
        self.server.stall = True
        with TestClient(app.create_app(ai=True), base_url="http://127.0.0.1:8765") as client:
            def ask():
                return client.post("/explain", headers={"x-sentinel":"local"}).json()["text"]
            try:
                with patch.object(app, "MODEL_TIMEOUT", 0.5):
                    self.assertIn("unavailable", ask())
                    self.assertEqual(len(self.server.requests), 1)
            finally:
                self.server.stall = False
                self.server.release.set()
            self.assertEqual(ask(), "Fixture explanation")
            self.assertEqual(client.get("/report.pdf").status_code, 200)

    def test_no_partial_advice(self):
        normal = self.server.body
        for payload in ({"response":"partial"},
                        {"response":"partial","done":True,"done_reason":"length"},
                        {"response":"x"*901,"done":True}):
            with self.subTest(keys=list(payload),size=len(payload["response"])):
                self.server.body = json.dumps(payload).encode()
                self.assertIn("unavailable", app.explain(self.data))
        self.server.body = normal
        self.assertEqual(app.explain(self.data), "Fixture explanation")

    def test_invalid_then_valid(self):
        normal = self.server.body
        for body in (b'{"response":"ok","done":false}', b'{"response":42}', b'[]',
                     b'{"response":"ok","error":"fixture"}', b'not JSON',
                     b'{"response":"' + bytes([92]) + b'ud800"}',
                     b'{"response":"' + b'x'*app.MAX_REPLY + b'"}'):
            self.server.body = body
            self.assertIn("unavailable",app.explain(self.data))
        self.server.body = normal
        self.assertEqual(app.explain(self.data),"Fixture explanation")


class ConcurrentRequests(TestCase):
    def test_busy_then_available(self):
        entered, release = Event(), Event()
        def busy(data):
            entered.set()
            release.wait(5)
            return "ok"
        api = app.create_app(ai=True)
        def request():
            with TestClient(api,base_url="http://127.0.0.1:8765") as client:
                return client.post("/explain",headers={"x-sentinel":"local"}).status_code
        results = []
        with patch.object(app,"explain",busy):
            thread = Thread(target=lambda: results.append(request()))
            thread.start()
            try:
                self.assertTrue(entered.wait(3))
                self.assertEqual(request(),429)
            finally:
                release.set()
                thread.join(5)
            self.assertEqual(results,[200])
            self.assertEqual(request(),200)
