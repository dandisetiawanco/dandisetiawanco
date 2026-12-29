"""Optical badges, passport and software diagrams."""
import json
from pathlib import Path
from theme_tokens import svg, gradient, text, materials, BLUE

DESIGN = Path(__file__).resolve().parents[1]/"design"
ICONS = json.loads((DESIGN/"icons.json").read_text())
SOCIAL = ("github","linkedin","portfolio","studio","email")


def icon(name,x,y,size):
    color, path = ICONS[name]
    # Brand glyphs use their native canvas inside a common 24-unit space.
    adapt = 'transform="translate(1.5 0) scale(.046875)"' if name == "linkedin" else ""
    return (f'<g transform="translate({x} {y}) scale({size/24:.5f})">'
            f'<path {adapt} fill="#{color}" d="{path}"/></g>')


def optic(x,y,r,name):
    return f'''<g transform="translate({x} {y})">
<circle cy="2" r="{r}" fill="url(#steel)"/><circle r="{r}" fill="url(#edge)"/>
<circle r="{r-2}" fill="url(#pearl)"/>{icon(name,-r*.57,-r*.57,r*1.14)}</g>'''


def finishes():
    return '<defs>'+materials()+gradient("pearl","FFFFFF F5FAFF D7E7FF FFFFFF","cx='.4' cy='.25' r='.8'",True)+'</defs>'


def social(name):
    paths = {
        "portfolio": '<circle r="23"/><ellipse rx="11" ry="23"/><path d="M-22-8H22M-22 8H22"/>',
        "studio": '<path d="M-23 12V-12L0-25 23-12V12L0 25ZM-23-12L0 1 23-12M0 1V25M-12-18L12-5V6"/>',
        "email": '<rect x="-25" y="-18" width="50" height="36" rx="6"/><path d="M-23-14L0 3 23-14"/>'
    }
    body = finishes()+'''<rect x="4" y="5" width="88" height="88" rx="29" fill="url(#steel)"/>
<rect x="4" y="3" width="88" height="87" rx="29" fill="url(#pearl)" stroke="url(#edge)" stroke-width="2"/>
<path d="M10 40Q4 0 64 8Q24 7 10 40" fill="white"/>'''
    if name in paths:
        body += f'<g transform="translate(48 46)" stroke="#0049C7" fill="none" stroke-linejoin="round" stroke-width="4">{paths[name]}</g>'
    else:
        body += icon(name,22,20,52)
    credit = ("LinkedIn glyph from Font Awesome Free 6.7.2 by Fonticons, Inc. "
              "Scaled and colored. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/"
              if name == "linkedin" else "Connection dock link")
    return svg(96,96,name,credit,body)


def passport(c):
    body = ""
    for y,line in enumerate((DESIGN/"probe.txt").read_text().splitlines()):
        body += '<g xml:space="preserve">' + text(6*(len(line)-len(line.lstrip())),10+y*9,10,line.lstrip().replace(" ","\u00a0"),c.accent if 6<y<13 else c.ink,600,0,True) + '</g>'
    body += text(308,57,36,"Dandi Setiawan",c.ink,700,-1)
    body += text(308,99,26,"Ngoprek Digital",c.accent,500,0,True)
    body += text(308,147,28,"Bandar Lampung",c.ink)
    body += text(308,182,28,"Indonesia",c.ink)
    return svg(640,226,"Technical passport","Surveyor sampled in ASCII alongside location and organization.",body)


def agent(c):
    body = finishes()
    body += f'''<g fill="none" stroke="{c.accent}" stroke-width="3">
<path d="M78 120H610V260H80M195 113l9 7-9 7M472 113l9 7-9 7M603 189l7 9 7-9M481 253l-9 7 9 7M204 253l-9 7 9 7"/>
</g>'''
    for x,y,name,tool in [(78,120,"Context","ollama"),(342,120,"Plan","langgraph"),
                          (610,120,"Policy",None),(610,260,"Tool",None),
                          (342,260,"Verify",None),(78,260,"Audit",None)]:
        if tool:
            body += optic(x,y,39,tool)
        else:
            body += f'<g transform="translate({x} {y})"><circle r="33" fill="url(#glass)" stroke="url(#edge)" stroke-width="4"/><circle r="25" fill="url(#lens)"/>'
            glyph = {"Policy":"M-11-3V-9a11 11 0 0 1 22 0V-3M-14-3H14V14H-14Z",
                     "Tool":"M-8-13L-19 0-8 13M8-13L19 0 8 13",
                     "Verify":"M-14 0L-4 10 15-11","Audit":"M-12-10H12M-12 0H12M-12 10H4"}[name]
            body += f'<path d="{glyph}" fill="none" stroke="#B5F8FF" stroke-width="4"/></g>'
        body += text(x,54 if y==120 else 334,33,name,c.ink,600,anchor="middle")
    body += text(570,201,25,"Approval if required",c.accent,500,anchor="end")
    return svg(690,360,"Agent execution","Context and planning lead to policy review, optional approval, tool execution, verification and audit.",body)


def stack(c):
    body = finishes()
    for i,(tool,name) in enumerate([("sqlite","SQLite persistence"),("fastapi","FastAPI service"),("flutter","Flutter client")]):
        y = 248-i*92
        body += f'''<g transform="translate(138 {y})">
<path d="M-112 0L0-44 112 0V15L0 59-112 15Z" fill="url(#glass)" stroke="url(#edge)" stroke-width="3"/>
<path d="M-112 0L0-44 112 0 0 44Z" fill="url(#pearl)" stroke="url(#edge)" stroke-width="3"/>
<path d="M0 44V59" stroke="white" stroke-width="2"/>
{icon(tool,-23,-22,46)}</g><path d="M263 {y}h44" stroke="{c.accent}" stroke-width="3"/>'''
        body += text(327,y+11,32,name,c.ink,550,-.6)
    return svg(654,334,"Application layers","Flutter, FastAPI and SQLite connected through the application service.",body)


def constellation(c):
    body = finishes()
    for i,(label,names) in enumerate([
            ("Interfaces","react nextdotjs typescript"),
            ("Services","python pydantic go postgresql"),
            ("Devices","kotlin dart rust tauri electron"),
            ("Delivery","git docker githubactions")]):
        y = 52+i*91
        body += text(6,y+9,30,label,c.ink,550,-.5)
        x = 420-42*(len(names.split())-1)
        body += f'<path d="M180 {y}H{x+84*(len(names.split())-1)}" stroke="{c.grid}" stroke-width="2"/>'
        for j,key in enumerate(names.split()):
            body += optic(x+84*j,y,36,key)
    return svg(648,380,"Technology constellation","Interface, service, device and delivery technologies grouped by purpose.",body)
