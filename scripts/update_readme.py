"""Replace only the journal and activity copy."""
from datetime import date


def render(content, data):
    start, end = "<!-- live:start -->", "<!-- live:end -->"
    if content.count(start) != 1 or content.count(end) != 1:
        raise ValueError("Missing or duplicate live marker")
    before, rest = content.split(start)
    _, after = rest.split(end)
    lines = []
    for day, title, url in data["journal"]:
        title = title.replace("zura ·", "Zura ·").replace("velora-finance ·", "Velora Finance ·")
        lines.append(f"- {date.fromisoformat(day):%d %b %Y} · [{title}]({url})")
    commits = data["commits"]
    projects = sorted(((-v, k) for k, v in commits.items()
                       if k != "dandisetiawanco/dandisetiawanco"))
    leaders = " · ".join(f"{name.split('/')[-1]} ({-n})" for n, name in projects[:3])
    summary = f"""
## Engineering Activity

**{len(data['repositories'])} public repositories** · {sum(data['weeks'])} contributions · {sum(commits.values())} public commits · {data['active_days']} active days

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/analytics/activity-dark.svg">
  <img width="100%" src="assets/analytics/activity-light.svg" alt="Weekly public contributions from oldest to newest. Peak of {max(data['weeks'])} in one week.">
</picture>

Most project commits · {leaders or 'None in this period'}

Weekly totals from {data['start']} through {data['end']} UTC. GitHub counts qualifying public commits, issues, pull requests and reviews. Active days have at least one of these contributions. Repository count covers current owned public repositories excluding forks. Private activity and repository creation are excluded.

[GitHub API snapshot](data/profile.json) · Refreshed {data['refreshed']}
"""
    return before + start + "\n\n" + "\n".join(lines) + "\n" + summary + "\n" + end + after
