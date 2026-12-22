"""Every animated image must hold still for people who ask their system for less motion."""

import re
import unittest
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"


class ReducedMotionTest(unittest.TestCase):
    def test_every_animated_class_is_switched_off(self):
        for path in sorted(ASSETS.glob("*.svg")):
            with self.subTest(image=path.name):
                before, _, reduced = path.read_text(encoding="utf-8").partition("@media (prefers-reduced-motion: reduce)")
                rules = re.findall(r"^\s*((?:\.\w+(?:, )?)+) {[^}]*animation:", before, re.MULTILINE)
                animated = {name for rule in rules for name in re.findall(r"\.(\w+)", rule)}
                stopped = set(re.findall(r"\.(\w+)", reduced.partition("{ animation: none; }")[0]))
                self.assertTrue(animated)
                self.assertEqual(animated, stopped)


if __name__ == "__main__":
    unittest.main()
