"""Editorial sections, with remote values limited to validated data fields."""
from datetime import date


def replace(content, key, body):
    start, end = f"<!-- {key}:start -->", f"<!-- {key}:end -->"
    if content.count(start) != 1 or content.count(end) != 1:
        raise ValueError(f"Missing or duplicate {key} marker")
    before, rest = content.split(start)
    _, after = rest.split(end)
    return before + start + "\n\n" + body.strip() + "\n\n" + end + after


def spotlight(data, config):
    registry = config["projects"]
    for day, title, url in data["journal"]:
        name = url.split("/")[4]
        if name not in registry or name == config["username"]:
            continue
        if config["spotlight"] and name != config["spotlight"]:
            continue
        project, category, intro = registry[name]
        status = title.split(" · ", 1)[1]
        return (f"> **[{project} · {status}]({url})** · {category} · {day}\n>\n"
                f"> {intro}\n\nSnapshot saved {data['refreshed']} · [Public activity](#engineering-activity)")
    raise ValueError("No verified spotlight milestone")


def render(content, data, config=None):
    if not config:
        raise ValueError("Missing project registry")
    content = replace(content, "signal", spotlight(data, config))
    lines = []
    for day, title, url in data["journal"][:5]:
        name = url.split("/")[4]
        project = config["projects"].get(name, [name])[0]
        kind = "" if "/releases/" in url else "Source update · "
        lines.append(f"- {date.fromisoformat(day):%d %b %Y} · [{project} · {kind}{title.split(' · ',1)[1]}]({url})")
    content = replace(content, "journal", "\n".join(lines))
    weeks = data["weeks"]
    total = sum(weeks)
    summary = f"""
**{total} contributions** over {data['active_days']} active days · {sum(data['commits'].values())} public commits

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/analytics/activity-dark.svg">
  <img width="100%" src="assets/analytics/activity-light.svg" alt="Cumulative contributions over 52 weeks, rising from zero to {total}.">
</picture>

Each step adds one week of public activity. The busiest week accounted for {max(weeks)} contributions.

[GitHub API snapshot](data/profile.json) · {data['start']} to {data['end']} UTC · Saved {data['refreshed']}

GitHub counts qualifying commits, issues, pull requests and reviews on public repositories. Active days include at least one such event. Private activity and repository creation are excluded.
"""
    return replace(content, "activity", summary)
