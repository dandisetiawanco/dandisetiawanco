"""Only one managed strip and two data captions belong to the synchronizer."""
import re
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
    display = "Zura" if name == "zura" else name
    content = replace(content,"signal",f"**Latest stable release** · [{display} {tag}]({url}) · {stamp[:10]}<br>"
                      f"\n[GitHub snapshot](data/profile.json) saved {data['refreshed']}")
    alt = (f"{sum(data['days'])} public contributions over 52 complete weeks, {data['active_days']} active days, "
           f"{len(data['repositories'])} owned public non-fork repositories and "
           f"{sum(data['release_counts'].values())} stable releases.")
    content, matches = re.subn(r'(src="assets/analytics/city-light.svg" alt=")[^"]*"', lambda m: m[1]+alt+'"', content)
    if matches != 1:
        raise ValueError("Expected one city image")
    counts = (f"<sub>Public GitHub contributions · {data['start']} to {data['end']} UTC · "
              "One tile per day. Taller towers represent more contributions.</sub>")
    content = replace(content,"counts",counts)
    legend = " · ".join(f"{name} {fraction:.1%}" for name,fraction in distribution(data))
    return replace(content,"languages",legend)
