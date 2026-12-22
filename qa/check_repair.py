"""Read-only RC1 payload comparison in a disposable Windows test account."""
import argparse
import hashlib
import os
import sqlite3
import stat
import time
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

EXE = "SentinelAI.exe"
GENERATED = {"unins000.dat", "unins000.exe"}
# Installer from Actions run 39, artifact 17341752094.
PIN = "fc4d4d088a9c36521a4744151bcfcf5c95b9d3d9b3a76b32dafcd2c5686f76b8"


def require(condition):
    if not condition:
        raise ValueError("Unexpected test state")


def regular(path):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode))
    require(not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))


def digest(path):
    regular(path)
    require(path.is_file() and path.stat().st_size > 0)
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def payload(root):
    regular(root)
    require(root.is_dir())
    for name in GENERATED:
        digest(root / name)
    files = {}

    def visit(folder):
        for item in folder.iterdir():
            regular(item)
            name = item.relative_to(root).as_posix()
            if item.is_dir():
                require(name.casefold() != EXE.casefold())
                files[name + "/"] = None
                visit(item)
            elif name not in GENERATED:
                require(item.is_file())
                with item.open("rb") as stream:
                    files[name] = hashlib.file_digest(stream, "sha256").hexdigest()

    visit(root)
    require(any(name.startswith("_internal/") and value is not None
                for name, value in files.items()))
    return files


def check_baseline(before):
    require(EXE in before and before[EXE] != hashlib.sha256(b"").hexdigest())


def check_missing(before, missing):
    check_baseline(before)
    require(missing == {k: v for k, v in before.items() if k != EXE})


def compare(before, missing, after):
    check_missing(before, missing)
    require(after == before)


def simulate():
    # Separate dummy trees only. Never change a real installation.
    with TemporaryDirectory() as tmp:
        def fixture(stage, present):
            root = Path(tmp) / stage
            (root / "_internal").mkdir(parents=True)
            (root / "_internal" / "sample").write_bytes(b"fixture")
            for name in GENERATED:
                (root / name).write_text(stage)
            if present:
                (root / EXE).write_bytes(b"synthetic")
            return payload(root)

        first = fixture("before", True)
        absent = fixture("missing", False)
        last = fixture("after", True)
        compare(first, absent, last)
        for middle, final in [(first, last), ({}, last), (absent, absent),
                              ({**absent, "extra/": None}, last),
                              (absent, {**last, "extra/": None}),
                              (absent, {**last, EXE: "changed"}),
                              (absent, {**last, "_internal/sample": "changed"}),
                              (absent, {**last, "extra": "unexpected"})]:
            try:
                compare(first, middle, final)
            except ValueError:
                continue
            raise AssertionError("Accepted an invalid sequence")
        root = Path(tmp) / "missing"
        (root / EXE).mkdir()
        try:
            payload(root)
        except ValueError:
            pass
        else:
            raise AssertionError("Directory mistaken for missing executable")
        try:
            check_baseline({**first, EXE: hashlib.sha256(b"").hexdigest()})
        except ValueError:
            pass
        else:
            raise AssertionError("Empty baseline accepted")
    print("Simulation only. One valid and ten invalid cases passed.")


def fixture_bytes():
    # Only the generated in-memory database is ever opened by SQLite.
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE totals (minute INTEGER PRIMARY KEY, failed INTEGER, locked INTEGER)")
        rows = [(1704067200 + 60 * i, i, i % 2) for i in range(15)]
        db.executemany("INSERT INTO totals VALUES (?, ?, ?)", rows)
        db.commit()
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
        require(db.execute("SELECT * FROM totals ORDER BY minute").fetchall() == rows)
        return db.serialize()


def check_history(folder, expected):
    regular(folder)
    require(folder.is_dir())
    path = folder / "history.sqlite"
    # Reject sidecars and unexpected files before reading any bytes.
    require(list(folder.iterdir()) == [path])
    regular(path)
    require(path.is_file() and path.stat().st_size == len(expected))
    with path.open("rb") as stream:
        require(stream.read(len(expected) + 1) == expected)


def require_absent(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return
    raise ValueError("Path already exists")


def stage_history(folder, staging):
    # The tester copies the fixture manually. Never write into an app profile.
    require_absent(folder)
    expected = fixture_bytes()
    sample = staging / "SentinelAI"
    sample.mkdir()
    with (sample / "history.sqlite").open("xb") as stream:
        stream.write(expected)
    print("Copy only the SentinelAI folder from this temporary location into "
          "%LOCALAPPDATA%. Stop if the destination exists. Keep this path private.")
    print(staging)
    input("Press Enter after copying. ")
    check_history(folder, expected)
    return expected


def observe(installer, with_history=False):
    require(os.name == "nt")
    local = Path(os.environ["LOCALAPPDATA"])
    require(local.is_absolute())
    root = local / "Programs" / "SentinelAI"
    regular(local)
    regular(root.parent)
    require(digest(installer) == PIN)
    before = payload(root)
    check_baseline(before)
    checkpoints(installer, root, before, local / "SentinelAI", with_history)


def checkpoints(installer, root, before, folder, with_history):
    if with_history:
        with TemporaryDirectory() as tmp:
            expected = stage_history(folder, Path(tmp))
    input("Baseline captured. Press Enter only at the missing-file checkpoint. ")
    missing = payload(root)
    require(EXE not in missing)
    check_missing(before, missing)
    if with_history:
        check_history(folder, expected)
    require(digest(installer) == PIN)
    input("Only the executable is missing. Press Enter after reinstall finishes. ")
    require(digest(installer) == PIN)
    compare(before, missing, payload(root))
    if with_history:
        check_history(folder, expected)
        print("Payload restored and synthetic history unchanged at repair checkpoints.")
        input("Keep Sentinel closed and uninstall. Press Enter after uninstall finishes. ")
        # Inno Setup may finish cleanup in a child process. Never remove leftovers.
        for _ in range(60):
            try:
                root.lstat()
            except FileNotFoundError:
                break
            time.sleep(0.5)
        require_absent(root)
        check_history(folder, expected)
        print("Executable absent and synthetic history unchanged. Install folder removed. Check shortcuts and Installed apps separately.")
        return
    print("Payload restored. Launch, data preservation and release approval remain separate.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--simulate", action="store_true")
    mode.add_argument("--installer", type=Path)
    parser.add_argument("--with-history", action="store_true")
    args = parser.parse_args()
    if args.with_history and not args.installer:
        parser.error("--with-history requires --installer")
    try:
        if args.simulate:
            simulate()
        else:
            observe(args.installer, args.with_history)
    except (EOFError, OSError, ValueError, KeyError, sqlite3.Error, AttributeError):
        raise SystemExit("STOP. Incomplete or mismatched evidence. No repair verdict.") from None
