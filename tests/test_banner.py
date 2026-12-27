"""Tests for the README banner. Run from the repository root: python3 -m unittest discover tests"""

import random
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

from scripts import build_banner as banner
from tests.contrast import contrast

SVG = "{http://www.w3.org/2000/svg}"


class FitTest(unittest.TestCase):
    def test_recovers_an_exact_line(self):
        intercept, slope, r2 = banner.fit([(x, 2 + 3 * x) for x in range(5)])
        self.assertAlmostEqual(intercept, 2)
        self.assertAlmostEqual(slope, 3)
        self.assertAlmostEqual(r2, 1)

    def test_matches_a_worked_example(self):
        # Means 1 and 4/3, sxx 2, sxy 1, syy 2/3: slope 1/2, intercept 5/6, R squared 3/4
        intercept, slope, r2 = banner.fit([(0, 1), (1, 1), (2, 2)])
        self.assertAlmostEqual(intercept, 5 / 6)
        self.assertAlmostEqual(slope, 1 / 2)
        self.assertAlmostEqual(r2, 3 / 4)

    def test_refuses_points_that_have_no_fit(self):
        for points in ([], [(1, 1)], [(1, 1), (1, 2)], [(1, 1), (2, 1)]):
            with self.subTest(points=points), self.assertRaises(ValueError):
                banner.fit(points)


class SampleTest(unittest.TestCase):
    def test_same_seed_gives_the_same_points(self):
        first, second = (banner.sample(random.Random(banner.SEED)) for _ in range(2))
        self.assertEqual(first, second)
        self.assertEqual(len(first), banner.COUNT)

    def test_points_stay_inside_the_banner(self):
        for seed in range(50):
            for x, y in banner.sample(random.Random(seed)):
                self.assertTrue(banner.LEFT <= banner.px(x) <= banner.RIGHT)
                self.assertTrue(0 < banner.py(y) < banner.HEIGHT)

    def test_plot_area_maps_to_its_corners(self):
        # SVG's y axis points down, so 0 is at the bottom
        self.assertEqual((banner.px(0), banner.py(0)), (banner.LEFT, banner.BOTTOM))
        self.assertEqual((banner.px(1), banner.py(1)), (banner.RIGHT, banner.TOP))


class ImageTest(unittest.TestCase):
    def test_is_valid_svg_with_every_dot(self):
        root = ET.fromstring(banner.build())
        dots = [e for e in root.iter(f"{SVG}circle") if e.get("class") == "dot"]
        self.assertEqual(len(dots), banner.COUNT)

    def test_committed_image_is_up_to_date(self):
        self.assertEqual(banner.OUT.read_text(encoding="utf-8"), banner.build())

    def test_text_is_readable_on_every_part_of_the_background(self):
        image = banner.build()
        backgrounds = re.findall(r'stop-color="(#\w{6})"', image)
        self.assertTrue(backgrounds)
        for text in ET.fromstring(image).iter(f"{SVG}text"):
            for background in backgrounds:
                with self.subTest(text=text.text, background=background):
                    self.assertGreaterEqual(contrast(text.get("fill"), background), 4.5)

    def test_text_with_special_characters_stays_valid(self):
        with mock.patch.object(banner, "NAME", "R&D <Lab>"):
            root = ET.fromstring(banner.build())
        self.assertIn("R&D <Lab>", [e.text for e in root.iter(f"{SVG}text")])

    def test_fitted_line_stays_inside_the_banner(self):
        path = next(e for e in ET.fromstring(banner.build()).iter(f"{SVG}path") if e.get("class") == "line")
        x1, y1, x2, y2 = [float(number) for number in re.findall(r"[\d.-]+", path.get("d"))]
        self.assertEqual((x1, x2), (banner.LEFT, banner.RIGHT))
        for y in (y1, y2):
            self.assertTrue(0 < y < banner.HEIGHT)

    def test_printed_r_squared_is_the_real_one(self):
        *_, r2 = banner.fit(banner.sample(random.Random(banner.SEED)))
        texts = [e.text for e in ET.fromstring(banner.build()).iter(f"{SVG}text")]
        self.assertIn(f"R² = {r2:.2f}", texts)

    def test_every_dot_starts_inside_the_banner(self):
        for dot in ET.fromstring(banner.build()).iter(f"{SVG}circle"):
            dx, dy = [int(offset) for offset in re.findall(r"--[xy]:(-?\d+)px", dot.get("style"))]
            # The offsets are rounded to whole pixels, so allow one either way
            self.assertTrue(-1 <= float(dot.get("cx")) + dx <= banner.WIDTH + 1)
            self.assertTrue(-1 <= float(dot.get("cy")) + dy <= banner.HEIGHT + 1)

    def test_script_creates_the_folder_and_writes_the_image(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "assets" / "banner.svg"
            with mock.patch.object(banner, "OUT", out), redirect_stdout(StringIO()):
                banner.main()
            self.assertEqual(out.read_text(encoding="utf-8"), banner.build())

    def test_name_and_fields_end_before_the_plot(self):
        for text in ET.fromstring(banner.build()).iter(f"{SVG}text"):
            if text.get("class") == "r2":
                continue  # sits under the plot
            with self.subTest(text=text.text):
                # Letters in these fonts are about 0.6 of the font size wide, or less
                width = len(text.text) * 0.6 * float(text.get("font-size"))
                self.assertLess(float(text.get("x")) + width, banner.LEFT)

    def test_dots_use_every_colour(self):
        dots = ET.fromstring(banner.build()).iter(f"{SVG}circle")
        self.assertEqual({dot.get("fill") for dot in dots}, set(banner.COLORS))


if __name__ == "__main__":
    unittest.main()
