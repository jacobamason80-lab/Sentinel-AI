"""Synthetic completed UTC minute windows only."""
import tempfile
from pathlib import Path
from unittest import TestCase

import app


class Coverage(TestCase):
    def setUp(self):
        self.end = 86400 + 3600
        self.data = dict(end=self.end, state="OK", demo=False)
        self.rows = [(t, 0, 0) for t in range(3600, self.end, 60)]

    def test_no_readings_and_zero_counts(self):
        app.coverage_summary(self.data, [])
        self.assertIn("No minutes observed", self.data["gap"])
        hours = app.coverage_summary(self.data, self.rows)
        self.assertIn("No missing minutes", self.data["gap"])
        self.assertTrue(all(bucket[1:] == [0, 0, 60] for bucket in hours))

    def test_cross_midnight_and_hour_boundary(self):
        rows = [r for r in self.rows if not 86340 <= r[0] < 86520]
        app.coverage_summary(self.data, reversed(rows))
        self.assertEqual(self.data["gap"],
                         "Longest gap: 3 min (1970-01-01 23:59 to 1970-01-02 00:02 UTC)")

    def test_edges_and_recent_tie(self):
        rows = [(3540, 0, 0), *self.rows[2:-2], (self.end, 0, 0)]
        app.coverage_summary(self.data, rows)
        self.assertIn("2 min (1970-01-02 00:58", self.data["gap"])
        app.coverage_summary(self.data, self.rows[3:-2])
        self.assertIn("3 min (1970-01-01 01:00", self.data["gap"])

    def test_sqlite_gap_survives_denial_until_backfilled(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        path = Path(folder) / "history.sqlite"
        self.data["minutes"] = self.rows[:-10]
        app.history(path, self.data, include_hours=True)
        self.data.update(state="Permission denied", minutes=self.rows[-10:])
        app.history(path, self.data, include_hours=True)
        self.assertIn("10 min (1970-01-02 00:50", self.data["gap"])
        self.data.update(state="OK")
        app.history(path, self.data, include_hours=True)
        self.assertIn("No missing minutes", self.data["gap"])
