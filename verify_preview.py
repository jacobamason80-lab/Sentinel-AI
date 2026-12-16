"""Isolated Windows preview checks. Never use an existing user profile."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import time

from app import history
from monitor import sample


def digest(path):
    with path.open("rb") as source:
        from hashlib import file_digest
        return file_digest(source, "sha256").hexdigest()


def seed(path):
    # Exclusive creation leaves every pre-existing file untouched.
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=False)
    data = sample(True)
    data["demo"] = False  # Persist only this synthetic sample to the test path.
    history(path, data)
    verify_history(path, digest(path))


def verify_history(path, expected):
    if digest(path) != expected:
        raise ValueError("Synthetic database changed")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Integrity check failed")
        if db.execute("SELECT COUNT(*),SUM(failed),SUM(locked) FROM totals").fetchone() != (15,11,1):
            raise ValueError("Unexpected synthetic totals")


def verify_install(build, installed):
    files = [p for p in build.rglob("*") if p.is_file()]
    if not (build / "SentinelAI.exe").is_file():
        raise ValueError("Missing frozen application")
    for path in files:
        target = installed / path.relative_to(build)
        if not target.is_file() or digest(target) != digest(path):
            raise ValueError("Installed files differ from build")
    return len(files)


def evidence(installer, before, revision, run_id):
    if before != digest(installer):
        raise ValueError("Installer changed during testing")
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("Expected full source revision")
    return dict(source=revision, run_id=run_id, installer=installer.name,
                sha256=before, size_bytes=installer.stat().st_size,
                checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
                coverage="Synthetic demo, clean install, same-version reinstall, relaunch, uninstall",
                limitations="Restricted PATH only. Cross-version upgrade and full review pending.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step",choices=["seed","verify","files","record"])
    parser.add_argument("--expected")
    args = parser.parse_args()
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted":
        parser.error("Requires disposable GitHub-hosted runner")
    root = Path(os.environ["LOCALAPPDATA"])
    database = root / "SentinelAI/history.sqlite"
    if args.step == "seed":
        seed(database)
    elif args.step == "verify":
        verify_history(database,args.expected.lower())
    elif args.step == "files":
        print(verify_install(Path("dist/SentinelAI"),root / "Programs/SentinelAI"), "installed files verified")
    else:
        result = evidence(Path("dist/SentinelAI-Preview.exe"),args.expected.lower(),
                          os.environ["GITHUB_SHA"],os.environ["GITHUB_RUN_ID"])
        Path("dist/checks.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
