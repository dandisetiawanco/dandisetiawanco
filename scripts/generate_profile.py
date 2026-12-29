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
            len(data["journal"]) < 5):
        raise ValueError("Invalid public snapshot")
    repos = data["repositories"]
    if repos != sorted(set(repos)) or any(not re.fullmatch(r"[\w.-]+", n) for n in repos):
        raise ValueError("Invalid repository list")
    counts = data["release_counts"]
    if set(counts) != set(repos) - {"dandisetiawanco"} or any(
            type(n) is not int or not 0 <= n <= 5 for n in counts.values()):
        raise ValueError("Invalid release sample")
    if data["journal"] != sorted(data["journal"], reverse=True):
        raise ValueError("Unsorted journal")
    for name in commits:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", name):
            raise ValueError("Invalid project name")
    for day, title, url in data["journal"]:
        dt.date.fromisoformat(day)
        if " · " not in title or not re.fullmatch(r"[\w .·-]+", title) or not re.fullmatch(
                r"https://github.com/dandisetiawanco/[\w.-]+/(commit/[a-f0-9]{40}|releases/tag/[\w.-]+)", url):
            raise ValueError("Invalid journal entry")
        if url.split("/")[4] not in counts:
            raise ValueError("Non-project journal entry")


def snapshot(offline, fallback):
    if not offline:
        try:
            data = fetch_profile_dataset(json.loads((ROOT / "config/profile.json").read_text()))
            validate(data)
            old = json.loads((ROOT / "data/profile.json").read_text())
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
