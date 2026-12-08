#!/usr/bin/env python3
"""Main profile orchestrator: fetch public GitHub data, render SVGs, and update README."""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from generate_visuals import generate_all_visuals
from github_api import fetch_profile_dataset
from update_readme import update_readme

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "config" / "profile.json"
DATA_PATH = REPO_ROOT / "data" / "profile.json"
README_PATH = REPO_ROOT / "README.md"


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_outputs(repo_root: Path, svg_paths: list[Path], readme_path: Path) -> None:
    """Verify SVG CSP/dimension integrity and README link/marker hygiene."""
    for svg in svg_paths:
        text = svg.read_text(encoding="utf-8")
        root = ET.fromstring(text)
        w = root.attrib.get("width")
        h = root.attrib.get("height")
        vb = root.attrib.get("viewBox")
        if not (w and h and vb == f"0 0 {w} {h}"):
            raise ValueError(f"Invalid SVG dimensions/viewBox in {svg}: {vb} vs {w}x{h}")
        if re.search(r"<script|@import|<image|<foreignObject|onload=", text, re.I):
            raise ValueError(f"Disallowed CSP element or directive in {svg}")

    readme = readme_path.read_text(encoding="utf-8")
    for marker in ("FEATURED_PROJECTS", "RECENTLY_SHIPPED", "ANALYTICS_FOOTER"):
        if readme.count(f"<!-- DYNAMIC:{marker}:START -->") != 1 or readme.count(f"<!-- DYNAMIC:{marker}:END -->") != 1:
            raise ValueError(f"Invalid dynamic marker boundaries for {marker}")
    if "fetchpriority=" in readme:
        raise ValueError("Unsupported fetchpriority attribute found in README.md")
    for rel in re.findall(r"\./assets/[A-Za-z0-9_./-]+\.svg", readme):
        target = repo_root / rel
        if not target.exists() or target.name not in [p.name for p in target.parent.iterdir()]:
            raise ValueError(f"Missing or case-mismatched SVG asset referenced in README.md: {rel}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Refresh GitHub profile data, SVGs, and README.")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip GitHub API calls and render from existing data/profile.json.",
    )
    parser.add_argument(
        "--allow-fallback",
        action="store_true",
        help="Fall back to existing data/profile.json if live API refresh fails.",
    )
    args = parser.parse_args(argv)

    config = _load_json(CONFIG_PATH)

    dataset: dict[str, Any]
    if args.offline:
        if not DATA_PATH.exists():
            raise RuntimeError(f"Offline mode requested but {DATA_PATH} does not exist.")
        dataset = _load_json(DATA_PATH)
        print(f"Loaded cached dataset from {DATA_PATH.relative_to(REPO_ROOT)}")
    else:
        try:
            dataset = fetch_profile_dataset(config)
            DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
            DATA_PATH.write_text(json.dumps(dataset, indent=2) + "\n", encoding="utf-8")
            print(
                f"Fetched live GitHub dataset ({dataset['stats']['public_repos']} public repos, "
                f"{dataset['stats']['total_contributions']} contributions, source={dataset['token_source']})"
            )
        except Exception as exc:
            if args.allow_fallback and DATA_PATH.exists():
                print(f"Warning: live GitHub fetch failed ({exc}); using cached {DATA_PATH.name}.", file=sys.stderr)
                dataset = _load_json(DATA_PATH)
            else:
                raise

    written_svgs = generate_all_visuals(REPO_ROOT, config, dataset)
    print(f"Generated and XML-validated {len(written_svgs)} SVG assets.")

    changed = update_readme(README_PATH, config, dataset)
    print(f"README.md {'updated' if changed else 'already up to date'}.")

    validate_outputs(REPO_ROOT, written_svgs, README_PATH)
    print("Verified SVG CSP/dimensions and README asset links cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
