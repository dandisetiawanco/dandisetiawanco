"""Public-data instruments and reproducible static observatory artwork."""

from __future__ import annotations

from collections import Counter
import colorsys
import hashlib
from html import escape
from math import ceil, sqrt

from blueprint import architecture, practice
from instruments import SOCIAL, ecosystem, social
from portrait import cover
from theme_tokens import THEMES, gradient, svg, text

# Official GitHub Linguist language colors (github-linguist/linguist languages.yml)
LINGUIST_COLORS: dict[str, str] = {
    "Assembly": "#6E4C13",
    "Astro": "#FF5A03",
    "Batchfile": "#C1F12E",
    "Blade": "#F7523F",
    "C": "#555555",
    "C#": "#178600",
    "C++": "#F34B7D",
    "Clojure": "#DB5855",
    "CMake": "#DA3434",
    "CoffeeScript": "#244776",
    "CSS": "#663399",
    "CUDA": "#3A4E3A",
    "Cypher": "#34C0EB",
    "Dart": "#00B4AB",
    "Dockerfile": "#384D54",
    "Elixir": "#6E4A7E",
    "Elm": "#60B5CC",
    "Erlang": "#B83998",
    "F#": "#B845FC",
    "Fortran": "#4D41B1",
    "GLSL": "#5686A5",
    "Go": "#00ADD8",
    "GraphQL": "#E10098",
    "Groovy": "#4298B8",
    "Haskell": "#5E5086",
    "HCL": "#844FBA",
    "HTML": "#E34C26",
    "Java": "#B07219",
    "JavaScript": "#F1E05A",
    "Jinja": "#A52A22",
    "JSON": "#292929",
    "Julia": "#A270BA",
    "Jupyter Notebook": "#DA5B0B",
    "Kotlin": "#A97BFF",
    "Less": "#1D365D",
    "Lua": "#000080",
    "Makefile": "#427819",
    "Mako": "#7E858D",
    "Markdown": "#083FA1",
    "MATLAB": "#E16737",
    "MDX": "#FCB32C",
    "Nim": "#FFC200",
    "Nix": "#7E7EFF",
    "Objective-C": "#438EFF",
    "Objective-C++": "#6866FB",
    "OCaml": "#EF7A08",
    "Perl": "#0298C3",
    "PHP": "#4F5D95",
    "PLpgSQL": "#336790",
    "PowerShell": "#012456",
    "Prisma": "#0C344B",
    "Protocol Buffer": "#007ACC",
    "Pug": "#A86454",
    "Python": "#3572A5",
    "R": "#198CE7",
    "Ruby": "#701516",
    "Rust": "#DEA584",
    "Sass": "#A53B70",
    "Scala": "#C22D40",
    "SCSS": "#C6538C",
    "Shell": "#89E051",
    "Solidity": "#AA6746",
    "SQL": "#E38C00",
    "Svelte": "#FF3E00",
    "Swift": "#F05138",
    "TeX": "#3D6117",
    "TOML": "#9C4221",
    "TSQL": "#E38C00",
    "Twig": "#C1D026",
    "TypeScript": "#3178C6",
    "Verilog": "#B2B7F8",
    "VHDL": "#ADB2CB",
    "Vim Script": "#199F4B",
    "Vue": "#41B883",
    "WebAssembly": "#04133B",
    "WGSL": "#1A5E9A",
    "XML": "#0060AC",
    "YAML": "#CB171E",
    "Zig": "#EC915C",
}


def linguist_color(name: str) -> str:
    """Return official GitHub Linguist color or a deterministic high-contrast fallback."""
    if name in LINGUIST_COLORS:
        return LINGUIST_COLORS[name]
    digest = hashlib.sha256(name.encode("utf-8")).digest()
    hue = (digest[0] * 256 + digest[1]) / 65535.0
    sat = 0.56 + (digest[2] / 255.0) * 0.22
    lit = 0.44 + (digest[3] / 255.0) * 0.14
    r, g, b = colorsys.hls_to_rgb(hue, lit, sat)
    return f"#{round(r * 255):02X}{round(g * 255):02X}{round(b * 255):02X}"


def format_percent(fraction: float) -> str:
    pct = fraction * 100.0
    if pct >= 0.1:
        return f"{pct:.1f}%"
    if pct >= 0.01:
        return f"{pct:.2f}%"
    return "<0.01%"


def language_intelligence(data: dict, owner: str = "dandisetiawanco") -> list[dict]:
    """Aggregate Linguist byte totals and repository memberships dynamically.

    Filtering rules (consistent and documented):
    - Includes owned public original repositories (non-fork).
    - Excludes the profile README repository (`owner`) so generator code does not distort stats.
    - Excludes archived, disabled, and empty (0-byte) repositories.
    - Never restricts or hardcodes the set of supported languages.
    """
    excluded = {name.lower() for name in data.get("excluded_language_repositories", [owner])}
    meta = data.get("repository_meta", {})

    totals: Counter[str] = Counter()
    by_lang: dict[str, list[tuple[str, int]]] = {}

    for repo_name, sizes in sorted(data.get("languages", {}).items()):
        if repo_name.lower() in excluded:
            continue
        info = meta.get(repo_name, {})
        if info.get("fork") or info.get("archived") or info.get("disabled"):
            continue
        if not sizes:
            continue
        for lang, nbytes in sizes.items():
            if type(nbytes) is not int or nbytes <= 0:
                continue
            totals[lang] += nbytes
            by_lang.setdefault(lang, []).append((repo_name, nbytes))

    grand_total = sum(totals.values())
    if grand_total <= 0:
        return []

    entries: list[dict] = []
    for lang, nbytes in sorted(totals.items(), key=lambda item: (-item[1], item[0])):
        fraction = nbytes / grand_total
        repos = sorted(by_lang[lang], key=lambda item: (-item[1], item[0]))
        entries.append(
            {
                "name": lang,
                "bytes": nbytes,
                "fraction": fraction,
                "percent": round(fraction * 100.0, 4),
                "percent_label": format_percent(fraction),
                "repo_count": len(repos),
                "repos": repos,
                "color": linguist_color(lang),
            }
        )
    return entries


def distribution(d: dict) -> list[tuple[str, float]]:
    """Return full descending (language_name, byte_fraction) list summing to 1.0."""
    return [(item["name"], item["fraction"]) for item in language_intelligence(d)]


def height(n: int) -> int:
    return round(30 * sqrt(n)) if n else 0


def city(c, d: dict, motion: bool = False) -> str:
    days = d["days"]
    roof = max(40, max(height(n) + 22 - 11 * (25 - (i // 7) % 26 + i % 7 + 7 * (i // 182)) for i, n in enumerate(days)))
    art = "<defs>" + gradient("west", "E4FFFF 63BCFF 0866FF 95E4FF", 'x2="0" y2="1"')
    art += gradient("east", "38C7FF 0060D0 00398E 459DFF", 'x2=".2" y2="1"')
    art += gradient("top", "FFFFFF 81FAFF 267EFF")
    art += gradient("bed", f"{c.pool[1:]} {c.ground[1:]} {c.pool[1:]}")
    art += '</defs><g transform="scale(1 .70)">'
    if motion:
        art += """<style>
        @media (prefers-reduced-motion:no-preference) {
          .reflection {animation:light 14s ease-in-out infinite}
          @keyframes light {0%,36%,68%,100%{opacity:.12}52%{opacity:.62}}
        }</style>"""

    # Two adjoining 26-week districts (364 daily tiles). Painter order follows projected depth.
    cells = []
    for i, n in enumerate(days):
        week, day = divmod(i, 7)
        a, b = week % 26, day + 7 * (week // 26)
        cells.append((roof + 11 * (25 - a + b), 43 + 23 * (a + b), i, n))
    art += f'<path d="M20 {roof + 275}l598-286 322 154-598 286Z" fill="url(#bed)"/>'
    for y, x, i, n in sorted(cells):
        art += f'<path d="M{x} {y - 10}l21 10-21 10-21-10Z" fill="{c.pool}" fill-opacity=".36" stroke="{c.grid}" stroke-width="1.2"/>'
    for y, x, i, n in sorted(cells):
        if not n:
            continue
        h = height(n)
        art += f'''<g transform="translate({x} {y})">
<path d="M-20 0l20 10 20-10 19-9-22-8Z" fill="#0049C7" opacity=".24"/>
<path d="M-20 0l20 10v-{h}l-20-10Z" fill="url(#west)" fill-opacity=".69" stroke="#67C8FF"/>
<path d="M20 0L0 10v-{h}l20-10Z" fill="url(#east)" fill-opacity=".8" stroke="#348AFF"/>
<path d="M-20 -{h}l20-10 20 10-20 10Z" fill="url(#top)" stroke="#DEFFFF" stroke-width="2"/>
<path d="M0 10v-{h}M-16 -{h - 3}v{h // 2}M15 -{h - 4}v{h * 2 // 3}" stroke="white" opacity=".76" stroke-width="2"/>
<path d="M-19 -{h // 2}l19 10 19-10" stroke="#ABEFFF" fill="none" opacity=".55"/>
<path d="M-15 -{h}l15-7 15 7-15 7Z" fill="none" stroke="white" stroke-opacity=".6"/>
<path class="reflection" style="animation-delay:{x / 400:.2f}s" d="M-18 -{h - 1}l15 8v{h // 4}l-15 {h // 3}Z" fill="#E5FFFF" opacity=".18"/></g>'''
    art += "</g>"

    bottom = round((roof + 448) * 0.70)
    total_contributions = d.get("total_contributions", sum(days))
    public_repos = d.get("public_repositories", len(d["repositories"]))
    total_repos = d.get("total_repositories", public_repos)
    active_repos = d.get("active_repositories", 0)
    stable_releases = sum(d["release_counts"].values())
    lang_count = len(language_intelligence(d))

    # Row 1: 4 primary metrics across 962px
    primary = [
        ("contributions", total_contributions),
        ("active days", d["active_days"]),
        ("total repos", total_repos),
        ("public repos", public_repos),
    ]
    for i, (label, value) in enumerate(primary):
        x = 121 + i * 240
        if i:
            art += f'<path d="M{x - 120} {bottom + 8}v64" stroke="{c.grid}" stroke-width="1.8"/>'
        art += text(x, bottom + 38, 44, str(value), c.accent, 600, -1, True, "middle")
        art += text(x, bottom + 72, 25, label, c.ink, 500, -0.3, anchor="middle")

    # Subtle hairline separator between metric rows
    row2_top = bottom + 94
    art += f'<path d="M44 {row2_top}H918" stroke="{c.grid}" stroke-width="1.2" opacity=".68"/>'

    # Row 2: 3 companion metrics evenly balanced across 962px
    secondary = [
        ("active repos (90d)", active_repos),
        ("stable releases", stable_releases),
        ("languages", lang_count),
    ]
    for i, (label, value) in enumerate(secondary):
        x = 161 + i * 320
        if i:
            art += f'<path d="M{x - 160} {row2_top + 16}v58" stroke="{c.grid}" stroke-width="1.6"/>'
        art += text(x, row2_top + 46, 38, str(value), c.accent, 600, -1, True, "middle")
        art += text(x, row2_top + 76, 23, label, c.ink, 500, -0.3, anchor="middle")

    all_metrics = primary + secondary
    total_h = row2_top + 92
    return svg(
        962,
        total_h,
        "Engineering activity landscape",
        "364 daily tiles over rolling 12 months. " + ", ".join(f"{value} {label}" for label, value in all_metrics),
        art,
    )


def ribbon(c, d: dict) -> str:
    """Segmented horizontal Liquid Glass language bar + full multi-row legend."""
    langs = language_intelligence(d)
    is_dark = c.ground.upper() != "#FFFFFF"
    muted = "#A6BAD2" if is_dark else "#3B526E"
    bar_w = 860.0
    bar_y = 4
    bar_h = 16

    art = "<defs>"
    art += gradient("shine", "FFFFFF BDECEB FFFFFF", 'x2="0" y2="1"')
    art += f'<clipPath id="barClip"><rect x="0" y="{bar_y}" width="{bar_w:.0f}" height="{bar_h}" rx="8"/></clipPath>'
    art += "</defs>"

    # Segmented horizontal distribution bar with subtle Liquid Glass sheen
    art += '<g clip-path="url(#barClip)">'
    left = 0.0
    for item in langs:
        seg_w = round(bar_w * item["fraction"], 4)
        art += f'<rect x="{left:.4f}" y="{bar_y}" width="{max(seg_w, 0.5):.4f}" height="{bar_h}" fill="{item["color"]}"/>'
        left += seg_w
    art += f'<path d="M0 {bar_y + 2}H{bar_w:.0f}" stroke="white" stroke-width="2" opacity=".46"/>'
    art += f'<rect x="0" y="{bar_y + 1}" width="{bar_w:.0f}" height="7" fill="url(#shine)" opacity=".15"/>'
    art += "</g>"
    art += (
        f'<rect x="0.6" y="{bar_y + 0.6}" width="{bar_w - 1.2:.1f}" height="{bar_h - 1.2:.1f}" '
        f'rx="7.5" fill="none" stroke="{c.grid}" stroke-width="1.1" opacity=".65"/>'
    )

    # Compact multi-row legend displaying EVERY detected language with official color, % and repo count
    cols = 3
    col_w = 276
    col_gap = 16
    row_h = 30
    legend_top = bar_y + bar_h + 26
    rows = ceil(len(langs) / cols) if langs else 0

    for idx, item in enumerate(langs):
        row, col = divmod(idx, cols)
        x = col * (col_w + col_gap)
        y = legend_top + row * row_h

        swatch_stroke = "#FFFFFF" if is_dark else "#09182D"
        swatch_opacity = ".28" if is_dark else ".18"
        art += (
            f'<circle cx="{x + 6}" cy="{y - 5}" r="5.2" fill="{item["color"]}" '
            f'stroke="{swatch_stroke}" stroke-opacity="{swatch_opacity}" stroke-width="0.9"/>'
        )
        art += text(x + 19, y, 16, item["name"], c.ink, 600, -0.25)

        repo_word = "repo" if item["repo_count"] == 1 else "repos"
        stats_str = f'{item["percent_label"]} · {item["repo_count"]} {repo_word}'
        art += text(x + col_w - 2, y, 14.5, stats_str, muted, 500, -0.35, True, "end")

    total_h = legend_top + max(rows - 1, 0) * row_h + 14 if rows else bar_y + bar_h + 8
    desc = ", ".join(
        f'{item["name"]} {item["percent_label"]} ({item["repo_count"]} {"repo" if item["repo_count"] == 1 else "repos"})'
        for item in langs
    )
    return svg(
        860,
        total_h,
        "Repository language distribution by bytes",
        f"Automatic GitHub Linguist distribution across all detected languages: {desc}.",
        art,
    )


def visuals(data: dict, static: bool = False):
    for theme, c in THEMES.items():
        yield f"assets/analytics/city-{theme}.svg", city(c, data)
        yield f"assets/analytics/reflection-{theme}.svg", city(c, data, True)
        yield f"assets/analytics/languages-{theme}.svg", ribbon(c, data)
        if static:
            for small, stem in [(False, "hero"), (True, "compact")]:
                for motion, path in [(True, "motion"), (False, "hero")]:
                    yield f"assets/{path}/{stem}-{theme}.svg", cover(c, small, motion)
                layout = "stacked" if small else "columns"
                yield f"assets/systems/{layout}-{theme}.svg", ecosystem(c, small)
                for key, draw in [("architecture", architecture), ("practice", practice)]:
                    yield f"assets/engineering/{key}-{layout}-{theme}.svg", draw(c, small)
    if static:
        for name in SOCIAL:
            yield f"assets/social/{name}.svg", social(name)
