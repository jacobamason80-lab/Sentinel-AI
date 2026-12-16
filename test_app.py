import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

import httpx
from fastapi.testclient import TestClient

import app
import monitor

URL = "http://127.0.0.1:8765"


class Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.sqlite"
        self.client = TestClient(app.create_app(path=self.path), base_url=URL)

    def test_expired_revision_stays_expired_after_clock_correction(self):
        from types import SimpleNamespace
        for via_snapshot in (False, True):
            now = 864000
            clock = SimpleNamespace(time=lambda: now, monotonic=lambda: 1)
            with self.subTest(via_snapshot=via_snapshot), patch("app.time", clock), \
                    patch("app.sample", lambda demo: monitor.sample(True, now)), \
                    patch("app.explain", return_value="fixture") as model, \
                    TestClient(app.create_app(ai=True), base_url=URL) as client:
                params = {"revision": client.get("/snapshot").json()["revision"]}
                now += 121
                if via_snapshot:
                    client.get("/snapshot")
                else:
                    self.assertEqual(client.get("/report.pdf", params=params).status_code, 409)
                now -= 100
                self.assertEqual(client.get("/report.pdf", params=params).status_code, 409)
                self.assertEqual(client.post("/explain", params=params,
                                 headers={"x-sentinel": "local"}).status_code, 409)
                model.assert_not_called()
                fresh = client.get("/snapshot").json()["revision"]
                self.assertNotEqual(fresh, params["revision"])
                self.assertEqual(client.get("/report.pdf", params={"revision":fresh}).status_code, 200)

    def test_stalled_clock_cannot_extend_sample_lifetime(self):
        from types import SimpleNamespace
        now, elapsed = 864030, 0
        clock = SimpleNamespace(time=lambda: now, monotonic=lambda: elapsed)
        with patch("app.time", clock), patch("app.sample", lambda demo: monitor.sample(True, now)), \
                patch("app.explain", return_value="fixture") as model, \
                TestClient(app.create_app(ai=True), base_url=URL) as client:
            first = client.get("/snapshot").json()
            params = {"revision": first["revision"]}
            elapsed = 89
            self.assertEqual(client.get("/report.pdf", params=params).status_code, 200)
            elapsed = 90
            self.assertEqual(client.get("/report.pdf", params=params).status_code, 409)
            self.assertEqual(client.post("/explain", params=params,
                                         headers={"x-sentinel":"local"}).status_code, 409)
            model.assert_not_called()
            second = client.get("/snapshot").json()
            self.assertNotEqual(first["revision"], second["revision"])
            self.assertEqual(client.get("/report.pdf", params=params).status_code, 409)
            self.assertEqual(client.get("/report.pdf", params={"revision":second["revision"]}).status_code, 200)

    def test_rolling_hours(self):
        start = 86400 + 300
        end = start + 86400
        rows = [(start-60,99,99), (start,1,2), (start+3540,3,4),
                (start+3600,0,0), (end-60,0,1), (end,99,99)]
        d = dict(state="OK", demo=False, end=end, minutes=rows)
        for _ in range(2):
            _, hours = app.history(self.path, d, include_hours=True)
            self.assertEqual(len(hours), 24)
            self.assertEqual(hours[0], [start,4,6,2])
            self.assertEqual(hours[1], [start+3600,0,0,1])
            self.assertEqual(hours[2], [start+7200,None,None,0])
            self.assertEqual(hours[-1], [end-3600,0,1,1])
        d.update(state="Denied", minutes=[])
        self.assertEqual(app.history(self.path,d,include_hours=True)[1], hours)

    def test_ephemeral_hours(self):
        hours = self.client.get("/snapshot").json()["hours"]
        self.assertEqual(hours[-1][1:], [11,1,15])
        self.assertTrue(all(row[3] == 0 for row in hours[:-1]))
        self.assertFalse(self.path.exists())

    @patch("monitor.windows_events", return_value=("OK", []))
    @patch("monitor.psutil.net_if_stats", return_value={"fixture": Mock(isup=True)})
    @patch("monitor.psutil.net_io_counters")
    def test_cached_traffic(self, counters, stats, events):
        counters.side_effect = [{"privateAdapter": Mock(bytes_recv=n, bytes_sent=0, errin=0, errout=0)}
                                for n in (0, 61440)]
        client = TestClient(app.create_app(False, path=self.path), base_url=URL)
        with patch("app.time.time", return_value=864000):
            first = client.get("/snapshot").json()
            self.assertIn("reason", first["traffic"])
            self.assertEqual(client.get("/snapshot").json(), first)
            self.assertEqual(counters.call_count, 1)
        with patch("app.time.time", return_value=864060):
            second = client.get("/snapshot").json()
            self.assertEqual(counters.call_count, 2)
            self.assertNotIn("privateAdapter", str(second))
            self.assertNotIn(b"privateAdapter", self.path.read_bytes())

    def test_window(self):
        rows = [(4625,t) for t in (99,100,101,102,103,1000)] + [(9999,555)]
        result = monitor.analyze(rows,1000)
        self.assertEqual(result["failed"],4)
        self.assertFalse(result["alerts"])
        self.assertEqual(len(monitor.analyze(rows+[(4625,200),(4740,999)],1000)["alerts"]),2)

    def test_demo(self):
        with patch("monitor.windows_events",side_effect=AssertionError), patch("monitor.psutil.net_if_stats",side_effect=AssertionError):
            d = self.client.get("/snapshot").json()
            self.assertEqual((d["failed"],d["locked"]),(11,1))
            self.assertFalse(self.path.exists())

    def test_pdf(self):
        r = self.client.get("/report.pdf")
        self.assertTrue(r.content.startswith(b"%PDF"))
        self.assertEqual(r.headers["cache-control"],"no-store")

    def test_origin(self):
        for h in ({"Host":"example.org"},{"Origin":"https://example.org"},{"Sec-Fetch-Site":"cross-site"}):
            self.assertEqual(self.client.get("/snapshot",headers=h).status_code,403)

    def test_off(self):
        self.assertEqual(self.client.post("/explain",headers={"x-sentinel":"local"}).status_code,403)

    def test_ai(self):
        client = TestClient(app.create_app(ai=True), base_url=URL)
        with patch("app.httpx.AsyncClient") as factory:
            post = factory.return_value.__aenter__.return_value.stream = Mock()
            post.side_effect = httpx.ConnectError("private")
            self.assertEqual(client.post("/explain").status_code,403)
            self.assertIn("unavailable", client.post("/explain",headers={"x-sentinel":"local"}).json()["text"])
            self.assertNotIn("events",str(post.call_args))
            post.side_effect = None
            from unittest.mock import MagicMock
            post.return_value = MagicMock()
            reply = post.return_value.__aenter__.return_value
            reply.raise_for_status = Mock()
            reply.status_code = 200
            reply.headers = {"content-type": "application/json"}
            async def chunks():
                yield b'{"response":"sample","done":true}'
            reply.aiter_raw = chunks
            self.assertEqual(app.explain(monitor.sample(True)),"sample")

    @patch("monitor.psutil.net_if_stats",side_effect=PermissionError)
    @patch("monitor.windows_events",return_value=("Permission denied",[]))
    def test_denied(self, events, links):
        client = TestClient(app.create_app(False,path=self.path),base_url=URL)
        d = client.get("/snapshot").json()
        self.assertIsNone(d["failed"])
        self.assertIsNone(d["links"])
        self.assertEqual(client.get("/report.pdf").status_code,409)
        self.assertEqual(events.call_count,1)

    def test_history(self):
        d = monitor.sample(True, 864000)
        self.assertEqual(app.history(self.path,d),[])
        d["demo"] = False
        for _ in range(2):
            self.assertEqual(app.history(self.path,d)[0][1:],(11,1,15))
        d.update(end=864000+604800,state="Permission denied")
        self.assertEqual(app.history(self.path,d),[])

    @patch("monitor.psutil.net_if_stats",return_value={"fake":Mock(isup=False)})
    @patch("monitor.windows_events",return_value=("OK",[]))
    def test_errors(self, events, links):
        client = TestClient(app.create_app(False,path=self.path),base_url=URL)
        with patch("app.history", side_effect=sqlite3.DatabaseError("private")):
            d = client.get("/snapshot").json()
            self.assertIn("unavailable",d["storage"])
            self.assertNotIn("private",str(d))
            self.assertEqual(d["links"],[0,1])
            self.assertTrue(d["alerts"])

    @patch.dict("os.environ", {"SystemRoot":"fake"})
    @patch("monitor.subprocess.run")
    def test_channel(self, run):
        run.return_value = Mock(returncode=0, stdout=b"4625,100\r\n4740,102\r\nEND,2\r\n")
        self.assertEqual(monitor.read_channel(900),("OK",[(4625,100),(4740,102)]))
        self.assertIn("Get-WinEvent",run.call_args.args[0][-1])
        run.return_value.stdout = b"4625,100\n"*2001 + b"END,2001\n"
        state, rows = monitor.read_channel(900)
        self.assertTrue(state.startswith("Limited"))
        self.assertEqual(len(rows),2000)
        run.return_value.stdout = b"unexpected"
        self.assertIn("unavailable",monitor.read_channel(900)[0])
        run.return_value.returncode = 5
        self.assertEqual(monitor.read_channel(900)[0],"Permission denied")
        run.side_effect = monitor.subprocess.TimeoutExpired("test",10)
        self.assertIn("unavailable",monitor.read_channel(900)[0])

    def test_cross_midnight(self):
        d = monitor.sample(True,864300)
        d["demo"] = False
        days = app.history(self.path,d)
        self.assertEqual([row[-1] for row in days],[5,10])
        self.assertEqual(sum(row[1] for row in days),11)

    @patch("app.report",return_value=b"sample")
    @patch("app.explain",return_value="summary")
    def test_displayed_sample_survives_minute_boundary(self, explain, report):
        c = TestClient(app.create_app(ai=True),base_url=URL)
        with patch("app.time.time",return_value=864059):
            first = c.get("/snapshot").json()
        params = {"revision":first["revision"]}
        headers = {"x-sentinel":"local"}
        with patch("app.time.time",return_value=864060):
            second = c.get("/snapshot").json()
            self.assertNotEqual(first["revision"],second["revision"])
            self.assertEqual(c.get("/report.pdf",params=params).status_code,200)
            self.assertEqual(c.post("/explain",params=params,headers=headers).status_code,200)
            for fn in (report,explain):
                self.assertEqual(fn.call_args.args[0]["end"],864000)
        with patch("app.time.time",return_value=864120):
            self.assertEqual(c.get("/report.pdf",params=params).status_code,409)
            self.assertEqual(c.post("/explain",params=params,headers=headers).status_code,409)
        report.assert_called_once()
        explain.assert_called_once()

    def test_cross_session_report(self):
        revision = self.client.get("/snapshot").json()["revision"]
        other = TestClient(app.create_app(),base_url=URL)
        self.assertEqual(other.get("/report.pdf",params={"revision":revision}).status_code,409)

    def test_history_restart_gap(self):
        d = monitor.sample(True,864000)
        d["demo"] = False
        app.history(self.path,d)
        d2 = monitor.sample(True,864000 + 3600)
        d2["demo"] = False
        days = app.history(self.path,d2)
        self.assertEqual(sum(row[3] for row in days),30)
        self.assertEqual(sum(row[1] for row in days),22)

    @patch("monitor.psutil.net_if_stats",return_value={})
    @patch("monitor.windows_events",return_value=("OK",[]))
    def test_real_sqlite_lock_and_recovery(self, events, stats):
        from contextlib import closing
        d = monitor.sample(True,864000)
        d["demo"] = False
        app.history(self.path,d)
        c = TestClient(app.create_app(False,path=self.path),base_url=URL)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN EXCLUSIVE")
            try:
                with patch("app.time.time",return_value=864060):
                    locked = c.get("/snapshot").json()
                    self.assertIn("unavailable",locked["storage"])
                    self.assertEqual(locked["failed"],0)
            finally:
                db.rollback()
        with patch("app.time.time",return_value=864120):
            restored = c.get("/snapshot").json()
            self.assertEqual(restored["storage"], app.RETAINED)
            self.assertEqual(sum(row[1] for row in restored["days"]), 11)
            self.assertEqual(sum(row[2] for row in restored["days"]), 1)
            self.assertEqual(sum(row[3] for row in restored["days"]),17)

    def test_corruption_preserved(self):
        self.path.write_bytes(b"invalid synthetic database"*10)
        with self.assertRaises(sqlite3.DatabaseError):
            app.history(self.path,monitor.sample(True,864000))
        self.assertEqual(self.path.read_bytes(),b"invalid synthetic database"*10)

    @patch("monitor.psutil.net_if_stats", return_value={})
    @patch("monitor.windows_events", return_value=("OK", []))
    def test_missing_interfaces_are_not_healthy(self, events, stats):
        data = monitor.sample(False, 900)
        self.assertIsNone(data["links"])
        self.assertIn("unknown", data["alerts"][0])
        self.assertEqual(len(data["minutes"]),15)
        self.assertEqual(data["failed"],0)

    @patch("monitor.psutil.net_if_stats",return_value={"fixture":Mock(isup=True)})
    @patch("monitor.windows_events")
    def test_capped_history_and_recovery(self, events, stats):
        events.return_value = ("Limited to newest 2000 events",[(4625,899)]*2000)
        data = monitor.sample(False,900)
        self.assertTrue(data["partial"])
        self.assertEqual(data["failed"],2000)
        self.assertEqual(data["minutes"],[])
        self.assertEqual(app.history(self.path,data),[])
        self.assertEqual(len(data["events"]),10)
        self.assertTrue(data["alerts"])
        events.return_value = ("OK",[(4740,901)])
        current = monitor.sample(False,960)
        self.assertFalse(current["partial"])
        self.assertEqual(app.history(self.path,current),[(0,0,1,15)])

    @patch.dict("os.environ", {"SystemRoot":"fake"})
    @patch("monitor.subprocess.run")
    def test_out_of_window_channel_data_rejected(self, run):
        for stamp in (99,1000):
            run.return_value = Mock(returncode=0,stdout=f"4625,{stamp}\nEND,1\n".encode())
            self.assertEqual(monitor.read_channel(1000),("Security log unavailable",[]))
        run.return_value = Mock(returncode=0,stdout=b"4625,100\n4740,999\nEND,2\n")
        self.assertEqual(monitor.read_channel(1000)[0],"OK")
