"""Refresh public data, or use --offline --static for a reproducible full build."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import xml.etree.ElementTree as ET

from generate_visuals import visuals
from github_api import fetch_profile_dataset
from update_readme import render

ROOT = Path(__file__).resolve().parents[1]


def validate(data):
    weeks, commits = data["weeks"], data["commits"]
    span = dt.date.fromisoformat(data["end"]) - dt.date.fromisoformat(data["start"])
    dt.datetime.strptime(data["refreshed"], "%Y-%m-%d %H:%M UTC")
    if (len(weeks) != 52 or span.days != 363 or
            any(type(n) is not int or n < 0 for n in weeks + list(commits.values())) or
            not 0 <= data["active_days"] <= min(sum(weeks), 364) or
            sum(commits.values()) > sum(weeks) or not data["repositories"] or
            not sum(weeks)):
        raise ValueError("Invalid public snapshot")

    if "total_contributions" in data and data["total_contributions"] != sum(weeks):
        raise ValueError("Mismatched total_contributions")

    repos = data["repositories"]
    if repos != sorted(set(repos)) or any(not re.fullmatch(r"[\w.-]+", n) for n in repos):
        raise ValueError("Invalid repository list")

    public_repos = data.get("public_repositories", len(repos))
    total_repos = data.get("total_repositories", public_repos)
    active_repos = data.get("active_repositories", 0)
    scope = data.get("repository_scope", "public")
    if (type(public_repos) is not int or public_repos < len(repos) or
            type(total_repos) is not int or total_repos < public_repos or
            type(active_repos) is not int or not 0 <= active_repos <= len(repos) or
            scope not in ("public", "accessible")):
        raise ValueError("Invalid repository counts or scope")

    if "repository_meta" in data:
        meta = data["repository_meta"]
        if not isinstance(meta, dict) or set(meta) != set(repos):
            raise ValueError("Invalid repository metadata map")
        for item in meta.values():
            if (not isinstance(item, dict) or
                    type(item.get("archived")) is not bool or
                    type(item.get("disabled")) is not bool or
                    type(item.get("fork")) is not bool or
                    not isinstance(item.get("pushed_at", ""), str)):
                raise ValueError("Invalid repository metadata entry")

    counts = data["release_counts"]
    if set(counts) != set(repos) - {"dandisetiawanco"} or any(
            type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("Invalid release sample")

    days = data["days"]
    if (len(days) != 364 or any(type(n) is not int or n < 0 for n in days)
            or sum(bool(n) for n in days) != data["active_days"]
            or [sum(days[i:i+7]) for i in range(0, 364, 7)] != weeks):
        raise ValueError("Invalid public calendar")

    languages = data["languages"]
    if set(languages) != set(repos) or not any(languages.values()):
        raise ValueError("Missing language data")
    for sizes in languages.values():
        if not isinstance(sizes, dict) or any(type(n) is not int or n <= 0 for n in sizes.values()):
            raise ValueError("Invalid language byte count")

    latest = data["latest"]
    if latest is not None:
        stamp, repo, tag, url = latest
        dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if (not counts.get(repo) or not re.fullmatch(r"[\w.-]+", tag)
                or url != f"https://github.com/dandisetiawanco/{repo}/releases/tag/{tag}"):
            raise ValueError("Invalid release")
    elif sum(counts.values()) > 0:
        raise ValueError("Missing latest release")

    for name in commits:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", name):
            raise ValueError("Invalid project name")


def snapshot(offline, fallback):
    if not offline:
        try:
            data = fetch_profile_dataset(json.loads((ROOT / "config/profile.json").read_text()))
            validate(data)
            old = json.loads((ROOT / "data/profile.json").read_text())
            for name, sizes in old.get("languages", {}).items():
                if sizes and name in data["repositories"] and not data["languages"][name]:
                    raise ValueError(f"Missing language bytes for {name}")
            for name, n in old.get("release_counts", {}).items():
                if n and name in data["repositories"] and not data["release_counts"].get(name):
                    raise ValueError(f"Unexpected empty release list for {name}")
            if sum(old["weeks"]) and not sum(data["weeks"]):
                raise ValueError("Unexpected empty contribution series")
            if dict(old, refreshed=data["refreshed"]) == data:
                return old
            return data
        except Exception as error:
            if not fallback:
                raise
            print(f"::warning::Refresh failed ({error}). Keeping last verified snapshot.", file=sys.stderr)
    data = json.loads((ROOT / "data/profile.json").read_text())
    validate(data)
    return data


def write(path, value):
    if path.exists() and path.read_text() == value:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as tmp:
        tmp.write(value)
    os.chmod(tmp.name, 0o644)
    os.replace(tmp.name, path)


def build(data, static=False):
    validate(data)
    files = dict(visuals(data, static))
    for content in files.values():
        ET.fromstring(content)
    if static:
        registry = json.loads((ROOT / "design/technology.json").read_text())
        guide = ["# Engineering technology guide", "",
                 "Each entry links to its documentation or project. Context identifies how it was used or explored.", ""]
        category = None
        for index, item in enumerate(registry):
            if category != item["category"]:
                category = item["category"]
                guide.extend([f"## {category}", ""])
            guide.append(f"- [{item['name']}]({item['url']}) · {item['usage'].capitalize()} · {item['evidence']}")
            if item == registry[-1] or registry[index + 1]["category"] != category:
                guide.append("")
        files["design/README.md"] = "\n".join(guide)
    files["README.md"] = render((ROOT / "README.md").read_text(), data, json.loads((ROOT / "config/profile.json").read_text()))
    files["data/profile.json"] = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("offline", "static", "allow-fallback"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    for path, content in build(snapshot(args.offline, args.allow_fallback), args.static).items():
        write(ROOT / path, content)
