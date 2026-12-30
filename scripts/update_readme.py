"""Synchronize only the managed Engineering Activity captions, language breakdown, and snapshot strip."""

from __future__ import annotations

from html import escape
import re
from urllib.parse import quote

from generate_visuals import language_intelligence


def replace(content: str, key: str, body: str) -> str:
    start, end = f"<!-- {key}:start -->", f"<!-- {key}:end -->"
    if content.count(start) != 1 or content.count(end) != 1:
        raise ValueError(f"Missing or duplicate {key} marker")
    before, rest = content.split(start)
    _, after = rest.split(end)
    return before + start + "\n\n" + body.strip() + "\n\n" + end + after


def _md_escape(value: str) -> str:
    return re.sub(r"([\\`*_\[\]()<>#])", r"\\\1", value)


def render(content: str, data: dict, config: dict) -> str:
    owner = config["username"]
    langs = language_intelligence(data, owner=owner)
    total_contributions = data.get("total_contributions", sum(data["days"]))
    public_repos = data.get("public_repositories", len(data["repositories"]))
    total_repos = data.get("total_repositories", public_repos)
    active_repos = data.get("active_repositories", 0)
    stable_releases = sum(data["release_counts"].values())
    repo_scope = data.get("repository_scope", "public")

    # Preserve bottom signal strip format while reflecting refreshed timestamp and latest stable release
    latest = data.get("latest")
    if latest:
        stamp, name, tag, url = latest
        display = "Zura" if name == "zura" else _md_escape(name)
        signal_head = f"**Latest stable release** · [{display} {_md_escape(tag)}]({url}) · {stamp[:10]}<br>\n"
    else:
        signal_head = ""
    content = replace(
        content,
        "signal",
        f"{signal_head}[GitHub snapshot](data/profile.json) saved {data['refreshed']}",
    )

    # Update Engineering Activity 3D landscape image alt text
    city_alt = (
        f"{total_contributions} contributions over rolling 12 months ({data['start']} to {data['end']} UTC), "
        f"{data['active_days']} active days, {total_repos} total accessible repositories, "
        f"{public_repos} public repositories, {active_repos} active repositories in the last 90 days, "
        f"{stable_releases} stable releases, and {len(langs)} programming languages."
    )
    content, matches = re.subn(
        r'(src="assets/analytics/city-light\.svg" alt=")[^"]*"',
        lambda m: m[1] + escape(city_alt, quote=True) + '"',
        content,
    )
    if matches != 1:
        raise ValueError("Expected one city image")

    # Update Engineering Activity caption with transparent scope & last refresh timestamp
    if repo_scope == "accessible" and total_repos > public_repos:
        scope_note = (
            f"Repository scope: {total_repos} accessible owned repositories "
            f"({public_repos} public, {active_repos} active in the last 90 days); "
            "private repository names, code, and metadata are excluded."
        )
    else:
        scope_note = (
            f"Repository scope: {public_repos} public owned repositories "
            f"(public-only token access, {active_repos} active in the last 90 days)."
        )
    counts = (
        f"<sub>Rolling 12 months · {data['start']} to {data['end']} UTC · "
        f"One tile per day. Taller towers represent more contributions.<br>"
        f"{scope_note} Updated {data['refreshed']}.</sub>"
    )
    content = replace(content, "counts", counts)

    # Update Language Distribution SVG alt text
    lang_alt = (
        f"Automatic GitHub Linguist byte distribution across {len(langs)} detected languages "
        f"in owned public original non-archived repositories (excluding {owner} and empty repositories)."
    )
    content, lang_matches = re.subn(
        r'(src="assets/analytics/languages-light\.svg" alt=")[^"]*"',
        lambda m: m[1] + escape(lang_alt, quote=True) + '"',
        content,
    )
    if lang_matches != 1:
        raise ValueError("Expected one languages image")

    # Build expandable Repository Language Breakdown inside Engineering Activity
    active_lang_repos = sorted({repo for item in langs for repo, _ in item["repos"]})
    excluded_list = ", ".join(data.get("excluded_language_repositories", [owner]))
    lines = [
        (
            f"<sub>Computed automatically from GitHub Linguist bytes across {len(active_lang_repos)} "
            f"non-empty owned public original non-archived repositories (excluding forks and "
            f"<code>{escape(excluded_list)}</code>). Percentages reflect repository code bytes, "
            "not proficiency.</sub>"
        ),
        "",
        "<details>",
        (
            f"<summary>Repository language breakdown · {len(langs)} languages across "
            f"{len(active_lang_repos)} public repositories</summary>"
        ),
        "",
    ]
    for item in langs:
        repo_word = "repo" if item["repo_count"] == 1 else "repos"
        lines.append(f"**{_md_escape(item['name'])}** ({item['percent_label']} · {item['repo_count']} {repo_word})")
        lines.append("")
        for repo_name, _ in item["repos"]:
            repo_url = f"https://github.com/{quote(owner)}/{quote(repo_name)}"
            lines.append(f"- [{_md_escape(repo_name)}]({repo_url})")
        lines.append("")
    lines.append("</details>")

    return replace(content, "languages", "\n".join(lines))
