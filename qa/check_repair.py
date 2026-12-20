"""Read-only RC1 payload comparison in a disposable Windows test account."""
import argparse
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory

EXE = "SentinelAI.exe"
GENERATED = {"unins000.dat", "unins000.exe"}
# Installer from Actions run 33, artifact 17140172943.
PIN = "c90672693fb93af09168a5ed949d02f26061cb7fad1fadfa8622962b681b248d"


def require(condition):
    if not condition:
        raise ValueError("Unexpected test state")


def regular(path):
    require(not path.is_symlink() and not path.is_junction())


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


def observe(installer):
    require(os.name == "nt")
    local = Path(os.environ["LOCALAPPDATA"])
    require(local.is_absolute())
    root = local / "Programs" / "SentinelAI"
    regular(local)
    regular(root.parent)
    require(digest(installer) == PIN)
    before = payload(root)
    check_baseline(before)
    input("Baseline captured. Press Enter only at the missing-file checkpoint. ")
    missing = payload(root)
    require(EXE not in missing)
    check_missing(before, missing)
    require(digest(installer) == PIN)
    input("Only the executable is missing. Press Enter after reinstall finishes. ")
    require(digest(installer) == PIN)
    compare(before, missing, payload(root))
    print("Payload restored. Launch, data preservation and release approval remain separate.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--simulate", action="store_true")
    mode.add_argument("--installer", type=Path)
    args = parser.parse_args()
    try:
        if args.simulate:
            simulate()
        else:
            observe(args.installer)
    except (EOFError, OSError, ValueError, KeyError):
        raise SystemExit("STOP. Incomplete or mismatched evidence. No repair verdict.") from None
