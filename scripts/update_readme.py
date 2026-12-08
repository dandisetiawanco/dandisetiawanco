"""Idempotent marker-based README updater preserving all curated prose."""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

from theme_tokens import resolve_stack_label


def _replace_managed_block(content: str, marker_key: str, replacement: str) -> str:
    start_tag = f"<!-- DYNAMIC:{marker_key}:START -->"
    end_tag = f"<!-- DYNAMIC:{marker_key}:END -->"
    pattern = re.compile(
        re.escape(start_tag) + r".*?" + re.escape(end_tag),
        flags=re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Missing managed README markers for {marker_key}")
    new_block = f"{start_tag}\n{replacement.strip()}\n{end_tag}"
    return pattern.sub(lambda _: new_block, content, count=1)


def _fmt_date(iso_ts: str) -> str:
    if not iso_ts or len(iso_ts) < 10:
        return "n/a"
    return iso_ts[:10]


def _clean_text(text: str) -> str:
    """Normalize whitespace and replace em dashes cleanly per anti-slop R-02."""
    clean = re.sub(r"\s*\u2014\s*", ": ", str(text or ""))
    clean = re.sub(r"\s+--\s+", ", ", clean).replace("|", "/")
    return " ".join(clean.split())


def _clean_sentence(text: str, max_len: int = 104) -> str:
    """Return a complete, non-ellipsized summary sentence within max_len."""
    clean = _clean_text(text)
    if not clean:
        return ""
    if len(clean) <= max_len:
        return clean if clean.endswith((".", "!", "?")) else f"{clean}."

    # Prefer the first complete sentence when it fits comfortably.
    first_sent = re.split(r"(?<=[.!?])\s+", clean, maxsplit=1)[0]
    if len(first_sent) <= max_len:
        return first_sent

    # Otherwise trim cleanly at the last clause/word boundary without dangling words.
    clipped = clean[: max_len - 1]
    if "," in clipped and clipped.rfind(",") >= max_len // 2:
        clipped = clipped[: clipped.rfind(",")]
    elif " " in clipped:
        clipped = clipped.rsplit(" ", 1)[0]
    dangling = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with"}
    words = clipped.rstrip(" ,;:-").split()
    while len(words) > 3 and words[-1].lower() in dangling:
        words.pop()
    result = " ".join(words).rstrip(" ,;:-")
    return result if result.endswith((".", "!", "?")) else f"{result}."


def _clean_commit_msg(text: str, max_len: int = 108) -> str:
    """Keep commit titles complete when concise; avoid mid-word ellipsis cuts."""
    clean = _clean_text(text)
    if len(clean) <= max_len:
        return clean
    clipped = clean[:max_len]
    if "," in clipped and clipped.rfind(",") >= max_len // 2:
        clipped = clipped[: clipped.rfind(",")]
    elif " " in clipped:
        clipped = clipped.rsplit(" ", 1)[0]
    dangling = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with"}
    words = clipped.rstrip(" ,;:-").split()
    while len(words) > 3 and words[-1].lower() in dangling:
        words.pop()
    return " ".join(words).rstrip(" ,;:-")


def _esc_html(text: str) -> str:
    return html.escape(_clean_text(text), quote=True)


def _domain_display(item: dict[str, Any]) -> str:
    if item.get("domain_display"):
        return str(item["domain_display"])
    raw = str(item.get("domain_label") or "")
    words = [w.upper() if w.lower() == "ai" else w.title() for w in raw.split()]
    return " ".join(words)


def _build_featured_block(config: dict[str, Any], data: dict[str, Any]) -> str:
    repo_map = {r["name"].lower(): r for r in data.get("repos", [])}
    featured = config.get("featured_projects", [])

    def repo_meta_html(item: dict[str, Any]) -> str:
        live = repo_map.get(item["repo"].lower(), {})
        url = live.get("url") or f"https://github.com/{config['username']}/{item['repo']}"
        pushed = _fmt_date(live.get("pushed_at", ""))
        lic = live.get("license") or ""
        domain = _domain_display(item)
        parts = [f'<a href="{url}"><strong>{_esc_html(item["display_name"])}</strong></a>']
        if item.get("status"):
            parts.append(_esc_html(item["status"]))
        if lic and lic != "NOASSERTION":
            parts.append(_esc_html(lic))
        if domain:
            parts.append(_esc_html(domain))
        if live.get("homepage"):
            parts.append(f'<a href="{live["homepage"]}">Live Demo</a>')
        if pushed != "n/a":
            parts.append(f"Updated {pushed}")
        stack_inline = " ".join(f"<code>{_esc_html(s)}</code>" for s in item["stack"])
        return (
            f"{' · '.join(parts)}<br />\n"
            f"        {_esc_html(item['summary'])}<br />\n"
            f"        {stack_inline}"
        )

    def picture_link(item: dict[str, Any], width: str, height: str) -> str:
        live = repo_map.get(item["repo"].lower(), {})
        url = live.get("url") or f"https://github.com/{config['username']}/{item['repo']}"
        slug = item["slug"]
        alt = _esc_html(f"{item['display_name']}: {item['summary']}")
        return (
            f'<a href="{url}">'
            f"<picture>"
            f'<source media="(prefers-color-scheme: dark)" srcset="./assets/projects/{slug}-dark.svg" />'
            f'<source media="(prefers-color-scheme: light)" srcset="./assets/projects/{slug}-light.svg" />'
            f'<img alt="{alt}" src="./assets/projects/{slug}-dark.svg" width="{width}" height="{height}" />'
            f"</picture>"
            f"</a>"
        )

    by_slug = {p["slug"]: p for p in featured}
    lines: list[str] = []

    if "agentos" in by_slug:
        item = by_slug["agentos"]
        live = repo_map.get(item["repo"].lower(), {})
        url = live.get("url") or f"https://github.com/{config['username']}/{item['repo']}"
        pushed = _fmt_date(live.get("pushed_at", ""))
        lic = live.get("license") or ""
        domain = _domain_display(item)
        parts = [f'<a href="{url}"><strong>{_esc_html(item["display_name"])}</strong></a>']
        if item.get("status"):
            parts.append(_esc_html(item["status"]))
        if lic and lic != "NOASSERTION":
            parts.append(_esc_html(lic))
        if domain:
            parts.append(_esc_html(domain))
        if live.get("homepage"):
            parts.append(f'<a href="{live["homepage"]}">Live Demo</a>')
        if pushed != "n/a":
            parts.append(f"Updated {pushed}")
        stack_inline = " ".join(f"<code>{_esc_html(s)}</code>" for s in item["stack"])
        lines.append(f'<div align="center">\n  {picture_link(item, "920", "268")}\n</div>\n')
        lines.append(
            "<p>\n"
            f"  {' · '.join(parts)}<br />\n"
            f"  {_esc_html(item['summary'])}<br />\n"
            f"  {stack_inline}\n"
            "</p>\n"
        )

    secondary_pairs = [
        ("omnidesk", "ledger"),
        ("talentos", "infraos"),
    ]
    rows_html: list[str] = []
    for left_slug, right_slug in secondary_pairs:
        if left_slug in by_slug and right_slug in by_slug:
            left = by_slug[left_slug]
            right = by_slug[right_slug]
            rows_html.append(
                "  <tr>\n"
                '    <td valign="top" width="50%">\n'
                f'      {picture_link(left, "448", "276")}\n'
                "      <p>\n"
                f"        {repo_meta_html(left)}\n"
                "      </p>\n"
                "    </td>\n"
                '    <td valign="top" width="50%">\n'
                f'      {picture_link(right, "448", "276")}\n'
                "      <p>\n"
                f"        {repo_meta_html(right)}\n"
                "      </p>\n"
                "    </td>\n"
                "  </tr>"
            )

    if rows_html:
        lines.append("<table>\n" + "\n".join(rows_html) + "\n</table>\n")

    supporting_rows: list[str] = []
    for sp in config.get("supporting_projects", []):
        live = repo_map.get(sp["repo"].lower())
        if not live:
            continue
        url = live["url"]
        live_demo = f' (<a href="{live["homepage"]}">Live</a>)' if live.get("homepage") else ""
        stack_tags = " ".join(f"<code>{_esc_html(t)}</code>" for t in sp["stack"])
        summary_text = _clean_sentence(sp["summary"], max_len=140)
        supporting_rows.append(
            f'    <li><a href="{url}"><strong>{_esc_html(sp["display_name"])}</strong></a>{live_demo}: '
            f"{_esc_html(summary_text)} {stack_tags}</li>"
        )

    if supporting_rows:
        lines.append(
            "<details>\n"
            "  <summary><strong>Additional Verified Public Repositories</strong></summary>\n"
            "  <ul>\n"
            + "\n".join(supporting_rows)
            + "\n  </ul>\n"
            "</details>"
        )

    return "\n".join(lines)


def _build_recently_shipped_block(config: dict[str, Any], data: dict[str, Any]) -> str:
    recent = data.get("recent_feed", [])
    releases = data.get("latest_releases", [])

    parts: list[str] = [
        '<div align="center">',
        "  <picture>",
        '    <source media="(prefers-color-scheme: dark)" srcset="./assets/analytics/recent-pulse-dark.svg" />',
        '    <source media="(prefers-color-scheme: light)" srcset="./assets/analytics/recent-pulse-light.svg" />',
        '    <img alt="Live public repository activity timeline across recently updated repositories" src="./assets/analytics/recent-pulse-dark.svg" width="920" height="118" />',
        "  </picture>",
        "</div>",
        "",
    ]

    if not recent:
        parts.append("_No recent public development activity recorded in this sync window._")
        return "\n".join(parts)

    parts.append("| Repository | Summary | Language | Latest Activity | Updated |")
    parts.append("| :--- | :--- | :--- | :--- | :--- |")

    curated_recent: dict[str, str] = {}
    for entry in config.get("featured_projects", []) + config.get("supporting_projects", []):
        key = str(entry.get("repo") or "").lower()
        curated_recent[key] = str(entry.get("recent_summary") or entry.get("summary") or "")
    for r_name, override in config.get("repo_overrides", {}).items():
        if override.get("recent_summary"):
            curated_recent[str(r_name).lower()] = str(override["recent_summary"])

    for repo in recent:
        name = repo["name"]
        url = repo["url"]
        curated = curated_recent.get(name.lower(), "")
        raw_desc = (repo.get("description") or "").strip()
        if curated:
            desc = _clean_sentence(curated, max_len=110)
        elif not raw_desc or raw_desc.isupper():
            desc = _clean_sentence(raw_desc.title() if raw_desc else "Public engineering repository.", max_len=110)
        else:
            desc = _clean_sentence(raw_desc, max_len=110)

        lang = resolve_stack_label(repo, config)

        commit = (repo.get("recent_commits") or [None])[0]
        release = repo.get("latest_release")
        if release and release.get("tag"):
            activity = f'[Release `{release["tag"]}`]({release["url"]})'
        elif commit:
            msg = _clean_commit_msg(commit["message"], max_len=108)
            activity = f'[`{commit["sha"]}`]({commit["url"]}) {msg}'
        else:
            activity = "Public repository update"

        updated = _fmt_date(repo.get("pushed_at") or repo.get("updated_at") or "")
        parts.append(f"| [**{name}**]({url}) | {desc} | `{lang}` | {activity} | `{updated}` |")

    if releases:
        rel_items = [
            f'[**{r["repo"]} {r["tag"]}**]({r["url"]}) (`{_fmt_date(r["published_at"])}`)'
            for r in releases[:3]
        ]
        parts.append("")
        parts.append(f"Latest public releases: {' · '.join(rel_items)}")

    return "\n".join(parts)


def _build_analytics_footer_block(data: dict[str, Any]) -> str:
    stats = data.get("stats", {})
    updated = _esc_html(data.get("generated_at_utc") or data.get("updated_date_utc") or "pending")
    return (
        f"<sub>Scope: public GitHub data across {stats.get('public_repos', 0)} owned non-fork repositories "
        f"({stats.get('total_contributions', 0)} trailing 52-week public contributions, "
        f"{stats.get('public_commits', 0)} public commits, {stats.get('total_stars', 0)} stars). "
        f"Private repository data is excluded. Last verified sync: <code>{updated}</code>.</sub>"
    )


def update_readme(readme_path: Path, config: dict[str, Any], data: dict[str, Any]) -> bool:
    """Update managed dynamic blocks in README.md and return True if content changed."""
    original = readme_path.read_text(encoding="utf-8")
    updated = original
    updated = _replace_managed_block(updated, "FEATURED_PROJECTS", _build_featured_block(config, data))
    updated = _replace_managed_block(updated, "RECENTLY_SHIPPED", _build_recently_shipped_block(config, data))
    updated = _replace_managed_block(updated, "ANALYTICS_FOOTER", _build_analytics_footer_block(data))

    if updated != original:
        readme_path.write_text(updated, encoding="utf-8")
        return True
    return False
