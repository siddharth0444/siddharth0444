"""Checks that apply to every image in assets/. Run from the root: python3 -m unittest discover tests"""

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts import build_banner, build_timeline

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

    def test_nothing_is_loaded_from_outside_the_image(self):
        # GitHub blocks scripts and outside files in images, so either would be missing on the profile
        for path in IMAGES:
            with self.subTest(image=path.name):
                text = path.read_text(encoding="utf-8")
                for blocked in ("<script", "<image", "<foreignObject", "href=", "@import", "url(http"):
                    self.assertNotIn(blocked, text)

    def test_size_matches_the_view_box(self):
        for path in IMAGES:
            with self.subTest(image=path.name):
                root = ET.parse(path).getroot()
                self.assertEqual(root.get("viewBox"), f"0 0 {root.get('width')} {root.get('height')}")

    def test_every_image_is_drawn_by_a_script(self):
        drawn = {build_banner.OUT.name} | {f"experience-{theme}.svg" for theme in build_timeline.THEMES}
        self.assertEqual({path.name for path in ASSETS.iterdir() if path.name != ".DS_Store"}, drawn)

    def test_ids_are_unique_and_every_reference_has_one(self):
        for path in IMAGES:
            with self.subTest(image=path.name):
                text = path.read_text(encoding="utf-8")
                ids = re.findall(r'\bid="([^"]+)"', text)
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(set(re.findall(r"url\(#([^)]+)\)", text)), set(ids))

    def test_every_animation_is_defined_and_used(self):
        for path in IMAGES:
            with self.subTest(image=path.name):
                text = path.read_text(encoding="utf-8")
                defined = set(re.findall(r"@keyframes (\w+)", text))
                self.assertTrue(defined)
                self.assertEqual(set(re.findall(r"animation: (\w+)", text)) - {"none"}, defined)

    def test_text_is_placed_inside_the_image(self):
        for path in IMAGES:
            root = ET.parse(path).getroot()
            for text in root.iter(f"{SVG}text"):
                with self.subTest(image=path.name, text=text.text):
                    self.assertTrue(0 < float(text.get("x")) < float(root.get("width")))
                    self.assertTrue(0 < float(text.get("y")) < float(root.get("height")))


if __name__ == "__main__":
    unittest.main()
