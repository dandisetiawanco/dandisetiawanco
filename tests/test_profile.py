import datetime as dt
from pathlib import Path
import re
import subprocess
import json
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import generate_profile as profile
import github_api as api
from update_readme import render
from generate_visuals import height, distribution


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "config/profile.json").read_text())
        self.data = profile.snapshot(True, False)
        self.readme = (ROOT / "README.md").read_text()

    def test_reproducible(self):
        for path, value in profile.build(self.data, True).items():
            self.assertEqual((ROOT / path).read_text(), value, path)
        self.assertFalse(any("systems" in path or "hero" in path for path in profile.build(self.data)))

    def test_fallback(self):
        with patch("sys.stderr"), patch.object(profile, "fetch_profile_dataset", side_effect=TimeoutError("offline")):
            self.assertEqual(profile.snapshot(False, True), self.data)
            with self.assertRaises(TimeoutError):
                profile.snapshot(False, False)

    def test_invalid_snapshot(self):
        for key, value in [("weeks", []), ("days", []), ("active_days", 400)]:
            with self.assertRaises(ValueError):
                profile.validate(dict(self.data, **{key: value}))
        with self.assertRaises(ValueError):
            render("missing markers", self.data, self.config)

    def test_private_activity_excluded(self):
        groups = {k+"ContributionsByRepository": [] for k in api.KINDS}
        groups["commitContributionsByRepository"] = [
            {"repository": {"isPrivate": True}},
            {"repository": {"isPrivate": False, "nameWithOwner": "a/b"},
             "contributions": {"pageInfo": {"hasNextPage": False}, "nodes": [
                 {"occurredAt": "2026-12-28T00:00:00Z", "commitCount": 3}]}}]
        result = {"data": {"user": {"contributionsCollection": groups}}}
        with patch.object(api, "api_graphql", return_value=result):
            data = api.activity("a", "test", dt.date(2026, 12, 28))
            self.assertEqual(data["commits"], {"a/b": 3})
            self.assertEqual(data["weeks"][-1], 3)
            self.assertEqual(data["active_days"], 1)

    def test_retry_bounds(self):
        with patch.object(api.time, "sleep"), patch.object(api.urllib.request, "urlopen") as fetch:
            url = "https://api.github.com/"
            fetch.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                api._request_with_retry(url, {})
            self.assertEqual(fetch.call_count, 3)
            fetch.side_effect = HTTPError(url, 403, "", {"X-RateLimit-Remaining": "0"}, None)
            with self.assertRaisesRegex(RuntimeError, "rate limit"):
                api._request_with_retry(url, {})
            self.assertEqual(fetch.call_count, 4)

    def test_assets(self):
        refs = set(re.findall(r'(?:srcset|src)="([^"]+)"|!\[[^\]]+\]\((assets/[^)]+)\)', self.readme))
        self.assertEqual({a or b for a, b in refs},
                         {str(p.relative_to(ROOT)) for p in (ROOT/"assets").rglob("*") if p.is_file()})
        for path in (ROOT/"assets").rglob("*.svg"):
            root = ET.parse(path).getroot()
            self.assertTrue(root.findtext("{*}title") and root.findtext("{*}desc"))
            self.assertEqual(root.get("viewBox"), f'0 0 {root.get("width")} {root.get("height")}')
            ids = [e.get("id") for e in root.iter() if e.get("id")]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertNotRegex(path.read_text(), r"<script|href=(?!\x22data:image/jpeg;base64,)|url\((?!#)|onload=")
            if "-light" in path.name:
                peer = path.with_name(path.name.replace("-light", "-dark"))
                self.assertEqual(root.get("viewBox"), ET.parse(peer).getroot().get("viewBox"))

    def test_links(self):
        self.assertEqual(self.readme.count("<picture>"), self.readme.count("</picture>"))
        self.assertEqual(self.readme.count("linkedin.com"), 1)
        self.assertEqual(self.readme.count("https://www.linkedin.com/in/dandisetiawan-co/"), 1)
        for link in re.findall(r"\]\(([^)]+)\)", self.readme):
            if link.startswith("https://github.com/dandisetiawanco/"):
                self.assertIn(link.split("/")[4], self.data["repositories"])
            elif not link.startswith(("https://", "mailto:", "#")):
                self.assertTrue((ROOT/link).is_file(), link)

    def test_city(self):
        self.assertEqual(height(0), 0)
        self.assertEqual(height(4), 60)
        for theme in ("light","dark"):
            city = (ROOT/f"assets/analytics/city-{theme}.svg").read_text()
            self.assertEqual(city.count("l21 10-21 10-21-10Z"), 364)
            self.assertEqual(city.count('fill="url(#top)"'), self.data["active_days"])
        broken = self.data["days"].copy()
        broken[10] += 1
        with self.assertRaises(ValueError):
            profile.validate(dict(self.data, days=broken))

    def test_city_motion_preserves_geometry(self):
        for theme in ("light", "dark"):
            paths = []
            for variant in ("city", "reflection"):
                asset = ROOT / f"assets/analytics/{variant}-{theme}.svg"
                tree = ET.parse(asset)
                paths.append([p.attrib for p in tree.iterfind(".//{*}path")])
                self.assertEqual(bool(tree.findtext(".//{*}style")), variant == "reflection")
            self.assertEqual(*paths)
        self.assertIn(f"{sum(self.data['days'])} public contributions", self.readme)

    def test_closing(self):
        self.assertIn(self.data["latest"][3], self.readme)
        self.assertIn(self.data["refreshed"], self.readme)
        self.assertEqual(self.readme.count("## Engineering in Practice"), 1)
        self.assertEqual(self.readme.count("## Engineering Ecosystem"), 1)

    def test_languages(self):
        self.assertAlmostEqual(sum(v for _,v in distribution(self.data)), 1)
        with self.assertRaises(ValueError):
            profile.validate(dict(self.data, languages={}))

    def test_connections(self):
        links = re.findall(r'<a href="([^"]+)"><img width="\d+" src="assets/social/',self.readme)
        self.assertEqual(len(links), 5)
        self.assertEqual(len(set(links)), 5)
        self.assertNotIn("assets/projects/", self.readme)
        self.assertEqual(self.readme.count("prefers-reduced-motion: no-preference"), 6)

    def test_single_identity(self):
        self.assertEqual(self.readme.count("Dandi Setiawan"), 1)
        self.assertNotRegex(self.readme, "passport|assets/robot|assets/identity")
        self.assertNotIn("active days", (ROOT/"assets/hero/hero-light.svg").read_text())
        self.assertEqual(self.readme.count("assets/social/"), 5)

    def test_registry(self):
        items = json.loads((ROOT/"design/technology.json").read_text())
        icons = {i["icon"] for i in items}
        self.assertEqual(len(items), len(icons))
        self.assertEqual(icons - {"sql"}, {p.stem for p in (ROOT/"design/brands").glob("*.svg")})
        for i in items:
            self.assertTrue(i["url"].startswith("https://") and i["evidence"] and i["source"])
        hermes = next(i for i in items if i["icon"]=="hermes")
        self.assertEqual(hermes["usage"], "exploring")
        self.assertEqual(hermes["url"], "https://github.com/NousResearch/hermes-agent")
        for path in (ROOT/"assets/systems").glob("*.svg"):
            self.assertIn("Hermes Agent", path.read_text())

    def test_timestamp_only(self):
        changed = dict(self.data, refreshed="2027-01-01 10:00 UTC")
        with patch.object(profile, "fetch_profile_dataset", return_value=changed):
            self.assertEqual(profile.snapshot(False, False), self.data)

    def test_partial_release_failure(self):
        counts = {name: 0 for name in self.data["release_counts"]}
        with patch.object(profile, "fetch_profile_dataset", return_value=dict(self.data, release_counts=counts)):
            with self.assertRaisesRegex(ValueError, "Invalid release"):
                profile.snapshot(False, False)

    def test_size_and_motion(self):
        for path in (ROOT/"assets").rglob("*"):
            if path.is_file():
                self.assertLess(path.stat().st_size, 500000 if path.suffix == ".jpg" else 300000)
                if path.parent.name == "hero":
                    self.assertNotIn("@keyframes", path.read_text())
                if path.parent.name == "motion":
                    self.assertIn("@keyframes blink", path.read_text())

    def test_public_files(self):
        pattern = re.compile(rb"gh[pousr]_[A-Za-z0-9]{30}|github_pat_[\w]{35}|AKIA[A-Z0-9]{16}|"
                             rb"-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY|/Users/[\w.-]+/")
        paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        for name in filter(None, paths):
            path = ROOT/name
            if path.is_file():
                self.assertIsNone(pattern.search(path.read_bytes()), name)
