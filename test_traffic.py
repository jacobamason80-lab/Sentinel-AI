from types import SimpleNamespace
import unittest
from unittest.mock import patch

from monitor import Traffic


def adapter(rx, tx=0, incoming=0, outgoing=0):
    return SimpleNamespace(bytes_recv=rx, bytes_sent=tx, errin=incoming, errout=outgoing)


class TrafficTests(unittest.TestCase):
    def setUp(self):
        self.traffic = Traffic()
        self.stats = self.enterContext(patch("monitor.psutil.net_io_counters"))
        self.clock = self.enterContext(patch("monitor.time.monotonic"))

    def sample(self, second, **values):
        self.clock.return_value = second
        self.stats.return_value = values
        return self.traffic.read(False, [1, 2])

    def test_rates_and_privacy(self):
        self.assertIn("reason", self.sample(0, privateA=adapter(100), privateB=adapter(200)))
        current = self.sample(30, privateA=adapter(100+30720,61440,2), privateB=adapter(200+30720,0,0,1))
        self.assertEqual(current, dict(seconds=30,receive=2,send=2,errors=3))
        self.assertNotIn("private", str(self.traffic.previous))
        self.stats.assert_called_with(pernic=True, nowrap=False)

    def test_gap_replacement_and_reset(self):
        self.sample(0, a=adapter(100), b=adapter(100))
        self.assertIn("reset", self.sample(10, a=adapter(99), b=adapter(999))["reason"])
        self.assertIn("reason", self.sample(20, a=adapter(100), c=adapter(1000)))
        self.assertIn("reason", self.sample(200, a=adapter(100), c=adapter(1000)))
        self.assertIn("reason", self.sample(200, a=adapter(100), c=adapter(1000)))
        self.assertEqual(self.sample(260, a=adapter(100), c=adapter(1000))["receive"],0)

    def test_demo_and_offline(self):
        self.assertEqual(self.traffic.read(True,[2,3])["receive"],128)
        for links in (None, [0,2]):
            self.assertIn("reason",self.traffic.read(False, links))
        self.stats.assert_not_called()

    def test_failure_restarts_baseline(self):
        self.sample(0, a=adapter(10))
        self.stats.side_effect = PermissionError("private")
        self.assertEqual(self.sample(60), {"reason":"Traffic counters unavailable."})
        self.stats.side_effect = None
        self.assertIn("reason", self.sample(120, a=adapter(20)))
        self.assertIn("reason", self.sample(180, a=adapter(-1)))

    def test_link_change_requires_stable_pair(self):
        self.sample(0, a=adapter(0), b=adapter(0))
        self.clock.return_value = 60
        self.stats.return_value = dict(a=adapter(61440), b=adapter(0))
        self.assertIn("reason", self.traffic.read(False, [2, 2]))
        self.clock.return_value = 120
        self.stats.return_value = dict(a=adapter(184320), b=adapter(0))
        self.assertEqual(self.traffic.read(False, [2, 2])["receive"], 2)

    def test_absent_counter_mapping_clears_sample(self):
        self.sample(0, a=adapter(10))
        self.stats.return_value = None
        self.assertIn("reason", self.traffic.read(False, [1, 2]))
        self.assertIsNone(self.traffic.previous)

    @patch("monitor.windows_events", return_value=("OK", []))
    @patch("monitor.psutil.net_if_stats")
    def test_invalid_link_status_is_unknown(self, interfaces, events):
        from monitor import sample
        for value in (None, "false", 2):
            interfaces.return_value = {"private": SimpleNamespace(isup=value)}
            reading = sample(False, now=1800)
            self.assertIsNone(reading["links"])
            self.assertIn("unknown", reading["alerts"][0])
            self.assertNotIn("private", str(reading))

    @patch("monitor.windows_events", return_value=("OK", []))
    @patch("monitor.psutil.net_if_stats")
    def test_binary_link_flags(self, interfaces, events):
        from monitor import sample
        interfaces.return_value = {"a": SimpleNamespace(isup=1), "b": SimpleNamespace(isup=0)}
        self.assertEqual(sample(False, now=1800)["links"], [1, 2])
