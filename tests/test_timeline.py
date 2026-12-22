"""Tests for the Experience timeline. Run from the repository root: python3 -m unittest discover tests"""

import unittest
import xml.etree.ElementTree as ET

from scripts import build_timeline as timeline

SVG = "{http://www.w3.org/2000/svg}"


class TimelineTest(unittest.TestCase):
    def test_every_theme_shows_every_stop(self):
        for theme in timeline.THEMES:
            with self.subTest(theme=theme):
                texts = [e.text for e in ET.fromstring(timeline.build(theme)).iter(f"{SVG}text")]
                self.assertEqual(texts, [text for stop in timeline.STOPS for text in stop[:3]])


if __name__ == "__main__":
    unittest.main()
