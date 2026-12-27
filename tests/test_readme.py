"""Checks on the profile README that need no network. Run from the root: python3 -m unittest discover tests"""

import base64
import re
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

from scripts import build_banner, build_timeline

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


class TagChecker(HTMLParser):
    """Collects tags that are closed in the wrong order, or never."""

    VOID = {"br", "hr", "img", "source"}

    def __init__(self):
        super().__init__()
        self.open, self.wrong = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.open.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass  # closes itself

    def handle_endtag(self, tag):
        if self.open and self.open[-1] == tag:
            self.open.pop()
        else:
            self.wrong.append((tag, self.getpos()))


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

    def test_banner_alt_text_matches_the_banner(self):
        alt = re.search(r'assets/banner\.svg" alt="([^"]+)"', README).group(1)
        for text in (build_banner.NAME, *build_banner.FIELDS):
            self.assertIn(text, alt)

    def test_timeline_alt_text_covers_every_stop(self):
        alt = re.search(r'assets/experience-light\.svg" alt="([^"]+)"', README).group(1).lower()
        for year, title, detail, _ in build_timeline.STOPS[:-1]:
            role, company = detail.split(" · ")
            self.assertIn(f"{title} {role} at {company} in {year}".lower(), alt)
        year, title, *_ = build_timeline.STOPS[-1]
        self.assertIn(f"{title} {year}".lower(), alt)

    def test_certifications_run_from_newest_to_oldest(self):
        section = README.partition("## Certifications")[2].partition("\n## ")[0]
        dates = [datetime.strptime(d, "%b %Y") for d in re.findall(r"\| (\w{3} \d{4}) \|$", section, re.MULTILINE)]
        self.assertTrue(dates)
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_table_rows_have_as_many_cells_as_their_header(self):
        tables = re.findall(r"(?:^\|.*\|\n)+", README, re.MULTILINE)
        self.assertTrue(tables)
        for table in tables:
            header, *rows = table.splitlines()
            for row in rows:
                with self.subTest(row=row):
                    self.assertEqual(row.count("|"), header.count("|"))

    def test_links_and_images_use_https(self):
        self.assertEqual(re.findall(r"http://[^\s\")]+", README), [])

    def test_every_picture_has_a_dark_version_and_a_fallback(self):
        pictures = re.findall(r"<picture>.*?</picture>", README, re.DOTALL)
        self.assertTrue(pictures)
        for picture in pictures:
            with self.subTest(picture=picture):
                self.assertIn('media="(prefers-color-scheme: dark)"', picture)
                self.assertIn("<img ", picture)

    def test_html_tags_are_closed_in_order(self):
        checker = TagChecker()
        checker.feed(README)
        checker.close()
        self.assertEqual((checker.wrong, checker.open), ([], []))

    def test_anchors_are_unique(self):
        anchors = re.findall(r'<a id="([^"]+)"', README)
        self.assertTrue(anchors)
        self.assertEqual(len(anchors), len(set(anchors)))

    def test_contact_links_match_at_the_top_and_bottom(self):
        # Contact badges are the links wrapped around a badge image
        badge = r'<a href="([^"]+)"><img src="https://img\.shields\.io'
        top, _, bottom = README.partition("## Connect With Me")
        self.assertTrue(re.findall(badge, top))
        self.assertEqual(re.findall(badge, top), re.findall(badge, bottom))

    def test_email_badge_shows_the_address_it_opens(self):
        opened = set(re.findall(r'href="mailto:([^"]+)"', README))
        self.assertEqual(len(opened), 1)
        self.assertEqual(set(re.findall(r'alt="Email: ([^"]+)"', README)), opened)
        self.assertIn(f"Email-{opened.pop().replace('@', '%40')}-", README)

    def test_no_skill_is_listed_twice(self):
        section = README.partition("## Technical Skills")[2].partition("\n## ")[0]
        skills = re.findall(r'alt="([^"]+)"', section)
        self.assertTrue(skills)
        self.assertEqual(len(skills), len(set(skills)))

    def test_statistics_are_all_for_this_account(self):
        users = re.findall(r"[?&]user(?:name)?=([^&\"]+)", README)
        self.assertTrue(users)
        self.assertEqual(set(users), {"siddharth0444"})

    def test_dark_and_light_versions_show_the_same_picture(self):
        def neutral(url):
            # Drop what may differ: the theme's name and its colours
            url = re.sub(r"&(theme|background)=[^&]*", "", url)
            return re.sub(r"-(dark|light)?(?=\.svg)|(?<=snake)(?=\.svg)", "", url)

        pairs = re.findall(r'<source [^>]*srcset="([^"]+)"[^>]*>\s*<img src="([^"]+)"', README)
        self.assertEqual(len(pairs), README.count("<picture>"))
        for dark, light in pairs:
            with self.subTest(dark=dark):
                self.assertNotEqual(dark, light)
                self.assertEqual(neutral(dark), neutral(light))

    def test_skill_badges_show_the_skill_in_their_alt_text(self):
        section = README.partition("## Technical Skills")[2].partition("\n## ")[0]
        badges = re.findall(r'shields\.io/badge/([^?"]+)-\w+\?[^"]*" alt="([^"]+)"', section)
        self.assertEqual(len(badges), section.count("<img "))
        for label, alt in badges:
            with self.subTest(alt=alt):
                # Shields writes a space as _ and a dash as --
                self.assertEqual(unquote(label).replace("_", " ").replace("--", "-"), alt)

    def test_embedded_logos_are_valid_images(self):
        logos = re.findall(r"logo=data:image/svg%2bxml;base64,([^&\"]+)", README)
        self.assertTrue(logos)
        for logo in logos:
            root = ET.fromstring(base64.b64decode(unquote(logo), validate=True))
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")

    def test_about_section_mentions_every_internship_on_the_timeline(self):
        about = README.partition("## About Me")[2].partition("\n## ")[0]
        for year, title, detail, _ in build_timeline.STOPS[:-1]:
            with self.subTest(year=year, title=title):
                self.assertIn(title.lower(), about.lower())
                self.assertRegex(about, rf"{detail.split(' · ')[1]}[^()]*\({year}\b")

    def test_no_certification_is_dated_in_the_future(self):
        section = README.partition("## Certifications")[2].partition("\n## ")[0]
        dates = re.findall(r"\| (\w{3} \d{4}) \|$", section, re.MULTILINE)
        self.assertTrue(dates)
        for date in dates:
            with self.subTest(date=date):
                self.assertLessEqual(datetime.strptime(date, "%b %Y"), datetime.now())

    def test_every_project_links_to_its_own_repository(self):
        section = README.partition("**Highlights**")[2].partition("\n**")[0]
        rows = re.findall(r"^\| (?!Project |:--)(.+?) \|", section, re.MULTILINE)
        self.assertTrue(rows)
        links = [re.fullmatch(r"\[[^\]]+\]\(https://github\.com/siddharth0444/([\w-]+)\)", row) for row in rows]
        self.assertNotIn(None, links)
        self.assertEqual(len({link.group(1) for link in links}), len(rows))

    def test_portfolio_address_is_the_same_everywhere(self):
        addresses = re.findall(r"https://[\w-]*portfolio[\w-]*\.vercel\.app[^\s\")]*", README)
        self.assertGreater(len(addresses), 1)
        self.assertEqual(len(set(addresses)), 1)

    def test_only_the_divider_has_empty_alt_text(self):
        silent = re.findall(r'<img src="([^"]+)" alt=""', README)
        self.assertEqual([url for url in silent if "capsule-render.vercel.app" not in url], [])

    def test_headings_do_not_skip_a_level(self):
        # The banner stands in for the top heading, so sections start at level two
        level = 1
        for marks in re.findall(r"^(#+) ", README, re.MULTILINE):
            self.assertGreater(len(marks), 1)
            self.assertLessEqual(len(marks), level + 1)
            level = len(marks)


if __name__ == "__main__":
    unittest.main()
