"""Run with python -I -S qa/test_pins.py. No real installer required."""
import hashlib
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

check = runpy.run_path(str(Path(__file__).with_name("check_pins.py")))["check"]


class RepairPinTests(unittest.TestCase):
    def test_matching_and_invalid_declarations(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            archive = folder / "fixture.zip"
            with ZipFile(archive, "w") as bundle:
                bundle.writestr("SentinelAI-Preview.exe", b"test")
            binary = hashlib.sha256(b"test").hexdigest()
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            (folder / "rc1.html").write_text(f'zip: "{digest}",\nexe: "{binary}"')
            (folder / "verify-rc1.ps1").write_text(
                f"$expected = '{digest}'\n$expected = '{binary}'")
            repair = folder / "check_repair.py"
            valid = f'PIN = "{binary}"\n'
            repair.write_text(valid + "raise RuntimeError('must never run')")
            check(archive, digest, folder)
            for case in ["", f'PIN = "{digest}"', valid * 2, valid + "del PIN",
                         valid + "PIN += 'x'", "PIN = get_digest()"]:
                with self.subTest(case=case):
                    repair.write_text(case)
                    with self.assertRaisesRegex(ValueError, "Repair checker"):
                        check(archive, digest, folder)


if __name__ == "__main__":
    unittest.main()
