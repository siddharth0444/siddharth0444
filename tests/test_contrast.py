"""Tests for the contrast helper the image tests rely on. Run from the root: python3 -m unittest discover tests"""

import unittest

from tests.contrast import contrast


class ContrastTest(unittest.TestCase):
    def test_matches_known_values(self):
        self.assertAlmostEqual(contrast("#000000", "#FFFFFF"), 21)
        self.assertAlmostEqual(contrast("#38BDF8", "#38BDF8"), 1)
        # The well-known greys on either side of the 4.5 limit on white
        self.assertAlmostEqual(contrast("#767676", "#FFFFFF"), 4.54, places=2)
        self.assertAlmostEqual(contrast("#777777", "#FFFFFF"), 4.48, places=2)

    def test_order_does_not_matter(self):
        self.assertEqual(contrast("#0D1117", "#E6EDF3"), contrast("#E6EDF3", "#0D1117"))


if __name__ == "__main__":
    unittest.main()
