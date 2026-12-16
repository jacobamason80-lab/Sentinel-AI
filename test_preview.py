from pathlib import Path
import tempfile
import unittest
from verify_preview import digest, evidence, seed, verify_history, verify_install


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

    def test_payload(self):
        source, target = self.root/"build",self.root/"app"
        for directory in (source,target):
            (directory/"ui").mkdir(parents=True)
            (directory/"SentinelAI.exe").write_bytes(b"fixture")
            (directory/"ui/app.js").write_bytes(b"fixture")
        self.assertEqual(verify_install(source,target),2)
        (target/"ui/app.js").write_bytes(b"stale")
        with self.assertRaises(ValueError):
            verify_install(source,target)
        (target/"ui/app.js").unlink()
        with self.assertRaises(ValueError):
            verify_install(source,target)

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
