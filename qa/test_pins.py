"""Run with python -I -S qa/test_pins.py. No real installer required."""
import hashlib
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

check = runpy.run_path(str(Path(__file__).with_name("check_pins.py")))["check"]


class InstallerPinTests(unittest.TestCase):
    def test_matching_and_invalid_declarations(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            archive = folder / "fixture.zip"
            with ZipFile(archive, "w") as bundle:
                bundle.writestr("SentinelAI-Preview.exe", b"test")
                for name in ("checks.json", "performance-clean.json", "performance-upgrade.json"):
                    bundle.writestr(name, "{}")
            binary = hashlib.sha256(b"test").hexdigest()
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            (folder / "rc1.html").write_text(f'zip: "{digest}",\nexe: "{binary}"')
            (folder / "verify-rc1.ps1").write_text(
                f"$expected = '{digest}'\n$expected = '{binary}'")
            repair = folder / "check_repair.py"
            valid = f'PIN = "{binary}"\n'
            preflight = folder / "preflight.py"
            preflight.write_text(valid + "raise RuntimeError('must never run')")
            repair.write_text(valid + "raise RuntimeError('must never run')")
            check(archive, digest, folder)
            for target, label in [(repair, "Repair checker"), (preflight, "Preflight checker")]:
                original = target.read_text()
                for case in ["", f'PIN = "{digest}"', valid * 2, valid + "del PIN",
                         valid + "PIN += 'x'", "PIN = get_digest()"]:
                    with self.subTest(target=label, case=case):
                        target.write_text(case)
                        with self.assertRaisesRegex(ValueError, label):
                            check(archive, digest, folder)
                target.write_text(original)

    def test_ambiguous_or_missing_members(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            archive = folder / "fixture.zip"
            for extra in ("sentinelai-preview.exe", "unexpected.txt", None):
                with self.subTest(extra=extra):
                    with ZipFile(archive, "w") as bundle:
                        bundle.writestr("SentinelAI-Preview.exe", b"test")
                        bundle.writestr("checks.json", "{}")
                        bundle.writestr("performance-clean.json", "{}")
                        if extra:
                            bundle.writestr("performance-upgrade.json", "{}")
                            bundle.writestr(extra, b"test")
                    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
                    with self.assertRaisesRegex(ValueError, "archive contents"):
                        check(archive, digest, folder)


if __name__ == "__main__":
    unittest.main()
