"""The five connections and the two engineering disciplines."""
import base64
import json
from pathlib import Path
import re
from theme_tokens import svg, gradient, text, THEMES

DESIGN = Path(__file__).resolve().parents[1]/"design"
ICONS = json.loads((DESIGN/"icons.json").read_text())
SOCIAL = ("github","linkedin","portfolio","studio","email")


def social(name):
    paths = {
        "portfolio": '<circle r="24"/><ellipse rx="11" ry="24"/><path d="M-22-8H22M-22 8H22"/>',
        "email": '<rect x="-25" y="-18" width="50" height="36" rx="6"/><path d="M-23-14L0 3 23-14"/>'
    }
    body = '<defs>'+gradient("rim","FFFFFF A6C9E2 4680BD E3FFFA 92B4CF")
    body += gradient("pane","FFFFFF D9EDFF BDECEB F8FCFF")
    body += '''<clipPath id="brand"><rect x="12" y="11" width="72" height="72" rx="19"/></clipPath></defs>
<rect x="6" y="8" width="84" height="84" rx="24" fill="#335986" opacity=".20"/>
<rect x="6" y="5" width="84" height="84" rx="24" fill="url(#pane)" fill-opacity=".82" stroke="url(#rim)" stroke-width="2"/>
<path d="M10 44Q4 0 66 9Q19 8 10 44M18 79Q55 94 83 66Q73 96 18 79" fill="white" opacity=".82"/>'''
    if name == "studio":
        raw = base64.b64encode((DESIGN/"ngoprek.jpg").read_bytes()).decode()
        body += f'<image x="12" y="11" width="72" height="72" clip-path="url(#brand)" href="data:image/jpeg;base64,{raw}"/>'
    elif name in paths:
        body += f'<g transform="translate(48 46)" stroke="#0049C7" fill="none" stroke-linejoin="round" stroke-width="4">{paths[name]}</g>'
    else:
        color,path = ICONS[name]
        transform = "translate(24 19) scale(.107)" if name=="linkedin" else "translate(21 19) scale(2.25)"
        body += f'<path transform="{transform}" fill="#{color}" d="{path}"/>'
    credit = ("LinkedIn glyph from Font Awesome Free 6.7.2 by Fonticons, Inc. "
              "Scaled and colored. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/"
              if name == "linkedin" else "Connection dock link")
    return svg(96,96,name,credit,body)


def mark(item,c,x,y,size):
    key = item["icon"]
    if key=="sql":
        return text(x,y+size*.69,19,"SQL",c.accent,700,-1,True,"middle")
    source = (DESIGN/"brands"/(key+".svg")).read_text().strip()
    header, body = source.split(">",1)
    color = c.ink
    tint = item["dark" if c == THEMES["dark"] else "light"]
    if tint:
        color = "#"+tint
        header = re.sub('fill="[^"]+"','',header)
        body = body.replace("#1C3C3C",color)
    if key == "javascript":
        body = '<rect width="24" height="24" fill="#141414"/>'+body
    attrs = " ".join(re.findall(r'(?:fill|fill-rule|stroke)="[^"]+"',header))
    return (f'<g transform="translate({x-size/2} {y}) scale({size/24:.6f})" color="{color}" fill="{color}">'
            f'<g {attrs}>{body.removesuffix("</svg>")}</g></g>')


def group(c,items,y,columns,labels=True):
    width = 466
    out = text(0,y,23,items[0]["category"],c.ink,600,-.45)
    for i,item in enumerate(items):
        row,col = divmod(i,columns)
        x = round((col+.5)*width/columns)
        top = y+18+row*76
        size = 34 if columns>6 else 36
        out += mark(item,c,x,top,size)
        if not labels and columns==10:
            short = {"javascript":"JS","typescript":"TS","python":"Py","openjdk":"Java"}
            out += text(x,top+54,15,short.get(item["icon"],item["name"]) if item["icon"]!="sql" else "",c.ink,450,-.4,anchor="middle")
        elif not labels:
            out += text(x,top+54,15,item["name"],c.ink,450,-.4,anchor="middle")
        if labels:
            name = item["name"]
            out += text(x,top+58,18 if len(name)<10 or name=="Hermes Agent" else 16,name,c.ink,450,-.4,anchor="middle")
        if item["usage"] in ("comparison","exploring"):
            out += text(x,top+79,16,item["usage"].capitalize(),c.accent,500,anchor="middle")
    return out


def capabilities(c,y,title,items):
    out = text(0,y,23,title,c.ink,600,-.45)
    for i,(label,glyph) in enumerate(items):
        x,cy = 3+238*(i%2),y+24+40*(i//2)
        out += f'<path transform="translate({x} {cy})" d="{glyph}" stroke="{c.accent}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        out += text(x+34,cy+18,19,label,c.ink,450,-.35)
    return out


def ecosystem(c,compact):
    registry = json.loads((DESIGN/"technology.json").read_text())
    groups = {}
    for item in registry:
        groups.setdefault(item["category"],[]).append(item)
    rows = list(groups.values())
    left = text(0,36,32,"Full-Stack Engineering",c.accent,650,-1)
    right = text(0,36,32,"AI Engineering",c.accent,650,-1)
    for i,(y,cols) in enumerate([(92,10),(213,7),(334,5),(455,4),(576,6)]):
        left += group(c,rows[i],y,cols,labels=i>=2)
    for i,y in enumerate([92,232,354]):
        right += group(c,rows[i+5],y,len(rows[i+5]))
    right += capabilities(c,494,"Planning & execution",[
        ("Context & memory","M2 6l10-5 10 5-10 5zM2 12l10 5 10-5M2 18l10 5 10-5"),
        ("Structured plans","M7 3H2v18h5M17 3h5v18h-5M10 9h4m-4 6h4"),
        ("Tool calls","M8 5L1 12l7 7M16 5l7 7-7 7"),
        ("Human approval","M3 3h18v18H3zM7 12l4 4 6-8")])
    right += capabilities(c,618,"Verification & observability",[
        ("Result checks","M2 12l7 7L22 4"),("Audit logs","M3 4h18M3 12h18M3 20h12")])
    right_pos = "16 710" if compact else "552 8"
    body = f'<g transform="translate(16 8)">{left}</g><g transform="translate({right_pos})">{right}</g>'
    return svg(500 if compact else 1036,1400 if compact else 698,"Engineering ecosystem",
               "Full-stack and AI technologies. Hermes Agent is under exploration.",body)
