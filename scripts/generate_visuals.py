"""Static cover and execution drawing, plus one weekly activity series."""
from html import escape
from theme_tokens import (FONT, GUTTER, RULE, RADIUS, BAR_STEP, CHART_HEIGHT,
                          WIDTH, THEMES)


def svg(w, h, ink, title, desc, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" font-family="{FONT}" fill="{ink.text}">
<title>{escape(title)}</title>
<desc>{escape(desc)}</desc>
<rect width="{w}" height="{h}" fill="{ink.paper}"/>
{body}
</svg>
"""


def label(x, y, size, value, color, weight=400, tracking=0):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{tracking}" fill="{color}">{escape(value)}</text>\n')


def hero(c, small):
    # A sequence of offset arch sections cut from the same folded sheet.
    planes = []
    for i in range(16):
        fill = c.accent if i == 8 else c.paper
        stroke = c.deep if i in (0, 8, 15) else c.accent
        planes.append(f'<path transform="translate({i*12} {-i*6})" fill="{fill}" '
                      f'stroke="{stroke}" stroke-width="2" d="M0 320V130a130 130 0 0 1 260 0v190l-65 32V130a65 65 0 0 0-130 0v158Z"/>')
    transform = "translate(485 110) scale(.43)" if small else "translate(940 126)"
    body = f'<g transform="{transform}">\n' + '\n'.join(planes) + '</g>\n'
    x = GUTTER if small else 2*GUTTER
    body += label(x, 46 if small else 54, 22 if small else 22,
                  "INDEPENDENT ENGINEERING   /   INDONESIA", c.deep, 600, 1)
    body += label(x, 140 if small else 170, 59 if small else 102, "Dandi Setiawan", c.text, 700, -1.5 if small else -2)
    body += label(x, 191 if small else 227, 29 if small else 39,
                  "Full-Stack Engineer & AI Engineer", c.text, 500, -0.6)
    for i, line in enumerate(("Building software.", "Engineering AI.")):
        body += label(x, (293 if small else 316) + 56*i, 49 if small else 55,
                      line, c.deep if i else c.text, 600, -1.6)
    if not small:
        body += label(x, 438, 28, "Designing and developing software systems,", c.muted)
        body += label(x, 475, 28, "intelligent applications, and useful digital products.", c.muted)
    return svg(720 if small else 1440, 385 if small else 510, c, "Dandi Setiawan",
               "Building software. Engineering AI. A blue section through a series of arches.", body)


def architecture(c):
    body = f'<path d="M48 103H758M304 103V175H402M460 91l14 12-14 12M660 91l14 12-14 12" fill="none" stroke="{c.accent}" stroke-width="{RULE}"/>'
    for x, title in [(48,"Plan"), (304,"Policy"), (551,"Run"), (758,"Verify")]:
        body += f'<circle cx="{x}" cy="103" r="9" fill="{c.accent}"/>'
        body += label(x-36, 71, 35, title, c.text, 600)
    body += label(324, 140, 29, "If required", c.deep)
    body += label(410, 184, 31, "Human approval", c.deep, 600)
    body += f'<path d="M668 174H698V143H551V116l-8 11m8-11 8 11" stroke="{c.accent}" stroke-width="{RULE}" fill="none"/>'
    return svg(WIDTH, 217, c, "AgentOS execution path",
               "Policy may block a step or require approval before execution. Results are verified.", body)


def chart(c, weeks):
    peak = max(1, max(weeks))
    bars = []
    for i, n in enumerate(weeks):
        h = max(2, round(CHART_HEIGHT*n/peak))
        bars.append(f'<rect x="{i*BAR_STEP+2}" y="{CHART_HEIGHT-h+4}" width="12" height="{h}" '
                    f'rx="{RADIUS}" fill="{c.accent if n else c.line}"/>')
    return svg(WIDTH, CHART_HEIGHT+8, c, "Weekly public contributions",
               f"Oldest to newest, peak {max(weeks)} in one week.", '\n'.join(bars))


def visuals(data, static=False):
    for theme, ink in THEMES.items():
        yield f"assets/analytics/activity-{theme}.svg", chart(ink, data["weeks"])
        if static:
            yield f"assets/hero/hero-{theme}.svg", hero(ink, False)
            yield f"assets/hero/compact-{theme}.svg", hero(ink, True)
            yield f"assets/architecture/agentos-{theme}.svg", architecture(ink)
