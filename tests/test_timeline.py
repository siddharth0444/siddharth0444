"""Tests for the Experience timeline. Run from the repository root: python3 -m unittest discover tests"""

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

from scripts import build_timeline as timeline
from tests.contrast import contrast

SVG = "{http://www.w3.org/2000/svg}"


class TimelineTest(unittest.TestCase):
    def test_every_theme_shows_every_stop(self):
        for theme in timeline.THEMES:
            with self.subTest(theme=theme):
                texts = [e.text for e in ET.fromstring(timeline.build(theme)).iter(f"{SVG}text")]
                self.assertEqual(texts, [text for stop in timeline.STOPS for text in stop[:3]])

    def test_stops_are_centred_in_the_image(self):
        xs = sorted({float(e.get("x")) for e in ET.fromstring(timeline.build("dark")).iter(f"{SVG}text")})
        self.assertEqual(len(xs), len(timeline.STOPS))
        self.assertAlmostEqual(xs[0], timeline.WIDTH - xs[-1], delta=len(timeline.STOPS))

    def test_committed_images_are_up_to_date(self):
        for theme in timeline.THEMES:
            with self.subTest(theme=theme):
                committed = (timeline.ASSETS / f"experience-{theme}.svg").read_text(encoding="utf-8")
                self.assertEqual(committed, timeline.build(theme))

    def test_refuses_a_timeline_with_one_stop(self):
        with mock.patch.object(timeline, "STOPS", timeline.STOPS[:1]), self.assertRaises(ValueError):
            timeline.build("dark")

    def test_stops_run_from_oldest_to_now(self):
        *years, last = [stop.year for stop in timeline.STOPS]
        self.assertEqual(years, sorted(years))
        self.assertEqual(last, "Now")

    def test_text_is_readable_on_the_page(self):
        for name, theme in timeline.THEMES.items():
            for text in ET.fromstring(timeline.build(name)).iter(f"{SVG}text"):
                with self.subTest(theme=name, text=text.text):
                    self.assertGreaterEqual(contrast(text.get("fill"), theme["page"]), 4.5)

    def test_text_with_special_characters_stays_valid(self):
        stops = [timeline.Stop("2023", "R&D", "Intern <remote>", "#F472B6"), *timeline.STOPS[1:]]
        with mock.patch.object(timeline, "STOPS", stops):
            texts = [e.text for e in ET.fromstring(timeline.build("dark")).iter(f"{SVG}text")]
        self.assertEqual(texts[:3], ["2023", "R&D", "Intern <remote>"])

    def test_label_follows_the_stops(self):
        with mock.patch.object(timeline, "STOPS", timeline.STOPS[1:]):
            root = ET.fromstring(timeline.build("dark"))
        self.assertEqual(root.get("aria-label"), "Experience timeline, 2024 to now")

    def test_unknown_theme_names_the_ones_that_exist(self):
        with self.assertRaisesRegex(ValueError, "dark, light"):
            timeline.build("sepia")

    def test_script_creates_the_folder_and_writes_every_theme(self):
        with tempfile.TemporaryDirectory() as folder:
            assets = Path(folder) / "assets"
            with mock.patch.object(timeline, "ASSETS", assets), redirect_stdout(StringIO()):
                timeline.main()
            written = {path.name: path.read_text(encoding="utf-8") for path in assets.iterdir()}
        self.assertEqual(written, {f"experience-{theme}.svg": timeline.build(theme) for theme in timeline.THEMES})

    def test_stops_pulse_in_order_while_the_light_travels(self):
        rings = [e for e in ET.fromstring(timeline.build("dark")).iter(f"{SVG}circle") if e.get("class") == "ring"]
        delays = [float(re.search(r"animation-delay:([\d.]+)s", ring.get("style")).group(1)) for ring in rings]
        self.assertEqual(len(delays), len(timeline.STOPS) - 1)
        self.assertEqual(delays, sorted(set(delays)))
        self.assertEqual(delays[0], 0)
        self.assertLess(delays[-1], timeline.LOOP * timeline.TRAVEL)

    def test_only_the_last_stop_is_drawn_as_now(self):
        for name, theme in timeline.THEMES.items():
            with self.subTest(theme=name):
                circles = list(ET.fromstring(timeline.build(name)).iter(f"{SVG}circle"))
                self.assertEqual([e.get("stroke") for e in circles if e.get("class") == "beat"], [timeline.STOPS[-1].color])
                hollow = [e.get("stroke") for e in circles if e.get("fill") == theme["page"]]
                self.assertEqual(hollow, [timeline.STOPS[-1].color])

    def test_line_takes_the_colour_of_every_stop_in_order(self):
        gradient = list(ET.fromstring(timeline.build("dark")).iter(f"{SVG}stop"))
        self.assertEqual([e.get("stop-color") for e in gradient], [stop.color for stop in timeline.STOPS])
        self.assertEqual((float(gradient[0].get("offset")), float(gradient[-1].get("offset"))), (0, 1))

    def test_there_is_room_for_another_stop(self):
        stops = [timeline.Stop("2022", "Student", "BTech · JECRC", "#A78BFA"), *timeline.STOPS]
        step = timeline.WIDTH // len(stops)
        with mock.patch.object(timeline, "STOPS", stops):
            xs = sorted({float(e.get("x")) for e in ET.fromstring(timeline.build("dark")).iter(f"{SVG}text")})
        self.assertEqual(len(xs), len(stops))
        self.assertGreater(xs[0], 0)
        self.assertLess(xs[-1], timeline.WIDTH)
        self.assertEqual({after - before for before, after in zip(xs, xs[1:])}, {step})

    def test_text_does_not_run_into_the_next_stop(self):
        step = timeline.WIDTH / len(timeline.STOPS)
        for text in ET.fromstring(timeline.build("dark")).iter(f"{SVG}text"):
            with self.subTest(text=text.text):
                # Letters in these fonts are about 0.6 of the font size wide, or less
                self.assertLess(len(text.text) * 0.6 * float(text.get("font-size")), step)

    def test_every_theme_sets_the_same_colours(self):
        dark, light = timeline.THEMES["dark"], timeline.THEMES["light"]
        self.assertEqual(dark.keys(), light.keys())
        for theme in (dark, light):
            for color in theme.values():
                self.assertRegex(color, r"^#[0-9A-F]{6}$")

    def test_every_stop_has_its_own_colour(self):
        colors = [stop.color for stop in timeline.STOPS]
        self.assertEqual(len(colors), len(set(colors)))


if __name__ == "__main__":
    unittest.main()
