"""Check a preview against independently supplied Actions metadata."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from verify_preview import (BASELINE, COVERAGE, PREVIEW_LIMITS, UPGRADE,
                            performance_hashes, unique_fields)

INSTALLER = "SentinelAI-Preview.exe"
REPORTS = ("performance-clean.json", "performance-upgrade.json")


def verify_archive(path, revision, run_id, fingerprint):
    expected = fingerprint.removeprefix("sha256:").lower()
    if not (re.fullmatch("[a-f0-9]{64}", expected)
            and re.fullmatch("[a-f0-9]{40}", revision) and revision != BASELINE
            and re.fullmatch("[1-9][0-9]*", run_id)):
        raise ValueError("Invalid Actions metadata")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Archive digest mismatch")
        stream.seek(0)
        with ZipFile(stream) as archive, TemporaryDirectory() as scratch:
            names = archive.namelist()
            if len(names) != 4 or set(names) != {INSTALLER, "checks.json", *REPORTS}:
                raise ValueError("Unexpected archive contents")
            for item in archive.infolist():
                limit = 512 * 1024 * 1024 if item.filename == INSTALLER else 65536
                if not 0 < item.file_size <= limit or item.orig_filename != item.filename:
                    raise ValueError("Invalid archive member")
            record = json.loads(archive.read("checks.json").decode(), object_pairs_hook=unique_fields)
            with archive.open(INSTALLER) as binary:
                actual = hashlib.file_digest(binary, "sha256").hexdigest()
            fields = dict(source=revision, run_id=run_id, installer=INSTALLER,
                          sha256=actual, baseline_source=BASELINE,
                          coverage=COVERAGE, upgrade=UPGRADE, limitations=PREVIEW_LIMITS,
                          size_bytes=archive.getinfo(INSTALLER).file_size)
            if not isinstance(record, dict) or any(record.get(k) != v for k, v in fields.items()):
                raise ValueError("Installer or run mismatch")
            required = set(fields) | {"baseline_sha256", "checked_utc", "performance_sha256"}
            if set(record) != required or type(record["size_bytes"]) is not int:
                raise ValueError("Invalid preview schema")
            prior = record["baseline_sha256"]
            if not isinstance(prior, str) or not re.fullmatch("[a-f0-9]{64}", prior) or prior == actual:
                raise ValueError("Expected a distinct baseline digest")
            stamp = record["checked_utc"]
            if not isinstance(stamp, str) or not re.fullmatch(
                    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", stamp):
                raise ValueError("Expected UTC preview timestamp")
            datetime.fromisoformat(stamp)  # Validate calendar and time ranges.
            folder = Path(scratch)
            for name in REPORTS:
                (folder / name).write_bytes(archive.read(name))
            if performance_hashes(folder, revision, run_id, actual) != record.get("performance_sha256"):
                raise ValueError("Performance digest mismatch")
            return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("archive", type=Path)
    for option in ("revision", "run-id", "digest"):
        parser.add_argument("--" + option, required=True)
    args = parser.parse_args()
    try:
        result = verify_archive(args.archive, args.revision, args.run_id, args.digest)
    except (OSError, ValueError, BadZipFile, RuntimeError) as error:
        parser.error(f"Preview verification failed ({type(error).__name__})")
    print("Archive and measurements match. Installer SHA-256", result)
    print("Windows release sign-off must be checked separately.")
