"""Checks on the profile README that need no network. Run from the root: python3 -m unittest discover tests"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


class ReadmeTest(unittest.TestCase):
    def test_menu_links_point_to_real_sections(self):
        headings = re.findall(r"^#+ (.+)$", README, re.MULTILINE)
        anchors = {re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-") for heading in headings}
        anchors |= set(re.findall(r'<a id="([^"]+)"', README))
        links = set(re.findall(r'href="#([^"]+)"', README))
        self.assertTrue(links)
        self.assertEqual(links - anchors, set())

    def test_every_image_has_alt_text(self):
        # An empty alt is allowed: it marks an image as decoration
        images = re.findall(r"<img [^>]*>", README)
        self.assertTrue(images)
        self.assertEqual([image for image in images if " alt=" not in image], [])

    def test_images_from_this_repo_exist(self):
        paths = re.findall(r"siddharth0444/siddharth0444/main/([^\"\s]+)", README)
        self.assertTrue(paths)
        self.assertEqual([path for path in paths if not (ROOT / path).is_file()], [])


if __name__ == "__main__":
    unittest.main()
