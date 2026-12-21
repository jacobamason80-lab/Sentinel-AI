"""Cross-check offline RC1 guides against an independently verified Actions ZIP."""
import argparse
import ast
import hashlib
from pathlib import Path
import re
from zipfile import ZipFile


def check_literal(path, binary, label):
    # Inspect the declared digest without executing the checker.
    tree = ast.parse(path.read_text(encoding="utf-8"))
    assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "PIN" for t in node.targets)]
    writes = [n for n in ast.walk(tree) if isinstance(n, ast.Name)
              and n.id == "PIN" and isinstance(n.ctx, (ast.Store, ast.Del))]
    if (len(writes) != 1 or len(assignments) != 1
            or not isinstance(assignments[0].value, ast.Constant)
            or assignments[0].value.value != binary):
        raise ValueError(f"{label} pin differs from run 39")


def check(archive, digest, folder):
    with archive.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != digest.removeprefix("sha256:").lower():
            raise ValueError("Actions digest mismatch")
        stream.seek(0)
        with ZipFile(stream) as bundle:
            names = bundle.namelist()
            expected_names = {"SentinelAI-Preview.exe", "checks.json",
                              "performance-clean.json", "performance-upgrade.json"}
            if len(names) != len(expected_names) or set(names) != expected_names:
                raise ValueError("Unexpected run 39 archive contents")
            with bundle.open("SentinelAI-Preview.exe") as installer:
                binary = hashlib.file_digest(installer, "sha256").hexdigest()
    html = (folder / "rc1.html").read_text(encoding="utf-8")
    shell = (folder / "verify-rc1.ps1").read_text(encoding="utf-8")
    check_literal(folder / "check_repair.py", binary, "Repair checker")
    check_literal(folder / "preflight.py", binary, "Preflight checker")
    expected = [actual, binary]
    if re.findall(r"(?m)^\s*(zip|exe): \"([a-f0-9]{64})\"", html) != [("zip", actual), ("exe", binary)]:
        raise ValueError("Worksheet pins differ from run 39")
    if re.findall(r"(?m)^\s*\$expected = '([a-f0-9]{64})'", shell) != expected:
        raise ValueError("PowerShell pins differ from run 39")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("digest", help="Independent SHA-256 from Actions artifact 17341752094")
    args = parser.parse_args()
    check(args.archive, args.digest, Path(__file__).resolve().parent)
    print("Both offline guides and both Python checkers match the supplied archive and installer hashes.")
