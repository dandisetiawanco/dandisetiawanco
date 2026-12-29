"""Only one managed strip and two data captions belong to the synchronizer."""
from generate_visuals import distribution


def replace(content, key, body):
    start, end = f"<!-- {key}:start -->", f"<!-- {key}:end -->"
    if content.count(start) != 1 or content.count(end) != 1:
        raise ValueError(f"Missing or duplicate {key} marker")
    before, rest = content.split(start)
    _, after = rest.split(end)
    return before + start + "\n\n" + body.strip() + "\n\n" + end + after


def render(content, data, config):
    stamp, name, tag, url = data["latest"]
    signal = (f"> Latest stable release · [{name} {tag}]({url}) · {stamp[:10]}\n"
              f">\n> {data['weeks'][-1]} contributions in the week ending {data['end']}\n"
              f">\n> [Public snapshot](data/profile.json) saved {data['refreshed']}")
    content = replace(content,"signal",signal)
    counts = (f"**{sum(data['days'])} public contributions** · {sum(data['commits'].values())} commit contributions · "
              f"{data['active_days']} active days\n\n"
              f"GitHub API · {data['start']} through {data['end']} UTC. "
              "Each tile is one day. Tower height follows the square root of the count. "
              "Includes public commits, issues, pull requests and reviews. Excludes private activity and repository creation.")
    content = replace(content,"counts",counts)
    languages = (f"{len(data['repositories'])} owned public repositories, excluding forks · "
                 f"{sum(data['release_counts'].values())} stable releases · "
                 f"Other languages {distribution(data)[-1][1]:.1%}")
    return replace(content,"languages",languages)
