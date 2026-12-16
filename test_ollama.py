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
        self.send_response(self.server.status)
        self.send_header("Content-Type","application/json")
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

    def test_redirect_refused(self):
        self.server.status = 307
        self.assertIn("unavailable",app.explain(self.data))
        self.assertEqual(len(self.server.requests),1)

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
