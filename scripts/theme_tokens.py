"""Optical materials and typography. All coordinates in SVG user units."""
from html import escape
from dataclasses import dataclass

DISPLAY = '"Helvetica Neue",Helvetica,Arial,sans-serif'
MONO = 'ui-monospace,Menlo,Consolas,monospace'
BLUE = "#0866FF"
ICE = "#C7E3FF"


@dataclass(frozen=True)
class Theme:
    ink: str
    accent: str
    ground: str
    pool: str
    grid: str
    rim: str
    shadow: str


THEMES = {
    "light": Theme("#09182D","#0049C7","#FFFFFF","#C9E4FF","#B4CDE9","#FFFFFF","#95B4DE"),
    "dark": Theme("#F0F6FC","#89BFFF","#0D1117","#163762","#24446D","#81BCFF","#080E1B")
}


def svg(w, h, title, desc, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" font-family='{DISPLAY}'>
<title>{escape(title)}</title><desc>{escape(desc)}</desc>
{body}
</svg>
"""


def text(x,y,size,value,fill,weight=400,spacing=0,mono=False,anchor="start"):
    font = f' font-family="{MONO}"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}"{font}>{escape(value)}</text>\n')


def gradient(name, colors, coords='x2=".65" y2="1"', radial=False):
    tag = "radialGradient" if radial else "linearGradient"
    stops = "".join(f'<stop offset="{i/(len(colors.split())-1):.3f}" stop-color="#{c}"/>' for i,c in enumerate(colors.split()))
    return f'<{tag} id="{name}" {coords}>{stops}</{tag}>\n'


def materials():
    return (gradient("shell","FFFFFF E7F5FF 9EB9DD 54749C F5FCFF 91AEC7","cx='.32' cy='.19' r='.85'",True)
            + gradient("steel","233B62 ECF9FF 819DBF 203555 091832 95CBFF")
            + gradient("glass","C1F7FF 4DA7FF 0659EF 002A99 139DFF D3FFFF")
            + gradient("edge","FFFFFF 9DEEFF 225FFF E2FFFF 488BFF")
            + gradient("lens","20528B 0D284E 05132B 010817 124992","cx='.32' cy='.18' r='.91'",True)
            + gradient("glow","FFFFFF 8BFFFF 29DFFF 1583FF 0240C9","cx='.4' cy='.28' r='.72'",True))
