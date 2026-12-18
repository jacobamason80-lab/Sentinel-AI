"""Cross-check offline RC1 guides against an independently verified Actions ZIP."""
import argparse
import hashlib
from pathlib import Path
import re
from zipfile import ZipFile


def check(archive, digest, folder):
    with archive.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != digest.removeprefix("sha256:").lower():
            raise ValueError("Actions digest mismatch")
        stream.seek(0)
        with ZipFile(stream) as bundle:
            with bundle.open("SentinelAI-Preview.exe") as installer:
                binary = hashlib.file_digest(installer, "sha256").hexdigest()
    html = (folder / "rc1.html").read_text(encoding="utf-8")
    shell = (folder / "verify-rc1.ps1").read_text(encoding="utf-8")
    expected = [actual, binary]
    if re.findall(r"(?m)^\s*(zip|exe): \"([a-f0-9]{64})\"", html) != [("zip", actual), ("exe", binary)]:
        raise ValueError("Worksheet pins differ from run 33")
    if re.findall(r"(?m)^\s*\$expected = '([a-f0-9]{64})'", shell) != expected:
        raise ValueError("PowerShell pins differ from run 33")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("digest", help="Independent SHA-256 from Actions artifact 17140172943")
    args = parser.parse_args()
    check(args.archive, args.digest, Path(__file__).resolve().parent)
    print("Both offline guides match the supplied archive and installer hashes.")
