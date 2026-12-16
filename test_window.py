"""Only synthetic event records. The Windows fixture replaces the event source."""
import os
import unittest
from unittest.mock import patch

import monitor

END = 1800000000


def fixture_query(records):
    if monitor.QUERY.count("Get-WinEvent") != 1:
        raise ValueError("Unexpected event source")
    script = monitor.QUERY.replace(monitor.ACCESS_CHECK, "").replace("Get-WinEvent", "Read-Fixture")
    if "EventLogReader" in script:
        raise ValueError("Live reader in fixture")
    # Emulate an inclusive time range. The actual transform runs in PowerShell.
    return r"""
function Read-Fixture {
    param([hashtable]$FilterHashtable)
    if ($FilterHashtable.LogName -ne 'Security' -or
        ($FilterHashtable.Id -join ',') -ne '4625,4740') { throw 'Unexpected filter' }
    function Emit-Record($kind, $ticks) {
        $stamp = $end.AddTicks($ticks)
        if ($stamp -ge $FilterHashtable.StartTime -and $stamp -le $FilterHashtable.EndTime) {
            [PSCustomObject]@{Id=$kind; TimeCreated=$stamp}
        }
    }
""" + records + "\n}\n" + script


BOUNDARIES = """
    Emit-Record 4625 0
    Emit-Record 4740 -1
    Emit-Record 4625 -9000000000
    Emit-Record 4740 -9000000001
"""


class WindowChecks(unittest.TestCase):
    def test_adjacent_windows(self):
        rows = [(4625, END-901), (4740, END-900), (4625, END-1), (4740, END)]
        first = monitor.analyze(rows, END)
        second = monitor.analyze(rows, END+900)
        self.assertEqual(first["minutes"][0], [END-900, 0, 1])
        self.assertEqual(first["minutes"][-1], [END-60, 1, 0])
        self.assertEqual(second["events"], [(END, 4740)])
        self.assertEqual(len(first["events"]), 2)

    def test_fixture_isolated_and_filter_precedes_cap(self):
        script = fixture_query(BOUNDARIES)
        self.assertNotIn("Get-WinEvent", script)
        self.assertIn("EndTime=$end}", script)
        self.assertLess(script.index("ToUniversalTime() -lt $end"), script.index("Select-Object -First 2001"))

    @unittest.skipUnless(os.name == "nt", "Requires Windows PowerShell")
    def test_wrapped_permission_denial(self):
        script = fixture_query("").replace("try {", """try {
    throw [Exception]::new('wrapped', [UnauthorizedAccessException]::new())
""", 1)
        with patch.object(monitor, "QUERY", script):
            self.assertEqual(monitor.read_channel(END), ("Permission denied", []))

    @unittest.skipUnless(os.name == "nt", "Requires Windows PowerShell")
    def test_windows_last_tick(self):
        with patch.object(monitor, "QUERY", fixture_query(BOUNDARIES)):
            self.assertEqual(monitor.read_channel(END),
                             ("OK", [(4740, END-1), (4625, END-900)]))

    @unittest.skipUnless(os.name == "nt", "Requires Windows PowerShell")
    def test_windows_cap_after_cutoff(self):
        records = "Emit-Record 4740 0\n@(Emit-Record 4625 -1) * 2001"
        with patch.object(monitor, "QUERY", fixture_query(records)):
            state, rows = monitor.read_channel(END)
        self.assertTrue(state.startswith("Limited"), (state, len(rows)))
        self.assertEqual(rows, [(4625, END-1)] * 2000)

    @patch.dict(os.environ, {"SystemRoot":"fixture"})
    @patch("monitor.subprocess.run")
    def test_incomplete_response_never_counts_as_quiet(self, run):
        run.return_value.returncode = 0
        for raw in (b"", b"4625,899\n", b"END,1\n", b"4625,899\nEND,0\n",
                    b"END,0\nEND,0\n", b"4625,899\n"*2002 + b"END,2002\n"):
            with self.subTest(size=len(raw)):
                run.return_value.stdout = raw
                self.assertEqual(monitor.read_channel(900), ("Security log unavailable", []))
        run.return_value.stdout = b"END,0\r\n"
        self.assertEqual(monitor.read_channel(900), ("OK", []))

    @unittest.skipUnless(os.name == "nt", "Requires Windows PowerShell")
    def test_windows_confirmed_empty(self):
        with patch.object(monitor, "QUERY", fixture_query("")):
            self.assertEqual(monitor.read_channel(END), ("OK", []))

    def test_missing_output_then_confirmed_quiet_window(self):
        import sqlite3
        import tempfile
        from pathlib import Path
        from contextlib import closing
        from unittest.mock import Mock
        from fastapi.testclient import TestClient
        import app

        with tempfile.TemporaryDirectory() as folder, \
                patch.dict(os.environ, {"SystemRoot":"fixture"}), \
                patch("monitor.windows_events", monitor.read_channel), \
                patch("monitor.psutil.net_if_stats", return_value={}), \
                patch("monitor.subprocess.run") as run:
            path = Path(folder) / "fixture.sqlite"
            with TestClient(app.create_app(False, path=path), base_url="http://127.0.0.1:8765") as client:
                for offset, raw, expected in [(0, b"", 0), (60, b"4625,1800000001\n", 0),
                                               (120, b"END,0\n", 15)]:
                    run.return_value = Mock(returncode=0, stdout=raw)
                    with patch("app.time.time", return_value=END+offset):
                        data = client.get("/snapshot").json()
                    self.assertEqual(data["failed"], 0 if expected else None)
                    self.assertEqual(len(data["minutes"]), expected)
                    with closing(sqlite3.connect(path)) as db:
                        self.assertEqual(db.execute("SELECT count(*) FROM totals").fetchone(), (expected,))


@patch.dict(os.environ, {"SystemRoot": "fixture"})
@patch("monitor.subprocess.run")
class ReaderValidation(unittest.TestCase):
    def test_strict_fields_and_separators(self, run):
        run.return_value.returncode = 0
        for row in (b"4_625,899", b"4740,8_99", b"4625,+899", b"4625, 899",
                    b"04625,899", b"4740,899 ", b"4740,0899"):
            with self.subTest(row=row):
                run.return_value.stdout = row + b"\nEND,1\n"
                self.assertEqual(monitor.read_channel(900), ("Security log unavailable", []))
        for separator in (b"\v", b"\r", b"\f", b"\x1c"):
            with self.subTest(separator=separator):
                run.return_value.stdout = b"4625,899" + separator + b"END,1\n"
                self.assertEqual(monitor.read_channel(900), ("Security log unavailable", []))

    def test_newer_lockout_at_batch_boundary(self, run):
        run.return_value.returncode = 0
        run.return_value.stdout = b"4625,100\n"*2000 + b"4740,899\nEND,2001\n"
        state, rows = monitor.read_channel(900)
        self.assertTrue(state.startswith("Limited"))
        data = monitor.analyze(rows, 900)
        self.assertEqual((data["failed"], data["locked"]), (1999, 1))
        self.assertEqual(data["events"][0], (899, 4740))
        self.assertTrue(any("lockout" in alert.lower() for alert in data["alerts"]))

    def test_equal_timestamp_keeps_source_order(self, run):
        run.return_value.returncode = 0
        run.return_value.stdout = b"4625,100\n"*2000 + b"4740,100\nEND,2001\n"
        self.assertEqual(monitor.read_channel(900)[1], [(4625, 100)] * 2000)
