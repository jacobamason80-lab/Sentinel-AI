"""Local Windows Security channel, bounded to 15 completed UTC minutes."""
import os
import subprocess
import time
from pathlib import Path

import psutil

# Get-WinEvent may mask a denied channel as a missing log. Open the
# filtered query explicitly, without consuming any records.
ACCESS_CHECK = r"""
    $startUtc = $end.AddMinutes(-15).ToString('o')
    $endUtc = $end.ToString('o')
    $filter = "*[System[(EventID=4625 or EventID=4740) and TimeCreated[@SystemTime >= '$startUtc' and @SystemTime < '$endUtc']]]"
    $channel = [System.Diagnostics.Eventing.Reader.EventLogQuery]::new(
        'Security', [System.Diagnostics.Eventing.Reader.PathType]::LogName, $filter)
    $reader = [System.Diagnostics.Eventing.Reader.EventLogReader]::new($channel)
    $reader.Dispose()
"""

QUERY = r"""
$ErrorActionPreference = 'Stop'
$end = [DateTimeOffset]::FromUnixTimeSeconds(END_TIME).UtcDateTime
try {
""" + ACCESS_CHECK + r"""
    $records = @(Get-WinEvent -FilterHashtable @{LogName='Security';Id=4625,4740;StartTime=$end.AddMinutes(-15);EndTime=$end} |
        Where-Object { $_.TimeCreated.ToUniversalTime() -lt $end } |
        Select-Object -First 2001 |
        ForEach-Object { '{0},{1}' -f $_.Id,([DateTimeOffset]$_.TimeCreated).ToUnixTimeSeconds() })
    $records
    'END,' + $records.Count
    exit 0
} catch {
    $cause = $_.Exception
    while ($null -ne $cause) {
        if ($cause -is [UnauthorizedAccessException] -or $cause.HResult -eq -2147024891) { exit 5 }
        $cause = $cause.InnerException
    }
    if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') { 'END,0'; exit 0 }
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
        lines = result.stdout.decode("ascii").replace("\r\n", "\n").removesuffix("\n").split("\n")
        # A successful process exit alone cannot establish an empty window.
        if not lines or len(lines) > 2002 or lines[-1] != f"END,{len(lines)-1}":
            raise ValueError
        for line in lines[:-1]:
            kind, stamp = map(int, line.split(","))
            if line != f"{kind},{stamp}" or kind not in (4625, 4740) or not end - 900 <= stamp < end:
                raise ValueError
            rows.append((kind, stamp))
        # Log insertion order may differ from the event timestamps. Retain
        # source order for ties at the one-second resolution of the reader.
        if len(rows) > 2000:
            rows.sort(key=lambda row: row[1], reverse=True)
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
            states = [s.isup for s in stats.values()]
            links = ([sum(states), len(states)] if states and
                     all(type(v) in (bool, int) and v in (0, 1) for v in states) else None)
        except (AttributeError, OSError, psutil.Error, NotImplementedError):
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


class Traffic:
    """One in-memory baseline per app. Call under the snapshot lock."""

    def __init__(self):
        self.previous = None

    def read(self, demo, links):
        if demo:
            return dict(seconds=60, receive=128, send=32, errors=0)
        if not links or not links[0]:
            self.previous = None
            return dict(reason="No active adapter reading.")
        try:
            stats = psutil.net_io_counters(pernic=True, nowrap=False)
            # Process-local hashes distinguish changes without retaining names.
            counters = {hash(k): (v.bytes_recv, v.bytes_sent, v.errin, v.errout)
                        for k, v in stats.items()}
            if not counters or len(counters) != len(stats) or any(
                    type(n) is not int or n < 0 for row in counters.values() for n in row):
                raise ValueError
        except (AttributeError, OSError, ValueError, NotImplementedError, psutil.Error):
            self.previous = None
            return dict(reason="Traffic counters unavailable.")
        now = time.monotonic()
        previous, self.previous = self.previous, (now, counters, tuple(links))
        if previous is None:
            return dict(reason="Waiting for the next sample.")
        then, old, old_links = previous
        seconds = now - then
        if (not 1 <= seconds <= 150 or counters.keys() != old.keys()
                or tuple(links) != old_links):
            return dict(reason="Sample gap or adapter change. Measuring again.")
        totals = [0, 0, 0, 0]
        for key, row in counters.items():
            for i, value in enumerate(row):
                delta = value - old[key][i]
                if delta < 0:
                    return dict(reason="Counters reset. Measuring again.")
                totals[i] += delta
        return dict(seconds=round(seconds, 1), receive=round(totals[0]/seconds/1024, 2),
                    send=round(totals[1]/seconds/1024, 2), errors=totals[2]+totals[3])
