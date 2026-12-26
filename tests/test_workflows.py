"""Checks on the GitHub workflows. Run from the root: python3 -m unittest discover tests"""

import unittest
from pathlib import Path

WORKFLOWS = sorted((Path(__file__).resolve().parent.parent / ".github" / "workflows").glob("*.yml"))


class WorkflowsTest(unittest.TestCase):
    def test_every_workflow_limits_its_permissions(self):
        self.assertTrue(WORKFLOWS)
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                self.assertRegex(path.read_text(encoding="utf-8"), r"(?m)^permissions:\n  \S")


if __name__ == "__main__":
    unittest.main()
