"""Build the optical mark, cover, execution path and cumulative activity plot."""
from html import escape
from theme_tokens import (THEMES, DISPLAY, TECH, DEPTH, GLEAM_SECONDS, MARGIN,
                          PLOT, RIM, SILVER, BLUE)


def svg(w, h, title, desc, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" font-family='{DISPLAY}'>
<title>{escape(title)}</title>
<desc>{escape(desc)}</desc>
{body}
</svg>
"""


def text(x, y, s, value, color, weight=400, tracking=0, tech=False):
    font = f' font-family="{TECH}"' if tech else ""
    return (f'<text x="{x}" y="{y}" font-size="{s}" fill="{color}" font-weight="{weight}" '
            f'letter-spacing="{tracking}"{font}>{escape(value)}</text>\n')


def gradient(name, colors, reverse=False):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.3f}" stop-color="{color}"/>'
                    for i, color in enumerate(colors))
    return f'<linearGradient id="{name}" x2="{int(not reverse)}" x1="{int(reverse)}" y2="1">{stops}</linearGradient>\n'


# The S crosses the open counter of the D. Separate front and rear facets
# let the two letterforms share a highlight without sharing a silhouette.
D = "M0 0H130A160 160 0 0 1 130 320H0V258H130A98 98 0 0 0 130 62H62V234H0Z"
S = "M372 93H145a68 68 0 0 0 0 136h109a14 14 0 0 1 0 28H127v63h127a77 77 0 0 0 0-154H145a6 6 0 0 1 0-12h227Z"


def sculpture(c, motion):
    body = '<defs>' + gradient("silver", c.face) + gradient("bevel", c.bevel, True)
    body += gradient("blue", ("#002D98", BLUE, "#75CFFF", BLUE, "#002C91"), True)
    body += gradient("ice", ("#BDEBFF", "#479AFF", "#004BED", "#287FFF", "#ADF3FF"))
    body += f'<clipPath id="facet"><path d="{D}"/><path d="{S}"/></clipPath></defs>\n'
    for shape, side, face in [(D,"bevel","silver"), (S,"blue","ice")]:
        body += '<g stroke-linejoin="round">'
        for i in range(DEPTH, 0, -1):
            body += f'<path transform="translate({i} {i})" d="{shape}" fill="url(#{side})"/>'
        body += f'<path d="{shape}" fill="url(#{face})" fill-opacity=".94" stroke="url(#bevel)" stroke-width="7"/>'
        body += f'<path d="{shape}" fill="none" stroke="{SILVER}" stroke-width="{RIM}" opacity=".9"/></g>\n'
    body += """<g clip-path="url(#facet)" fill="white">
<path opacity=".22" d="M-40 12Q174 180 410 8V-8H-40Z"/>
<path opacity=".16" d="M-5 228Q243 96 391 197L400 238Q229 123 -5 248Z"/>
<path opacity=".52" d="M-5 228Q243 96 391 197Q243 99 -5 230Z"/>"""
    if motion:
        body += f"""<style>@media (prefers-reduced-motion:no-preference){{
        .glint{{animation:travel {GLEAM_SECONDS}s ease-in-out infinite}}
        @keyframes travel{{0%,15%{{transform:translateX(0)}}85%,100%{{transform:translateX(740px)}}}}
        }}</style>
        <g class="glint" opacity=".24"><path d="M-160 -20h58l-145 380h-58Z"/>
        <path d="M-90 -20h6l-145 380h-6Z"/></g>"""
    return body + "</g>"


def cover(c, compact, motion=False):
    w, h = (760, 416) if compact else (1280, 488)
    x = 22 if compact else MARGIN
    body = f"""<defs><radialGradient id="pool" cx="77%" cy="53%" r="57%">
    <stop stop-color="{c.sky}"/><stop offset="1" stop-color="{c.canvas}"/></radialGradient></defs>
    <rect width="{w}" height="{h}" fill="url(#pool)"/>"""
    transform = "translate(486 62) scale(.57)" if compact else "translate(775 84) scale(1.06)"
    body += f'<g transform="{transform}"><g transform="rotate(-11 190 160) skewX(-6)">{sculpture(c, motion)}</g></g>'
    body += text(x, 45 if compact else 53, 23 if compact else 22, "Engineering  /  2027", c.accent, tech=True)
    for i, name in enumerate(("Dandi", "Setiawan")):
        body += text(x-5, (152 if compact else 188) + i*(96 if compact else 118),
                     102 if compact else 136, name, c.text, 700, -5 if compact else -6)
    body += text(x, 318 if compact else 375, 35 if compact else 38, "Full-Stack Engineer & AI Engineer", c.text, 500, -1)
    body += text(x, 372 if compact else 429, 34 if compact else 38, "Building software. Engineering AI.", c.accent, 400, -1)
    return svg(w,h,"Dandi Setiawan", "Full-Stack Engineer & AI Engineer. Building software. Engineering AI.",body)


def signature(c):
    body = f'<g transform="translate(8 10) scale(.23)">{sculpture(c, False)}</g>'
    body += text(130, 50, 40, "Dandi Setiawan", c.text, 600, -1.5)
    body += text(130, 88, 27, "Software. Intelligence. Systems.", c.accent)
    return svg(720, 110, "Dandi Setiawan", "DS monogram and signature.", body)


def route(c):
    body = gradient("flow", (c.accent,BLUE,c.accent))
    body += f'''<path d="M49 81H661M283 81V174H313M603 174H636V127H483V81" fill="none" stroke="url(#flow)" stroke-width="3"/>
<path d="M179 73l10 8-10 8M396 73l10 8-10 8M568 73l10 8-10 8M475 111l8-10 8 10" fill="none" stroke="{c.accent}" stroke-width="3"/>'''
    for x, name in [(49,"Plan"),(283,"Policy"),(483,"Run"),(661,"Verify")]:
        body += f'<circle cx="{x}" cy="81" r="12" fill="{c.sky}" stroke="{c.accent}" stroke-width="3"/><circle cx="{x}" cy="81" r="5" fill="{c.accent}"/>'
        body += text(x-len(name)*8,48,32,name,c.text,600)
    body += text(71,184,27,"If required",c.accent)
    body += text(327,184,31,"Human approval",c.text,500)
    return svg(730,210,"AgentOS tool execution","Policy can halt a plan or send it for human approval before a tool runs.",body)


def plot(c, weeks):
    width, height = PLOT
    total = sum(weeks)
    path, count = "M8 122", 0
    for i, value in enumerate(weeks, 1):
        count += value
        path += f"H{8+round(i*(width-16)/52)}V{122-round(104*count/max(total,1))}"
    body = f'''<defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity=".46"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".04"/></linearGradient></defs>
<path d="{path}V125H8Z" fill="url(#wash)"/>
<path d="{path}" fill="none" stroke="{c.accent}" stroke-width="4" stroke-linejoin="round"/>
<circle cx="{width-8}" cy="{18 if total else 122}" r="6" fill="{c.accent}"/>'''
    return svg(width,height,"Cumulative public contributions",f"Weekly steps from zero to {total}.",body)


def visuals(data, static=False):
    for theme, c in THEMES.items():
        yield f"assets/analytics/activity-{theme}.svg", plot(c, data["weeks"])
        if static:
            yield f"assets/hero/hero-{theme}.svg", cover(c, False)
            yield f"assets/hero/compact-{theme}.svg", cover(c, True)
            yield f"assets/motion/hero-{theme}.svg", cover(c, False, True)
            yield f"assets/motion/compact-{theme}.svg", cover(c, True, True)
            yield f"assets/identity/signature-{theme}.svg", signature(c)
            yield f"assets/architecture/agentos-{theme}.svg", route(c)
