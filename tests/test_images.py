"""Checks that apply to every image in assets/. Run from the root: python3 -m unittest discover tests"""

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
IMAGES = sorted(ASSETS.glob("*.svg"))
SVG = "{http://www.w3.org/2000/svg}"


class ImagesTest(unittest.TestCase):
    def test_title_matches_the_screen_reader_label(self):
        self.assertTrue(IMAGES)
        for path in IMAGES:
            with self.subTest(image=path.name):
                root = ET.parse(path).getroot()
                self.assertEqual(root.get("role"), "img")
                self.assertTrue(root.get("aria-label"))
                self.assertEqual(root.findtext(f"{SVG}title"), root.get("aria-label"))


if __name__ == "__main__":
    unittest.main()
