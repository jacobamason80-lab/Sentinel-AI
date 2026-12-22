"""Isolated repair checkpoints using only generated files and simulated prompts."""
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import runpy
import shutil
import stat
from types import SimpleNamespace
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

qa = runpy.run_path(str(Path(__file__).with_name("check_repair.py")))


class HistoryTests(unittest.TestCase):
    def test_reparse_attributes(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            history = folder / "history.sqlite"
            history.write_bytes(b"fixture")
            original = Path.lstat
            for target in (folder, history):
                def marked(path):
                    info = original(path)
                    if path == target:
                        return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=(
                            stat.FILE_ATTRIBUTE_REPARSE_POINT | stat.FILE_ATTRIBUTE_HIDDEN))
                    return info

                with self.subTest(target=target.name), patch.object(Path, "lstat", marked), \
                        patch.object(Path, "open", side_effect=AssertionError("Unexpected read")):
                    with self.assertRaises(ValueError):
                        qa["check_history"](folder, b"fixture")

    def run_sequence(self, damage=None):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()) as output:
            base = Path(tmp)
            folder = base / "SentinelAI"
            history = folder / "history.sqlite"
            root = base / "installed"
            (root / "_internal").mkdir(parents=True)
            (root / "_internal" / "file").write_bytes(b"data")
            for name in qa["GENERATED"]:
                (root / name).write_bytes(b"generated")
            exe = root / qa["EXE"]
            exe.write_bytes(b"app")
            installer = base / "fixture"
            installer.write_bytes(b"dummy")
            steps = iter(["copy", "move", "restore", "remove"])

            def respond(prompt):
                step = next(steps)
                # Persistent damage could otherwise be caught one prompt too late.
                previous = {"move": "copy", "restore": "move", "remove": "restore"}
                if step in previous and damage == previous[step]:
                    self.fail("Advanced after history changed at " + damage)
                if damage == "sidecar" and step == "remove":
                    self.fail("Uninstall requested with a history sidecar present")
                if damage == "swap-move" and step == "restore":
                    self.fail("Reinstall requested after installer changed")
                if damage == "swap-restore" and step == "remove":
                    self.fail("Uninstall requested after installer changed")
                if damage == "swap-" + step:
                    # Same size, one changed bit in the synthetic installer.
                    installer.write_bytes(b"dummx")
                if step == "copy":
                    staging = Path(output.getvalue().splitlines()[-1])
                    shutil.copytree(staging / "SentinelAI", folder)
                elif step == "move":
                    exe.unlink()
                elif step == "restore":
                    exe.write_bytes(b"app")
                elif damage == "partial removal":
                    exe.unlink()
                elif damage not in ("late cleanup", "late loss", "timeout"):
                    shutil.rmtree(root)
                if damage == step:
                    data = history.read_bytes()
                    history.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
                if step == "restore" and damage == "sidecar":
                    (folder / "history.sqlite-wal").touch()
                if step == "remove" and damage == "lost":
                    history.unlink()

            # Simulate the Inno cleanup process without sleeping or touching a real install.
            ticks = []

            def advance(seconds):
                self.assertEqual(seconds, 0.5)
                ticks.append(seconds)
                self.assertLessEqual(len(ticks), 60)
                if damage in ("late cleanup", "late loss") and len(ticks) == 60:
                    if damage == "late loss":
                        history.unlink()
                    shutil.rmtree(root)

            run = qa["checkpoints"]
            with patch("time.sleep", side_effect=advance), patch.dict(run.__globals__, PIN=hashlib.sha256(b"dummy").hexdigest()), \
                    patch("builtins.input", side_effect=respond):
                try:
                    run(installer, root, qa["payload"](root), folder, True)
                finally:
                    if damage in ("late cleanup", "late loss", "timeout"):
                        self.assertEqual(sum(ticks), 30)
                        self.assertEqual(root.exists(), damage == "timeout")
                    elif damage is None:
                        self.assertFalse(ticks)
            self.assertIsNone(next(steps, None))
            self.assertIn("Executable absent", output.getvalue())

    def test_intact(self):
        self.run_sequence()

    def test_delayed_cleanup(self):
        self.run_sequence("late cleanup")
        for case in ("late loss", "timeout"):
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.run_sequence(case)

    def test_rejections(self):
        for case in ["copy", "move", "restore", "remove", "lost", "sidecar", "partial removal"]:
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.run_sequence(case)

    def test_installer_substitution(self):
        for stage in ("move", "restore"):
            with self.subTest(stage=stage), self.assertRaises(ValueError):
                self.run_sequence("swap-" + stage)

    def test_existing_profile(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            folder = base / "profile"
            folder.mkdir()
            original = folder / "history.sqlite"
            original.write_bytes(b"keep")
            with self.assertRaises(ValueError):
                qa["stage_history"](folder, base)
            self.assertEqual(original.read_bytes(), b"keep")
            self.assertFalse((base / "SentinelAI").exists())


if __name__ == "__main__":
    unittest.main()
