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
    display = "Zura" if name == "zura" else name
    content = replace(content,"signal",f"Latest stable release · [{display} {tag}]({url}) · {stamp[:10]}")
    counts = (f"{len(data['repositories'])} public repositories · {sum(data['release_counts'].values())} stable releases "
              "· Flat tiles mark quiet days. Taller towers mean more contributions.\n\n"
              f"<sub>[Public GitHub snapshot](data/profile.json) · {data['start']} to {data['end']} "
              f"· Saved {data['refreshed']}</sub>")
    content = replace(content,"counts",counts)
    legend = " · ".join(f"{name} {fraction:.1%}" for name,fraction in distribution(data))
    return replace(content,"languages",legend)
