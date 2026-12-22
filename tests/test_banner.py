"""Tests for the README banner. Run from the repository root: python3 -m unittest discover tests"""

import unittest

from scripts import build_banner as banner


class FitTest(unittest.TestCase):
    def test_recovers_an_exact_line(self):
        intercept, slope, r2 = banner.fit([(x, 2 + 3 * x) for x in range(5)])
        self.assertAlmostEqual(intercept, 2)
        self.assertAlmostEqual(slope, 3)
        self.assertAlmostEqual(r2, 1)


if __name__ == "__main__":
    unittest.main()
