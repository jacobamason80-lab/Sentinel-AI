import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from check_archive import INSTALLER, REPORTS, verify_archive
from verify_preview import digest, upgrade_evidence


class ArchiveChecks(unittest.TestCase):
    def test_offline_import(self):
        import subprocess
        import sys

        # Use an isolated interpreter without site packages or the app tree.
        with TemporaryDirectory() as tmp:
            for name in ("check_archive.py", "verify_preview.py"):
                (Path(tmp) / name).write_bytes(Path(__file__).with_name(name).read_bytes())
            result = subprocess.run(
                [sys.executable, "-E", "-S", "check_archive.py", "--help"],
                cwd=tmp, capture_output=True, timeout=15,
            )
            self.assertEqual(result.returncode, 0)
            self.assertIn(b"--digest", result.stdout)

    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.path = root / "fixture.zip"
        old, new = root / "old.exe", root / INSTALLER
        old.write_bytes(b"baseline fixture")
        new.write_bytes(b"candidate fixture")
        self.record = upgrade_evidence(new, digest(new), "a"*40, "42", old, digest(old))
        self.files = {INSTALLER: new.read_bytes()}
        hashes = self.record["performance_sha256"] = {}
        for phase, name in zip(("clean", "upgrade"), REPORTS):
            data = dict(source="a"*40, run_id="42", phase=phase, sha256=digest(new),
                        elapsed_seconds=1, server_cpu_seconds=0,
                        initial_rss_bytes=10, sampled_max_rss_bytes=20, final_rss_bytes=15,
                        snapshot=dict(requests=100, p95_ms=2, max_ms=3),
                        report=dict(requests=5, p95_ms=5, max_ms=5))
            self.files[name] = json.dumps(data).encode()
            hashes[name] = hashlib.sha256(self.files[name]).hexdigest()

    def check(self, revision="a"*40, run="42", fingerprint=None, **changes):
        files = self.files | {"checks.json": json.dumps(self.record).encode()} | changes
        with ZipFile(self.path, "w") as archive:
            for name, value in files.items():
                if value is not None:
                    archive.writestr(name, value)
        return verify_archive(self.path, revision, run, fingerprint or "sha256:"+digest(self.path))

    def test_matching_archive(self):
        self.assertEqual(self.check(), self.record["sha256"])

    def test_independent_metadata(self):
        for change in (dict(run="43"), dict(revision="c"*40), dict(fingerprint="b"*64)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(**change)

    def test_altered_payload(self):
        for name, value in ((INSTALLER, b"changed"), (REPORTS[0], None),
                            (REPORTS[1], self.files[REPORTS[1]] + b" "),
                            ("../extra", b"fixture"), ("checks.json", b'{"a":1,"a":2}')):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.check(**{name: value})

    def test_incomplete_or_contradictory_preview_record(self):
        for field in self.record:
            incomplete = self.record.copy()
            del incomplete[field]
            with self.subTest(missing=field), self.assertRaises(ValueError):
                self.check(**{"checks.json": json.dumps(incomplete).encode()})
        for field, value in (
            ("baseline_sha256", self.record["sha256"]),
            ("baseline_sha256", "unknown"), ("baseline_sha256", None),
            ("checked_utc", "2026-02-30T12:00:00Z"),
            ("checked_utc", "2026-12-14T12:00:00"), ("checked_utc", 1),
            ("size_bytes", float(self.record["size_bytes"])),
            ("upgrade", "failed"), ("coverage", "skipped"),
            ("limitations", "release approved"), ("signed_off", True),
        ):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                self.check(**{"checks.json": json.dumps(self.record | {field: value}).encode()})
