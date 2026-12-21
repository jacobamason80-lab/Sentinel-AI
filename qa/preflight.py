"""Read-only pre-install checks for the disposable run 39 Windows repair lab."""
import argparse
import hashlib
import os
from pathlib import Path
from stat import FILE_ATTRIBUTE_REPARSE_POINT, S_ISDIR, S_ISREG
from tempfile import TemporaryDirectory
from unittest.mock import patch

PIN = "fc4d4d088a9c36521a4744151bcfcf5c95b9d3d9b3a76b32dafcd2c5686f76b8"


def require(ok):
    if not ok:
        raise ValueError("Unsafe or unexpected lab state")


def plain(info):
    return not getattr(info, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT


def inspect_lab(local, installer, expected):
    require(local.is_absolute() and installer.is_absolute())
    for path in (local, installer):
        for parent in reversed(path.parents):
            info = parent.lstat()
            require(plain(info) and S_ISDIR(info.st_mode))
    info = local.lstat()
    require(plain(info) and S_ISDIR(info.st_mode))
    programs = local / "Programs"
    try:
        info = programs.lstat()
    except FileNotFoundError:
        pass
    else:
        require(plain(info) and S_ISDIR(info.st_mode))
    for folder in (local / "SentinelAI", programs / "SentinelAI"):
        try:
            folder.lstat()
        except FileNotFoundError:
            continue
        raise ValueError("Existing profile or installation")
    info = installer.lstat()
    require(plain(info) and S_ISREG(info.st_mode) and 0 < info.st_size <= 32 * 1024**2)
    with installer.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == expected)


def simulate():
    with TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        setup = base / "fixture"
        setup.write_bytes(b"demo")
        expected = hashlib.sha256(b"demo").hexdigest()

        def reject(folder, source=setup):
            try:
                inspect_lab(folder, source, expected)
            except (OSError, ValueError):
                return
            raise AssertionError("Invalid fixture accepted")

        local = base / "data"
        reject(local)
        local.mkdir()
        inspect_lab(local, setup, expected)
        programs = local / "Programs"
        programs.write_bytes(b"unexpected")
        reject(local)
        programs.unlink()
        programs.mkdir()
        inspect_lab(local, setup, expected)
        for parent in (local, programs):
            occupied = parent / "SentinelAI"
            occupied.mkdir()
            marker = occupied / "keep"
            marker.write_bytes(b"unchanged")
            reject(local)
            require(marker.read_bytes() == b"unchanged")
            marker.unlink()
            occupied.rmdir()
        reject(Path("relative"))
        reject(local, base / "absent")
        setup.write_bytes(b"changed")
        reject(local)
        setup.write_bytes(b"demo")
        original = Path.lstat

        def denied(path):
            if path == local / "SentinelAI":
                raise PermissionError()
            return original(path)

        with patch.object(Path, "lstat", denied):
            reject(local)
        with patch.object(Path, "lstat", lambda path: Reparse(original(path)) if path == programs else original(path)):
            reject(local)
    print("Simulation passed. Two clean and nine rejected cases. No Windows verdict.")


class Reparse:
    st_file_attributes = FILE_ATTRIBUTE_REPARSE_POINT

    def __init__(self, info):
        self.st_mode = info.st_mode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--simulate", action="store_true")
    mode.add_argument("--installer", type=Path)
    args = parser.parse_args()
    if args.simulate:
        simulate()
    else:
        try:
            require(os.name == "nt")
            inspect_lab(Path(os.environ["LOCALAPPDATA"]), args.installer.absolute(), PIN)
        except (OSError, ValueError, KeyError):
            raise SystemExit("STOP. Cannot confirm empty test paths and run 39 installer.") from None
        print("MATCH. Run 39 installer and unused default paths only. Confirm disposable account separately.")
