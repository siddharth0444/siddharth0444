"""Tests for the README banner. Run from the repository root: python3 -m unittest discover tests"""

import unittest

from scripts import build_banner as banner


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


if __name__ == "__main__":
    unittest.main()
