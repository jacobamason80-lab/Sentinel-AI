"""Check the actual gap stripe color against the chart surface and grid."""
from pathlib import Path
import re
import unittest


def luminance(color):
    rgb = (v / 255 for v in bytes.fromhex(color))
    linear = (v / 12.92 if v <= .04045 else ((v + .055) / 1.055)**2.4 for v in rgb)
    return sum(w * v for w, v in zip((.2126, .7152, .0722), linear))


class ChartContrast(unittest.TestCase):
    def test_gap_stripes(self):
        css = Path(__file__).with_name("ui").joinpath("style.css").read_text()
        def background(selector):
            rule = css.split(selector + "{", 1)[1].split("}", 1)[0]
            return luminance(re.search(r"background:[^;]*?#([0-9a-f]{6})", rule)[1])
        stripe = background("#hourChart .missing")
        for selector in ("article", "#chart,#hourChart"):
            with self.subTest(selector=selector):
                surface = background(selector)
                self.assertGreaterEqual((stripe + .05) / (surface + .05), 3)
