"""Checks on the GitHub workflows. Run from the root: python3 -m unittest discover tests"""

import re
import unittest
from pathlib import Path

WORKFLOWS = sorted((Path(__file__).resolve().parent.parent / ".github" / "workflows").glob("*.yml"))


class WorkflowsTest(unittest.TestCase):
    def test_every_workflow_limits_its_permissions(self):
        self.assertTrue(WORKFLOWS)
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                self.assertRegex(path.read_text(encoding="utf-8"), r"(?m)^permissions:\n  \S")

    def test_every_job_has_a_time_limit(self):
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                jobs = path.read_text(encoding="utf-8").partition("\njobs:\n")[2]
                names = re.findall(r"(?m)^  ([\w-]+):$", jobs)
                self.assertTrue(names)
                self.assertEqual(len(re.findall(r"(?m)^    timeout-minutes: \d+", jobs)), len(names))

    def test_no_checkout_leaves_the_token_behind(self):
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                text = path.read_text(encoding="utf-8")
                checkouts = len(re.findall(r"uses: actions/checkout@", text))
                safe = len(re.findall(r"uses: actions/checkout@\S+\n +with:\n +persist-credentials: false", text))
                self.assertEqual(safe, checkouts)

    def test_no_workflow_runs_twice_at_once(self):
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                self.assertRegex(path.read_text(encoding="utf-8"), r"(?m)^concurrency:\n  group: \S")

    def test_every_action_is_used_at_a_released_version(self):
        # A branch such as @main could change under the workflow at any time
        for path in WORKFLOWS:
            for action in re.findall(r"uses: (\S+)", path.read_text(encoding="utf-8")):
                with self.subTest(workflow=path.name, action=action):
                    self.assertRegex(action, r"@(v\d+(\.\d+)*|[0-9a-f]{40})$")

    def test_pushes_and_pull_requests_watch_the_same_files(self):
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                filters = re.findall(r"(?m)^    paths: (.+)$", path.read_text(encoding="utf-8"))
                self.assertIn(len(filters), (0, 2))
                self.assertLessEqual(len(set(filters)), 1)

    def test_every_watched_path_exists(self):
        root = Path(__file__).resolve().parent.parent
        for path in WORKFLOWS:
            for paths in re.findall(r"(?m)^    paths: \[(.+)\]$", path.read_text(encoding="utf-8")):
                for watched in re.findall(r"'([^']+)'", paths):
                    with self.subTest(workflow=path.name, path=watched):
                        self.assertTrue((root / watched.replace("/**", "")).exists())

    def test_oldest_supported_python_is_tested(self):
        root = Path(__file__).resolve().parent.parent
        settings = (root / "pyproject.toml").read_text(encoding="utf-8")
        major, minor = re.search(r'target-version = "py(\d)(\d+)"', settings).groups()
        tests = (root / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
        self.assertIn(f"'{major}.{minor}'", re.search(r"python-version: \[(.+)\]", tests).group(1))
        self.assertIn(f"Python {major}.{minor} or newer", (root / "scripts" / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
