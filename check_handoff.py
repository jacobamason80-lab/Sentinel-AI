"""Offline compatibility check against the pinned SOL v1.0 ticket module."""
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
from unittest import TestCase

import json
import subprocess

PIN = "178bd120df5b224ba22ca52085ceb2e92260435677df26fc9267dd5a0e293844"


def check(source, temp):
    code = source.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(code).hexdigest() != PIN:
        raise ValueError("Expected SOL v1.0 tickets.py")
    tickets = ModuleType("tickets")
    exec(compile(code, "tickets.py", "exec"), tickets.__dict__)
    tickets.database = lambda: temp / "tickets.sqlite3"
    cases = [
        ("OK", 11, 1, "11 · Lockouts 1"),
        ("Limited", 2000, 0, "At least 2000 · Lockouts unknown"),
        ("Limited", 0, 2000, "unknown · Lockouts At least 2000"),
        ("Permission denied", None, None, "unknown · Lockouts unknown"),
        ("Counts fell on reread", 0, 0, "0 · Lockouts 0"),
    ]
    samples = [dict(demo=True, traffic={"reason": "adapter-marker"},
                    events=[[60, 4625]], alerts=["alert-marker"], storage="storage-marker",
                    state=state, failed=failed, locked=locked, partial=state == "Limited",
                    revision=str(i)) for i, (state, failed, locked, _) in enumerate(cases)]
    notes = json.loads(subprocess.check_output(
        ["node", "check_render.cjs", "--handoff"], input=json.dumps(samples).encode(),
        timeout=15))
    test = TestCase()
    for index, ((state, _, _, counts), note) in enumerate(zip(cases, notes, strict=True), 1):
        test.assertEqual(note, "[Synthetic demo] Sentinel AI · 15 minutes ending "
                         f"1970-01-01T00:15:00.000Z · {state} · Failed sign-ins "
                         f"{counts}. Please review authentication activity.")
        record = tickets.save(dict(title="Synthetic review", description=note,
                                   priority="Normal", status="Open"))
        saved = {row["id"]: row for row in tickets.all_tickets()}
        test.assertEqual(len(saved), index)
        test.assertEqual(saved[record["id"]]["description"], note)
    print("Five simulated DOM notes persisted exactly in isolated SOL storage.")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        check(Path(sys.argv[1]), Path(directory))
