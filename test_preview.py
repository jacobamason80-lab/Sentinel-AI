from pathlib import Path
import tempfile
import unittest
from verify_preview import BASELINE, upgrade_evidence, digest, evidence, seed, verify_history, verify_install


class PreviewChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_preserve_history(self):
        path = self.root / "fixture/history.sqlite"
        seed(path)
        expected = digest(path)
        with self.assertRaises(FileExistsError):
            seed(path)
        verify_history(path,expected)
        path.write_bytes(b"corrupted synthetic fixture")
        with self.assertRaises(ValueError):
            verify_history(path,expected)

    def test_history_with_unchanged_totals_but_wrong_minutes(self):
        import sqlite3
        from contextlib import closing
        path = self.root / "history.sqlite"
        seed(path)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("UPDATE totals SET minute=minute-3600 WHERE minute=(SELECT min(minute) FROM totals)")
        expected = digest(path)
        with self.assertRaises(ValueError):
            verify_history(path, expected)
        self.assertEqual(digest(path), expected)

    def test_upgrade_across_utc_midnight(self):
        from unittest.mock import patch
        from monitor import sample
        path = self.root / "history.sqlite"
        with patch("verify_preview.sample", side_effect=lambda demo, now=864000: sample(demo, now)):
            seed(path)
        before = digest(path)
        verify_history(path, before)
        self.assertEqual(digest(path), before)
        self.assertEqual(list(self.root.iterdir()), [path])

    def test_payload(self):
        source, target = self.root/"build",self.root/"app"
        for directory in (source,target):
            (directory/"ui").mkdir(parents=True)
            (directory/"SentinelAI.exe").write_bytes(b"fixture")
            (directory/"ui/app.js").write_bytes(b"fixture")
        for name in ("unins000.exe", "unins000.dat"):
            (target/name).write_bytes(b"fixture")
        self.assertEqual(verify_install(source,target),2)
        (target/"ui/app.js").write_bytes(b"stale")
        with self.assertRaises(ValueError):
            verify_install(source,target)
        (target/"ui/app.js").unlink()
        with self.assertRaises(ValueError):
            verify_install(source,target)

    def test_extra_payload_after_upgrade(self):
        build, installed = self.root/"build", self.root/"app"
        for folder in (build, installed):
            (folder/"ui").mkdir(parents=True)
            (folder/"SentinelAI.exe").write_bytes(b"fixture")
        for name in ("unins000.exe", "unins000.dat"):
            (installed/name).write_bytes(b"Inno fixture")
        self.assertEqual(verify_install(build, installed), 1)
        for name in ("old.dll", "ui/old.js", "ui/unins000.exe", "unins001.exe"):
            with self.subTest(name=name):
                extra = installed/name
                extra.write_bytes(b"stale")
                with self.assertRaisesRegex(ValueError, "Unexpected installed file"):
                    verify_install(build, installed)
                self.assertEqual(extra.read_bytes(), b"stale")
                extra.unlink()

    def test_incomplete_uninstaller(self):
        build, installed = self.root/"build", self.root/"app"
        for folder in (build, installed):
            folder.mkdir()
            (folder/"SentinelAI.exe").write_bytes(b"fixture")
        for name in ("unins000.exe", "unins000.dat"):
            other = "unins000.dat" if name.endswith(".exe") else "unins000.exe"
            (installed/other).write_bytes(b"fixture")
            for state in ("missing", "empty"):
                with self.subTest(name=name, state=state):
                    if state == "empty":
                        (installed/name).touch()
                    with self.assertRaisesRegex(ValueError, "uninstaller"):
                        verify_install(build, installed)
            (installed/name).unlink()
            (installed/other).unlink()

    def test_upgrade_record(self):
        old = self.root / "old.exe"
        new = self.root / "new.exe"
        old.write_bytes(b"synthetic baseline")
        new.write_bytes(b"synthetic candidate")
        prior = digest(old)
        def record(revision="b" * 40):
            return upgrade_evidence(new, digest(new), revision, "42", old, prior)
        self.assertEqual(record()["baseline_sha256"], prior)
        self.assertEqual(record()["baseline_source"], BASELINE)
        with self.assertRaises(ValueError):
            record(BASELINE)
        old.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            record()
        new.write_bytes(b"synthetic baseline")
        old.write_bytes(new.read_bytes())
        with self.assertRaises(ValueError):
            record()

    def test_evidence(self):
        path = self.root/"fixture.exe"
        path.write_bytes(b"synthetic")
        expected = digest(path)
        self.assertEqual(evidence(path,expected,"a"*40,"1")["sha256"],expected)
        with self.assertRaises(ValueError):
            evidence(path,expected,"main","1")
        path.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            evidence(path,expected,"a"*40,"1")

    def test_performance_binding(self):
        import json
        from verify_preview import performance_hashes
        def verify():
            return performance_hashes(self.root, "a"*40, "123", "b"*64)
        data = dict(source="a"*40, run_id="123", sha256="b"*64,
                    elapsed_seconds=1.25, server_cpu_seconds=0,
                    initial_rss_bytes=100, sampled_max_rss_bytes=130, final_rss_bytes=120,
                    snapshot=dict(requests=100, p95_ms=2, max_ms=3),
                    report=dict(requests=5, p95_ms=5, max_ms=5))
        clean = self.root/"performance-clean.json"
        upgrade = self.root/"performance-upgrade.json"
        clean.write_text(json.dumps(dict(data, phase="clean")))
        with self.assertRaises(FileNotFoundError):
            verify()
        data["phase"] = "upgrade"
        for change in (dict(events=["synthetic"]), dict(server_cpu_seconds=-1),
                       dict(server_cpu_seconds=float("nan")), dict(elapsed_seconds=True),
                       dict(initial_rss_bytes=0), dict(final_rss_bytes=131),
                       dict(sampled_max_rss_bytes=99), dict(initial_rss_bytes=1.5),
                       dict(snapshot=dict(data["snapshot"], account="fixture")),
                       dict(report=dict(data["report"], requests=5.0)), dict(phase="clean"), dict(run_id="124"), dict(source="c"*40),
                       dict(sha256="d"*64), dict(report=dict(requests=4,p95_ms=2,max_ms=3)),
                       dict(snapshot=dict(requests=100,p95_ms=3,max_ms=1)),
                       dict(report=dict(requests=5,p95_ms=1,max_ms=float("inf")))):
            with self.subTest(change=change):
                upgrade.write_text(json.dumps(data | change))
                with self.assertRaises(ValueError):
                    verify()
        for raw in (json.dumps({k:v for k,v in data.items() if k != "elapsed_seconds"}),
                    '{"phase":"clean",' + json.dumps(data)[1:], '[]'):
            upgrade.write_text(raw)
            with self.assertRaises(ValueError):
                verify()
        upgrade.write_text(json.dumps(data))
        self.assertEqual(verify(), {p.name:digest(p) for p in (clean, upgrade)})
