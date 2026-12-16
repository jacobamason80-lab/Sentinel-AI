from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import app
import monitor


class HistoryRecovery(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(folder) / "fixture.sqlite"
        self.data = monitor.sample(True, 90000)
        self.data["demo"] = False
        self.data["links"] = None  # No system adapter reads in synthetic live mode.

    def execute(self, sql, params=()):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(sql, params)

    def assert_preserved(self):
        original = self.path.read_bytes()
        with self.assertRaises(sqlite3.DatabaseError):
            app.history(self.path, self.data, include_hours=True)
        self.assertEqual(self.path.read_bytes(), original)

    def test_bad_values_before_overlap_or_retention(self):
        app.history(self.path, self.data)
        for value in ("invalid", None, -1, 0.5, 2001, b"bad"):
            with self.subTest(value=value):
                self.execute("UPDATE totals SET failed=? WHERE minute=89940", (value,))
                self.assert_preserved()
        self.execute("UPDATE totals SET failed=0")
        self.execute("INSERT INTO totals VALUES(1,0,0)")
        self.assert_preserved()

    def test_other_database(self):
        self.execute("CREATE TABLE unrelated (content TEXT)")
        self.assert_preserved()

    def test_wrong_key(self):
        self.execute("CREATE TABLE totals (minute INTEGER, failed INTEGER, locked INTEGER)")
        self.assert_preserved()

    def test_implicit_replace_constraint(self):
        # SQLite hides the automatic unique index from the ordinary object list.
        self.execute("CREATE TABLE totals (minute INTEGER PRIMARY KEY, "
                     "failed INTEGER UNIQUE ON CONFLICT REPLACE, locked INTEGER)")
        self.execute("INSERT INTO totals VALUES(86400,0,1)")
        self.assert_preserved()

    def test_lookalike_databases_survive_retention(self):
        self.data = dict(monitor.sample(True, 900000), demo=False)
        for clause in ("AUTOINCREMENT", "REFERENCES totals(minute)",
                       "CHECK(minute >= 0)", "COLLATE NOCASE"):
            with self.subTest(clause=clause):
                self.path = self.path.with_name(clause.split()[0] + ".sqlite")
                self.execute(f"CREATE TABLE totals (minute INTEGER PRIMARY KEY {clause}, "
                             "failed INTEGER, locked INTEGER)")
                self.execute("INSERT INTO totals VALUES(60,1,1)")
                self.assert_preserved()

    def test_orphan_sequence_is_not_a_new_database(self):
        self.execute("CREATE TABLE other (id INTEGER PRIMARY KEY AUTOINCREMENT)")
        self.execute("DROP TABLE other")
        self.assert_preserved()

    def test_foreign_application_id(self):
        self.execute("PRAGMA application_id=12345")
        self.assert_preserved()

    def test_original_preview_schema(self):
        self.execute("CREATE TABLE IF NOT EXISTS totals (minute INTEGER PRIMARY KEY, "
                     "failed INTEGER, locked INTEGER)")
        self.execute("INSERT INTO totals VALUES(86400,2,1)")
        self.assertEqual(app.history(self.path, self.data), [(86400,13,2,16)])

    def test_future_version(self):
        self.execute("PRAGMA user_version=2")
        self.assert_preserved()

    def test_corrupt_file(self):
        self.path.write_bytes(b"broken"*200)
        self.assert_preserved()

    def test_api_fallback_and_resume(self):
        app.history(self.path, self.data)
        self.execute("INSERT INTO totals VALUES(86400,'invalid',0)")
        original = self.path.read_bytes()
        client = TestClient(app.create_app(False, path=self.path),base_url="http://127.0.0.1:8765")
        with patch("app.sample",return_value=self.data.copy()), patch("app.time.time",return_value=90000):
            snapshot = client.get("/snapshot").json()
            self.assertIn("unavailable", snapshot["storage"])
            self.assertEqual(snapshot["hours"], [])
            self.assertEqual(snapshot["failed"], 11)
            self.assertTrue(client.get("/report.pdf").content.startswith(b"%PDF"))
            self.assertEqual(self.path.read_bytes(), original)
        self.execute("UPDATE totals SET failed=1 WHERE minute=86400")
        with patch("app.sample",return_value=dict(self.data,end=90060)), patch("app.time.time",return_value=90060):
            self.assertEqual(client.get("/snapshot").json()["days"][0][1],12)

    def test_empty_reread_after_restart(self):
        app.history(self.path, self.data)
        empty = dict(self.data, **monitor.analyze([], 90000))
        client = TestClient(app.create_app(False, ai=True, path=self.path),
                            base_url="http://127.0.0.1:8765")
        with patch("app.sample", return_value=empty), patch("app.time.time", return_value=90000):
            current = client.get("/snapshot").json()
            self.assertEqual((current["failed"], current["locked"]), (0, 0))
            self.assertEqual(current["storage"], app.RETAINED)
            self.assertIn("reread", current["state"])
            self.assertEqual(current["days"][0][1:], [11, 1, 15])
            self.assertEqual(current["hours"][-1][1:], [11, 1, 15])
            with patch("app.explain") as explain:
                self.assertEqual(client.post("/explain", headers={"x-sentinel":"local"}).status_code, 409)
                explain.assert_not_called()
        self.assertEqual(app.history(self.path, self.data)[0][1:], (11, 1, 15))

    def test_conflict_retains_pair_then_accepts_late_events(self):
        def read(failed, locked):
            data = dict(self.data, minutes=[[89940, failed, locked]])
            return app.history(self.path, data)[0][1:], data.get("storage")
        self.assertEqual(read(3, 1), ((3, 1, 1), None))
        self.assertEqual(read(4, 0), ((3, 1, 1), app.RETAINED))
        self.assertEqual(read(2, 2), ((3, 1, 1), app.RETAINED))
        self.assertEqual(read(4, 2), ((4, 2, 1), None))
        self.assertEqual(read(4, 2), ((4, 2, 1), None))

    def test_busy_database_preserves_history_and_recovers(self):
        from io import BytesIO
        app.history(self.path, self.data)
        self.execute("INSERT INTO totals VALUES(86400,2,1)")
        original = self.path.read_bytes()
        url = "http://127.0.0.1:8765"
        with TestClient(app.create_app(False, path=self.path), base_url=url) as client:
            with closing(sqlite3.connect(self.path)) as writer:
                writer.execute("BEGIN IMMEDIATE")
                with patch("app.sample",return_value=self.data.copy()), patch("app.time.time",return_value=90000):
                    blocked = client.get("/snapshot").json()
                    self.assertIn("busy",blocked["storage"])
                    self.assertEqual(blocked["days"],[])
                    self.assertEqual(blocked["failed"],11)
                    self.assertEqual(self.path.read_bytes(),original)
                writer.rollback()
            later = dict(self.data, end=90060, minutes=self.data["minutes"][1:] + [[90000,0,0]])
            later["failed"] = sum(row[1] for row in later["minutes"])
            with patch("app.time.time",return_value=90060), patch("app.sample",return_value=later):
                recovered = client.get("/snapshot").json()
                self.assertEqual(recovered["days"][0][1:],[13,2,17])
                self.assertEqual(recovered["storage"],"Rolling 7 days")
                old = client.get("/report.pdf",params={"revision":blocked["revision"]})
                new = client.get("/report.pdf",params={"revision":recovered["revision"]})
                self.assertEqual((old.status_code,new.status_code),(200,200))
                try:
                    from pypdf import PdfReader
                except ImportError:
                    self.skipTest("Install pypdf to verify history messages")
                self.assertIn(blocked["storage"], PdfReader(BytesIO(old.content)).pages[0].extract_text())
                self.assertNotIn("busy", PdfReader(BytesIO(new.content)).pages[0].extract_text())

    def test_clock_jump_preserves_history_until_correction(self):
        from io import BytesIO
        from types import SimpleNamespace

        start = 1800000000
        url = "http://127.0.0.1:8765"
        clock = SimpleNamespace(time=lambda: now, monotonic=lambda: elapsed)

        def fixture(demo):
            return dict(monitor.sample(True, now), demo=False, links=None)

        with patch("app.time", clock), patch("app.sample", fixture), \
                TestClient(app.create_app(False, ai=True, path=self.path), base_url=url) as client:
            now, elapsed = start, 0
            initial = client.get("/snapshot").json()
            self.assertIn("gap", initial)
            saved = self.path.read_bytes()
            for jump in (8 * 86400, -3600):
                now, elapsed = start + jump, elapsed + 60
                blocked = client.get("/snapshot").json()
                self.assertTrue(self.path.read_bytes() == saved, "History changed during clock jump")
                self.assertIn("clock", blocked["storage"].lower())
                self.assertEqual(blocked["hours"], [])
                self.assertNotIn("gap", blocked)
                self.assertEqual(blocked["failed"], 11)
                with patch("app.explain") as model:
                    self.assertEqual(client.post("/explain", headers={"x-sentinel":"local"}).status_code,409)
                    model.assert_not_called()
                response = client.get("/report.pdf", params={"revision":blocked["revision"]})
                self.assertEqual(response.status_code, 200)
                from test_report import PdfReader
                if PdfReader:
                    self.assertIn(blocked["storage"], PdfReader(BytesIO(response.content)).pages[0].extract_text())
            now, elapsed = start + 180, 180
            recovered = client.get("/snapshot").json()
            self.assertEqual(sum(day[3] for day in recovered["days"]), 18)
            now, elapsed = start + 8 * 86400, 8 * 86400
            normal = client.get("/snapshot").json()
            self.assertEqual(sum(day[3] for day in normal["days"]), 15)

    def test_clock_jump_only_during_sample(self):
        app.history(self.path, self.data)
        before = self.path.read_bytes()
        later = dict(monitor.sample(True, 90000 + 8 * 86400), demo=False, links=None)
        with patch("app.time.time", return_value=90000), \
                patch("app.sample", side_effect=[later, self.data.copy()]), \
                TestClient(app.create_app(False, path=self.path), base_url="http://127.0.0.1:8765") as client:
            self.assertTrue(client.get("/snapshot").json()["clock_shift"])
            self.assertTrue(self.path.read_bytes() == before)
            recovered = client.get("/snapshot").json()
            self.assertNotIn("clock_shift", recovered)
            self.assertEqual(recovered["days"][0][3], 15)

    def test_restart_behind_saved_minutes(self):
        from io import BytesIO
        from test_report import PdfReader
        app.history(self.path, self.data)
        saved = self.path.read_bytes()
        url = "http://127.0.0.1:8765"
        for end in (86400, 89940):
            with self.subTest(end=end), patch("app.time.time", return_value=end), \
                    patch("app.sample", return_value=dict(monitor.sample(True, end), demo=False, links=None)), \
                    TestClient(app.create_app(False, ai=True, path=self.path), base_url=url) as client:
                current = client.get("/snapshot").json()
                self.assertTrue(saved == self.path.read_bytes(), "Earlier restart changed history")
                self.assertIn("clock", current["storage"])
                self.assertIn("ahead", current["state"])
                self.assertEqual(current["days"], [])
                self.assertEqual(current["hours"], [])
                self.assertEqual(current["failed"], 11)
                self.assertEqual(client.get("/snapshot").json()["revision"], current["revision"])
                with patch("app.explain") as model:
                    self.assertEqual(client.post("/explain", headers={"x-sentinel":"local"}).status_code,409)
                    model.assert_not_called()
                report = client.get("/report.pdf", params={"revision":current["revision"]})
                self.assertEqual(report.status_code,200)
                if PdfReader:
                    text = PdfReader(BytesIO(report.content)).pages[0].extract_text()
                    self.assertIn(current["storage"], text)
                    self.assertNotIn("of 1,440", text)
        with patch("app.time.time", return_value=90000), patch("app.sample",return_value=self.data.copy()), \
                TestClient(app.create_app(False, path=self.path),base_url=url) as client:
            self.assertEqual(client.get("/snapshot").json()["days"][0][1:], [11,1,15])

    def test_denied_restart_recovers_next_minute(self):
        app.history(self.path, self.data)
        before = self.path.read_bytes()
        denied = dict(end=89940, demo=False, links=None, failed=None, locked=None,
                      minutes=[], events=[], partial=False, state="Permission denied", alerts=[])
        with patch("app.sample", side_effect=[denied, self.data.copy()]), \
                TestClient(app.create_app(False, path=self.path),base_url="http://127.0.0.1:8765") as client:
            with patch("app.time.time",return_value=89940):
                blocked = client.get("/snapshot").json()
                self.assertIn("Permission denied", blocked["state"])
                self.assertIn("ahead", blocked["state"])
                self.assertIsNone(blocked["failed"])
                self.assertEqual(client.get("/report.pdf").status_code, 409)
                self.assertTrue(before == self.path.read_bytes())
            with patch("app.time.time",return_value=90000):
                recovered = client.get("/snapshot").json()
                self.assertEqual(recovered["state"], "OK")
                self.assertEqual(recovered["days"][0][1:], [11,1,15])

    def test_unfinished_input_not_saved(self):
        self.data["minutes"].extend([[90000, 99, 1], [90060, 99, 1]])
        app.history(self.path, self.data)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT MAX(minute), COUNT(*) FROM totals").fetchone(),
                             (89940, 15))
