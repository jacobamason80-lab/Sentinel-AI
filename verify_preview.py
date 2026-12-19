"""Isolated Windows preview checks. Never use an existing user profile."""
import argparse
from contextlib import closing
import json
import math
import hashlib
import os
from pathlib import Path
import sqlite3
import time
from tempfile import TemporaryDirectory


def sample(*args, **kwargs):
    # Keep archive-only verification independent of the dashboard and psutil.
    from monitor import sample as collect
    return collect(*args, **kwargs)


def digest(path):
    with path.open("rb") as source:
        from hashlib import file_digest
        return file_digest(source, "sha256").hexdigest()


def seed(path):
    from app import history

    # Exclusive creation leaves every pre-existing file untouched.
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=False)
    data = sample(True)
    data["demo"] = False  # Persist only this synthetic sample to the test path.
    history(path, data)
    verify_history(path, digest(path))


def verify_history(path, expected):
    from app import history

    if digest(path) != expected:
        raise ValueError("Synthetic database changed")
    query = "SELECT minute, failed, locked FROM totals ORDER BY minute"
    with TemporaryDirectory() as scratch:
        copy = Path(scratch) / "copy.sqlite"
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Integrity check failed")
            rows = db.execute(query).fetchall()
            if len(rows) != 15 or type(rows[-1][0]) is not int:
                raise ValueError("Unexpected synthetic window")
            end = rows[-1][0] + 60
            if rows != list(map(tuple, sample(True, end)["minutes"])):
                raise ValueError("Unexpected synthetic readings")
            with closing(sqlite3.connect(copy)) as target:
                db.backup(target)

        # Exercise the candidate writer twice on the copy, including a reopen.
        following = sample(True, end + 900)
        following["demo"] = False
        for _ in range(2):
            days, hours = history(copy, following, include_hours=True)
            for buckets in (days, hours):
                if tuple(sum(row[i] or 0 for row in buckets) for i in (1, 2, 3)) != (22, 2, 30):
                    raise ValueError("Inconsistent upgraded analytics")
            with closing(sqlite3.connect(copy)) as db:
                if db.execute(query).fetchall() != rows + list(map(tuple, following["minutes"])):
                    raise ValueError("Unexpected upgraded readings")
    if digest(path) != expected:
        raise ValueError("Original fixture changed during verification")


def verify_install(build, installed):
    files = [p for p in build.rglob("*") if p.is_file()]
    if not (build / "SentinelAI.exe").is_file():
        raise ValueError("Missing frozen application")
    expected = {p.relative_to(build) for p in files}
    # Only Inno Setup's own uninstall pair is outside the frozen payload.
    allowed = {Path("unins000.exe"), Path("unins000.dat")}
    for path in installed.rglob("*"):
        relative = path.relative_to(installed)
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("Unexpected link in installed payload")
        if path.is_file() and relative not in expected and relative not in allowed:
            raise ValueError("Unexpected installed file")
    for name in allowed:
        item = installed / name
        if not item.is_file() or not item.stat().st_size:
            raise ValueError("Missing or empty uninstaller component")
    for path in files:
        target = installed / path.relative_to(build)
        if not target.is_file() or digest(target) != digest(path):
            raise ValueError("Installed files differ from build")
    return len(files)


BASELINE = "4134a6b2fa167581c074415cc8ee4eec27d9ffdc"


COVERAGE = "Synthetic demo, clean install, same-version reinstall, relaunch, uninstall"
UPGRADE = "0.1.0 to 1.0.0-rc1 with synthetic SQLite history"
PREVIEW_LIMITS = "Rebuilt baseline, restricted PATH, synthetic data. Full review pending."


def upgrade_evidence(installer, before, revision, run_id, baseline, prior_hash):
    record = evidence(installer, before, revision, run_id)
    if revision == BASELINE or before == prior_hash or digest(baseline) != prior_hash:
        raise ValueError("Expected distinct, unchanged baseline and candidate")
    record.update(baseline_source=BASELINE, baseline_sha256=prior_hash,
                  upgrade=UPGRADE,
                  limitations=PREVIEW_LIMITS)
    return record


def evidence(installer, before, revision, run_id):
    if before != digest(installer):
        raise ValueError("Installer changed during testing")
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("Expected full source revision")
    return dict(source=revision, run_id=run_id, installer=installer.name,
                sha256=before, size_bytes=installer.stat().st_size,
                checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
                coverage=COVERAGE,
                limitations="Restricted PATH only. Cross-version upgrade and full review pending.")


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate measurement field")
    return result


def valid_duration(value):
    return (type(value) is int or (type(value) is float and math.isfinite(value))) and value >= 0


def performance_hashes(folder, revision, run_id, installer_hash):
    hashes = {}
    for phase in ("clean", "upgrade"):
        path = folder / f"performance-{phase}.json"
        raw = path.read_bytes()
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
        expected = dict(phase=phase, source=revision, run_id=run_id, sha256=installer_hash)
        memory = {"initial_rss_bytes", "sampled_max_rss_bytes", "final_rss_bytes"}
        timing = {"elapsed_seconds", "server_cpu_seconds"}
        fields = set(expected) | memory | timing | {"snapshot", "report"}
        if not isinstance(data, dict) or set(data) != fields:
            raise ValueError("Unexpected or missing measurement field")
        if (any(type(data[k]) is not int or data[k] <= 0 for k in memory)
                or max(data[k] for k in memory) != data["sampled_max_rss_bytes"]):
            raise ValueError("Invalid memory measurements")
        if not all(valid_duration(data[k]) for k in timing):
            raise ValueError("Invalid duration")
        if any(data.get(key) != value for key, value in expected.items()):
            raise ValueError("Wrong performance report origin")
        for key, count in (("snapshot", 100), ("report", 5)):
            stats = data[key]
            if not isinstance(stats, dict) or set(stats) != {"requests", "p95_ms", "max_ms"}:
                raise ValueError("Unexpected request measurements")
            values = (stats["p95_ms"], stats["max_ms"])
            if (type(stats["requests"]) is not int or stats["requests"] != count or
                    not all(valid_duration(v) for v in values)
                    or not 0 <= values[0] <= values[1]):
                raise ValueError("Invalid performance measurements")
        hashes[path.name] = hashlib.sha256(raw).hexdigest()
    return hashes


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step",choices=["seed","verify","files","record"])
    parser.add_argument("--expected")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--prior-hash")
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
        result = upgrade_evidence(Path("dist/SentinelAI-Preview.exe"),args.expected.lower(),
                          os.environ["GITHUB_SHA"],os.environ["GITHUB_RUN_ID"],
                          args.baseline, args.prior_hash.lower())
        result["performance_sha256"] = performance_hashes(
            Path("dist"), result["source"], result["run_id"], result["sha256"])
        with Path("dist/checks.json").open("x", encoding="utf-8") as out:
            json.dump(result, out, indent=2)
