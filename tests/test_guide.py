"""Checks that the scripts guide keeps up with the repository. Run from the root: python3 -m unittest discover tests"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE = (ROOT / "scripts" / "README.md").read_text(encoding="utf-8")


class GuideTest(unittest.TestCase):
    def test_lists_every_script_and_how_to_run_it(self):
        scripts = {path.name for path in (ROOT / "scripts").glob("*.py")}
        self.assertTrue(scripts)
        self.assertEqual(set(re.findall(r"^\| `([^`]+)` \|", GUIDE, re.MULTILINE)), scripts)
        self.assertEqual(set(re.findall(r"^python3 scripts/(\S+)$", GUIDE, re.MULTILINE)), scripts)


if __name__ == "__main__":
    unittest.main()
