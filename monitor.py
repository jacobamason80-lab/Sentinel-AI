"""Local Windows Security channel, bounded to 15 completed UTC minutes."""
import os
import subprocess
import time
from pathlib import Path

import psutil

QUERY = r"""
$ErrorActionPreference = 'Stop'
$end = [DateTimeOffset]::FromUnixTimeSeconds(END_TIME).UtcDateTime
try {
    Get-WinEvent -FilterHashtable @{LogName='Security';Id=4625,4740;StartTime=$end.AddMinutes(-15);EndTime=$end.AddMilliseconds(-1)} -MaxEvents 2001 |
        ForEach-Object { '{0},{1}' -f $_.Id,([DateTimeOffset]$_.TimeCreated).ToUnixTimeSeconds() }
} catch {
    if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') { exit 0 }
    if ($_.Exception -is [UnauthorizedAccessException]) { exit 5 }
    exit 1
}
"""


def windows_events(end):
    if os.name != "nt":
        return "Requires Windows", []
    if not os.getenv("SystemRoot"):
        return "Security log unavailable", []
    return read_channel(end)


def read_channel(end):
    exe = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    try:
        result = subprocess.run(
            [str(exe), "-NoProfile", "-NonInteractive", "-Command",
             QUERY.replace("END_TIME", str(int(end)))],
            capture_output=True, timeout=10, creationflags=0x08000000)
        if result.returncode:
            return ("Permission denied" if result.returncode == 5 else "Security log unavailable"), []
        rows = []
        for line in result.stdout.decode("ascii").splitlines():
            kind, stamp = map(int, line.split(","))
            if kind not in (4625, 4740) or not end - 900 <= stamp < end:
                raise ValueError
            rows.append((kind, stamp))
        return ("Limited to newest 2000 events" if len(rows) > 2000 else "OK"), rows[:2000]
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return "Security log unavailable", []


def analyze(rows, end):
    buckets = [[t, 0, 0] for t in range(end - 900, end, 60)]
    events = []
    for kind, stamp in rows:
        if kind in (4625, 4740) and end - 900 <= stamp < end:
            buckets[(stamp - end + 900) // 60][1 if kind == 4625 else 2] += 1
            events.append((stamp, kind))
    failed = sum(row[1] for row in buckets)
    locked = sum(row[2] for row in buckets)
    alerts = []
    if failed >= 5:
        alerts.append("Repeated sign-in failures. Check recent password changes and saved credentials.")
    if locked:
        alerts.append("Account lockout recorded. Review local sign-in activity with your administrator.")
    return dict(failed=failed, locked=locked, alerts=alerts, minutes=buckets,
                events=sorted(events, reverse=True)[:10])


def sample(demo, now=None):
    end = int(time.time() if now is None else now) // 60 * 60
    if demo:
        rows = [(4625, end - x) for x in (855, 713, 479, 454, 421, 305, 230, 215, 210, 196, 81)]
        rows.append((4740, end - 187))
        state, links = "OK", [2, 3]
    else:
        state, rows = windows_events(end)
        try:
            stats = psutil.net_if_stats()
            links = [sum(int(s.isup) for s in stats.values()), len(stats)] if stats else None
        except (OSError, psutil.Error, NotImplementedError):
            links = None
    data = dict(end=end, demo=demo, state=state, links=links, failed=None,
                locked=None, alerts=[], minutes=[], events=[])
    if state == "OK" or state.startswith("Limited"):
        data.update(analyze(rows, end))
    data["partial"] = state.startswith("Limited")
    if data["partial"]:
        # A capped response cannot establish that earlier minutes were quiet.
        data["minutes"] = []
    if links is None:
        data["alerts"].append("Interface status unavailable. Network health is unknown.")
    elif not links[0]:
        data["alerts"].append("No active interface reported. Check local adapter status.")
    return data
