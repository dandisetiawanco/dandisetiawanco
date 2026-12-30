import copy
import datetime as dt
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import generate_profile as profile
import github_api as api
from generate_visuals import city, distribution, height, language_intelligence, linguist_color, ribbon
from theme_tokens import THEMES
from update_readme import render


def _make_calendar_response(start: dt.date, counts_by_offset: dict[int, int], public_repos: int, accessible_repos: int):
    days = []
    for i in range(364):
        d = start + dt.timedelta(days=i)
        days.append({"date": str(d), "contributionCount": counts_by_offset.get(i, 0)})
    weeks = [{"contributionDays": days[i : i + 7]} for i in range(0, 364, 7)]
    return {
        "data": {
            "user": {
                "publicRepos": {"totalCount": public_repos},
                "accessibleRepos": {"totalCount": accessible_repos},
                "contributionsCollection": {
                    "contributionCalendar": {
                        "totalContributions": sum(counts_by_offset.values()),
                        "weeks": weeks,
                    },
                    "commitContributionsByRepository": [
                        {"repository": {"isPrivate": True, "nameWithOwner": "secret/private-repo"}},
                        {
                            "repository": {"isPrivate": False, "nameWithOwner": "a/b"},
                            "contributions": {
                                "pageInfo": {"hasNextPage": False},
                                "nodes": [{"occurredAt": f"{start + dt.timedelta(days=363)}T00:00:00Z", "commitCount": 3}],
                            },
                        },
                    ],
                },
            }
        }
    }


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
        for key, value in [("weeks", []), ("days", []), ("active_days", 400), ("repository_scope", "unknown")]:
            with self.assertRaises(ValueError):
                profile.validate(dict(self.data, **{key: value}))
        with self.assertRaises(ValueError):
            render("missing markers", self.data, self.config)

    def test_private_activity_excluded(self):
        end = dt.date(2026, 12, 30)
        start = end - dt.timedelta(days=363)
        result = _make_calendar_response(start, {363: 5, 360: 2}, public_repos=10, accessible_repos=14)
        with patch.object(api, "api_graphql", return_value=result):
            data = api.activity("a", "test", end)
            self.assertEqual(data["commits"], {"a/b": 3})
            self.assertNotIn("secret/private-repo", data["commits"])
            self.assertEqual(data["total_contributions"], 7)
            self.assertEqual(data["weeks"][-1], 7)
            self.assertEqual(data["active_days"], 2)
            self.assertEqual(data["total_repositories"], 14)

    def test_repository_pagination(self):
        page1 = [{"name": f"repo-{i:03d}", "private": False} for i in range(100)]
        page2 = [{"name": f"repo-{i:03d}", "private": False} for i in range(100, 112)]
        calls = []

        def fake_get(url, token):
            calls.append(url)
            return page1 if url.endswith("&page=1") else page2

        with patch.object(api, "api_get_json", side_effect=fake_get):
            repos = api.fetch_paginated_public_repos("dandisetiawanco", "token")
        self.assertEqual(len(repos), 112)
        self.assertEqual(len(calls), 2)

    def test_active_repositories_90_day_filter(self):
        fixed_now = dt.datetime(2026, 12, 30, 12, 0, tzinfo=dt.timezone.utc)
        cal = {
            "start": "2026-01-01",
            "end": "2026-12-30",
            "days": [0] * 363 + [5],
            "weeks": [0] * 51 + [5],
            "total_contributions": 5,
            "active_days": 1,
            "commits": {"dandisetiawanco/recent-repo": 2},
            "graphql_public_repositories": 5,
            "total_repositories": 5,
        }
        repo_list = [
            {"name": "recent-repo", "private": False, "fork": False, "archived": False, "disabled": False,
             "pushed_at": "2026-12-20T00:00:00Z", "owner": {"login": "dandisetiawanco"}},
            {"name": "stale-repo", "private": False, "fork": False, "archived": False, "disabled": False,
             "pushed_at": "2026-06-01T00:00:00Z", "owner": {"login": "dandisetiawanco"}},
            {"name": "archived-repo", "private": False, "fork": False, "archived": True, "disabled": False,
             "pushed_at": "2026-12-25T00:00:00Z", "owner": {"login": "dandisetiawanco"}},
            {"name": "forked-repo", "private": False, "fork": True, "archived": False, "disabled": False,
             "pushed_at": "2026-12-28T00:00:00Z", "owner": {"login": "dandisetiawanco"}},
            {"name": "dandisetiawanco", "private": False, "fork": False, "archived": False, "disabled": False,
             "pushed_at": "2026-12-30T06:00:00Z", "owner": {"login": "dandisetiawanco"}},
        ]

        def fake_get(url, token):
            if url.endswith("/users/dandisetiawanco"):
                return {"public_repos": 5}
            if "/languages" in url:
                return {"Go": 1200} if "recent-repo" in url else {"Python": 500}
            if "/releases" in url:
                return []
            raise AssertionError(url)

        class FrozenDatetime(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return fixed_now

        with patch.object(api, "activity", return_value=cal), \
             patch.object(api, "fetch_paginated_public_repos", return_value=repo_list), \
             patch.object(api, "api_get_json", side_effect=fake_get), \
             patch.object(api.dt, "datetime", FrozenDatetime):
            ds = api.fetch_profile_dataset({"username": "dandisetiawanco"})

        self.assertEqual(ds["public_repositories"], 5)
        self.assertEqual(ds["total_repositories"], 5)
        self.assertEqual(ds["repository_scope"], "public")
        # Only recent-repo and dandisetiawanco are original, non-archived, non-disabled, pushed within 90 days
        self.assertEqual(ds["active_repositories"], 2)
        self.assertNotIn("forked-repo", ds["repositories"])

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
        self.assertEqual(
            {a or b for a, b in refs},
            {str(p.relative_to(ROOT)) for p in (ROOT / "assets").rglob("*") if p.is_file()},
        )
        for path in (ROOT / "assets").rglob("*.svg"):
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
                self.assertTrue((ROOT / link).is_file(), link)

    def test_city(self):
        self.assertEqual(height(0), 0)
        self.assertEqual(height(4), 60)
        for theme in ("light", "dark"):
            city_svg = (ROOT / f"assets/analytics/city-{theme}.svg").read_text()
            self.assertEqual(city_svg.count("l21 10-21 10-21-10Z"), 364)
            self.assertEqual(city_svg.count('fill="url(#top)"'), self.data["active_days"])
            for label in ("contributions", "active days", "total repos", "public repos",
                          "active repos (90d)", "stable releases", "languages"):
                self.assertIn(label, city_svg)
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
        self.assertIn(f"{sum(self.data['days'])} contributions over rolling 12 months", self.readme)

    def test_closing(self):
        self.assertIn(self.data["latest"][3], self.readme)
        self.assertIn(self.data["refreshed"], self.readme)
        self.assertEqual(self.readme.count("## Engineering in Practice"), 1)
        self.assertEqual(self.readme.count("## Engineering Ecosystem"), 1)

    def test_languages_dynamic_and_complete(self):
        langs = language_intelligence(self.data)
        self.assertGreater(len(langs), 0)
        self.assertAlmostEqual(sum(item["fraction"] for item in langs), 1.0, places=6)
        self.assertAlmostEqual(sum(v for _, v in distribution(self.data)), 1.0, places=6)
        # Profile repo dandisetiawanco must be excluded from language repo memberships
        for item in langs:
            self.assertNotIn("dandisetiawanco", [r for r, _ in item["repos"]])
        # Every detected language appears in both light & dark SVG legend (no opaque Other bucket)
        for theme in ("light", "dark"):
            svg_txt = (ROOT / f"assets/analytics/languages-{theme}.svg").read_text()
            for item in langs:
                self.assertIn(item["name"], svg_txt)
        with self.assertRaises(ValueError):
            profile.validate(dict(self.data, languages={}))

    def test_fixture_new_go_and_rust_repositories_auto_detected(self):
        """Fixture test: adding new Go/Rust/Zig repos auto-updates languages, percentages, SVGs, and breakdown."""
        fixture = copy.deepcopy(self.data)
        # Start with a clean isolated synthetic repository set (no Go, no Rust, no Zig)
        fixture["repositories"] = ["alpha-app", "beta-api", "dandisetiawanco", "empty-repo", "legacy-archived"]
        fixture["public_repositories"] = 5
        fixture["total_repositories"] = 5
        fixture["repository_scope"] = "public"
        fixture["active_repositories"] = 2
        fixture["release_counts"] = {"alpha-app": 1, "beta-api": 0, "empty-repo": 0, "legacy-archived": 0}
        fixture["latest"] = [
            "2026-12-20T00:00:00Z",
            "alpha-app",
            "v1.0.0",
            "https://github.com/dandisetiawanco/alpha-app/releases/tag/v1.0.0",
        ]
        fixture["repository_meta"] = {
            "alpha-app": {"archived": False, "disabled": False, "fork": False, "pushed_at": "2026-12-20T00:00:00Z"},
            "beta-api": {"archived": False, "disabled": False, "fork": False, "pushed_at": "2026-12-15T00:00:00Z"},
            "dandisetiawanco": {"archived": False, "disabled": False, "fork": False, "pushed_at": "2026-12-25T00:00:00Z"},
            "empty-repo": {"archived": False, "disabled": False, "fork": False, "pushed_at": "2026-12-01T00:00:00Z"},
            "legacy-archived": {"archived": True, "disabled": False, "fork": False, "pushed_at": "2024-01-01T00:00:00Z"},
        }
        fixture["languages"] = {
            "alpha-app": {"TypeScript": 60000, "CSS": 10000},
            "beta-api": {"Python": 30000},
            "dandisetiawanco": {"Python": 999999},  # excluded profile repo must not distort stats
            "empty-repo": {},
            "legacy-archived": {"Ruby": 500000},  # archived repo must be excluded consistently
        }
        profile.validate(fixture)

        before = {item["name"]: item for item in language_intelligence(fixture)}
        self.assertEqual(set(before), {"TypeScript", "Python", "CSS"})
        self.assertAlmostEqual(before["TypeScript"]["fraction"], 0.60, places=6)
        self.assertAlmostEqual(before["Python"]["fraction"], 0.30, places=6)
        self.assertAlmostEqual(before["CSS"]["fraction"], 0.10, places=6)

        # Now add brand-new Go and Rust+Zig repositories with ZERO source code changes
        fixture["repositories"] = sorted(fixture["repositories"] + ["new-go-backend", "new-rust-engine"])
        fixture["public_repositories"] = 7
        fixture["total_repositories"] = 7
        fixture["active_repositories"] = 4
        fixture["release_counts"]["new-go-backend"] = 0
        fixture["release_counts"]["new-rust-engine"] = 0
        fixture["repository_meta"]["new-go-backend"] = {
            "archived": False, "disabled": False, "fork": False, "pushed_at": "2026-12-29T00:00:00Z",
        }
        fixture["repository_meta"]["new-rust-engine"] = {
            "archived": False, "disabled": False, "fork": False, "pushed_at": "2026-12-30T00:00:00Z",
        }
        fixture["languages"]["new-go-backend"] = {"Go": 60000}
        fixture["languages"]["new-rust-engine"] = {"Rust": 35000, "Zig": 5000}
        profile.validate(fixture)

        after = {item["name"]: item for item in language_intelligence(fixture)}
        self.assertEqual(set(after), {"TypeScript", "Go", "Rust", "Python", "CSS", "Zig"})
        # Total bytes doubled from 100,000 -> 200,000: TypeScript halves from 60% -> 30%, Go is 30%, Rust is 17.5%, Zig is 2.5%
        self.assertAlmostEqual(after["TypeScript"]["fraction"], 0.30, places=6)
        self.assertAlmostEqual(after["Go"]["fraction"], 0.30, places=6)
        self.assertAlmostEqual(after["Rust"]["fraction"], 0.175, places=6)
        self.assertAlmostEqual(after["Python"]["fraction"], 0.15, places=6)
        self.assertAlmostEqual(after["CSS"]["fraction"], 0.05, places=6)
        self.assertAlmostEqual(after["Zig"]["fraction"], 0.025, places=6)
        self.assertAlmostEqual(sum(x["fraction"] for x in after.values()), 1.0, places=6)

        # Verify SVGs and README breakdown reflect Go, Rust, Zig automatically
        svg_bar = ribbon(THEMES["light"], fixture)
        ET.fromstring(svg_bar)
        self.assertIn("Go", svg_bar)
        self.assertIn("Rust", svg_bar)
        self.assertIn("Zig", svg_bar)
        self.assertIn(linguist_color("Go"), svg_bar)
        self.assertIn(linguist_color("Rust"), svg_bar)

        city_svg = city(THEMES["dark"], fixture)
        ET.fromstring(city_svg)
        self.assertIn(">6<", city_svg)  # 6 detected languages

        rendered_md = render(self.readme, fixture, self.config)
        self.assertIn("https://github.com/dandisetiawanco/new-go-backend", rendered_md)
        self.assertIn("https://github.com/dandisetiawanco/new-rust-engine", rendered_md)
        self.assertIn("public-only token access", rendered_md)

    def test_scope_transparency_distinguishes_public_and_accessible(self):
        pub = copy.deepcopy(self.data)
        pub["public_repositories"] = len(pub["repositories"])
        pub["total_repositories"] = pub["public_repositories"]
        pub["repository_scope"] = "public"
        md_pub = render(self.readme, pub, self.config)
        self.assertIn("public-only token access", md_pub)

        acc = copy.deepcopy(pub)
        acc["total_repositories"] = pub["public_repositories"] + 12
        acc["repository_scope"] = "accessible"
        md_acc = render(self.readme, acc, self.config)
        self.assertIn(f"{acc['total_repositories']} accessible owned repositories", md_acc)
        self.assertIn("private repository names, code, and metadata are excluded", md_acc)

    def test_connections(self):
        links = re.findall(r'<a href="([^"]+)"><img width="\d+" src="assets/social/', self.readme)
        self.assertEqual(len(links), 5)
        self.assertEqual(len(set(links)), 5)
        self.assertNotIn("assets/projects/", self.readme)
        self.assertEqual(self.readme.count("prefers-reduced-motion: no-preference"), 6)

    def test_single_identity_and_portrait(self):
        self.assertEqual(self.readme.count("Dandi Setiawan"), 1)
        self.assertNotRegex(self.readme, "passport|assets/robot|assets/identity")
        self.assertEqual(self.readme.count("assets/social/"), 5)
        for folder in ("hero", "motion"):
            for name in ("hero-light.svg", "hero-dark.svg", "compact-light.svg", "compact-dark.svg"):
                text_svg = (ROOT / f"assets/{folder}/{name}").read_text()
                self.assertNotIn("active days", text_svg)
                self.assertNotIn("articulated arms", text_svg)
                self.assertNotIn("@keyframes blink", text_svg)
                self.assertIn("Programmatic ASCII and halftone portrait", text_svg)
                self.assertIn("ui-monospace", text_svg)

    def test_registry(self):
        items = json.loads((ROOT / "design/technology.json").read_text())
        icons = {i["icon"] for i in items}
        self.assertEqual(len(items), len(icons))
        self.assertEqual(icons - {"sql"}, {p.stem for p in (ROOT / "design/brands").glob("*.svg")})
        for i in items:
            self.assertTrue(i["url"].startswith("https://") and i["evidence"] and i["source"])
        hermes = next(i for i in items if i["icon"] == "hermes")
        self.assertEqual(hermes["usage"], "exploring")
        self.assertEqual(hermes["url"], "https://github.com/NousResearch/hermes-agent")
        for path in (ROOT / "assets/systems").glob("*.svg"):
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
        for path in (ROOT / "assets").rglob("*"):
            if path.is_file():
                self.assertLess(path.stat().st_size, 500000 if path.suffix == ".jpg" else 300000)
                if path.parent.name == "hero":
                    self.assertNotIn("@keyframes", path.read_text())
                if path.parent.name == "motion":
                    svg_txt = path.read_text()
                    self.assertIn("@keyframes orbit", svg_txt)
                    self.assertIn("@keyframes scan", svg_txt)
                    self.assertIn("@keyframes breathe", svg_txt)

    def test_public_files(self):
        pattern = re.compile(
            rb"gh[pousr]_[A-Za-z0-9]{30}|github_pat_[\w]{35}|AKIA[A-Z0-9]{16}|"
            rb"-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY|/Users/[\w.-]+/"
        )
        paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        for name in filter(None, paths):
            path = ROOT / name
            if path.is_file():
                self.assertIsNone(pattern.search(path.read_bytes()), name)
