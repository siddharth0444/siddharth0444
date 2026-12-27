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

    def test_explains_every_workflow(self):
        workflows = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
        self.assertTrue(workflows)
        for path in workflows:
            with self.subTest(workflow=path.name):
                name = re.search(r"^name: (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE).group(1)
                self.assertIn(f"`{name}`", GUIDE)


if __name__ == "__main__":
    unittest.main()
