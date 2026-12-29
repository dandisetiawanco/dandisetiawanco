"""Public-data instruments and reproducible static observatory artwork."""
from collections import Counter
from math import sqrt
from instruments import SOCIAL, agent, constellation, finishes, optic, passport, social, stack
from robot import cover, probe
from theme_tokens import THEMES, gradient, svg, text


def height(n):
    return round(30*sqrt(n)) if n else 0


def city(c,d):
    days = d["days"]
    roof = max(152,height(max(days))+12)
    art = '<defs>'+gradient("west","80ECFF 0866FF 003ABA", 'x2="0" y2="1"')
    art += gradient("east","1279FF 002BA6 459DFF",'x2=".2" y2="1"')
    art += gradient("top","FFFFFF 81FAFF 267EFF")
    art += gradient("bed",f"{c.pool[1:]} {c.ground[1:]} {c.pool[1:]}")
    art += '</defs>'
    # Two adjoining 26-week districts. Painter order follows projected depth.
    cells = []
    for i,n in enumerate(days):
        week, day = divmod(i,7)
        a,b = week%26,day+7*(week//26)
        cells.append((roof+11*(25-a+b),43+23*(a+b),i,n))
    art += f'<path d="M20 {roof+275}l598-286 322 154-598 286Z" fill="url(#bed)"/>'
    for y,x,i,n in sorted(cells):
        art += f'<path d="M{x} {y-10}l21 10-21 10-21-10Z" fill="{c.pool}" fill-opacity=".45" stroke="{c.grid}"/>'
    for y,x,i,n in sorted(cells):
        if not n:
            continue
        h = height(n)
        art += f'''<g transform="translate({x} {y})">
<path d="M-20 0l20 10 20-10 28-14-40-1Z" fill="#0054D1" opacity=".19"/>
<path d="M-20 0l20 10v-{h}l-20-10Z" fill="url(#west)" fill-opacity=".86" stroke="#67C8FF"/>
<path d="M20 0L0 10v-{h}l20-10Z" fill="url(#east)" fill-opacity=".9" stroke="#348AFF"/>
<path d="M-20 -{h}l20-10 20 10-20 10Z" fill="url(#top)" stroke="#DEFFFF" stroke-width="2"/>
<path d="M0 10v-{h}M-16 -{h-3}v{h//2}" stroke="white" opacity=".84" stroke-width="2"/>
<path d="M-19 -{h//2}l19 10 19-10" stroke="#ABEFFF" fill="none" opacity=".68"/></g>'''
    for x,y,k,v in [(22,92,"contributions",sum(days)),(720,roof+305,"active days",d["active_days"])]:
        art += text(x,y,76,str(v),c.accent,650,-3)+text(x,y+38,31,k,c.ink,500)
    return svg(962,roof+454,"The City I Build","364 daily cells. Tower height scales with the square root of the daily public count.",art)


def distribution(d):
    totals = Counter()
    for sizes in d["languages"].values():
        totals.update(sizes)
    top = sorted(totals.items(),key=lambda item:(-item[1],item[0]))[:4]
    total = sum(totals.values())
    return [(k,v/total) for k,v in top+[("Other",total-sum(v for _,v in top))]]


def ribbon(c,d):
    colors = ("#834CEC","#2178D9","#1999A7","#D8A327","#8497B0")
    art = finishes()
    left = 12
    for i,(name,fraction) in enumerate(distribution(d)):
        length = 730*fraction
        art += f'<rect x="{left:.2f}" y="10" width="{length:.2f}" height="35" fill="{colors[i]}"/>'
        left += length
        if i<4:
            x,y = 46+370*(i%2),106+80*(i//2)
            key = name.lower()
            if key in ("kotlin","typescript","python","javascript","go","dart","rust"):
                art += optic(x,y,32,key)
            art += f'<circle cx="{x+48}" cy="{y}" r="7" fill="{colors[i]}"/>'
            art += text(x+65,y+10,28,f"{name} {fraction:.1%}",c.ink,500,-.4)
    art += '<path d="M12 15H742" stroke="white" stroke-width="4" opacity=".48"/>'
    return svg(754,234,"Repository languages by bytes","The four largest languages and a silver remainder.",art)


def visuals(data, static=False, update_cover=False):
    for theme,c in THEMES.items():
        yield f"assets/analytics/city-{theme}.svg",city(c,data)
        yield f"assets/analytics/languages-{theme}.svg",ribbon(c,data)
        if static or update_cover:
            for small, stem in [(False,"hero"),(True,"compact")]:
                for motion, path in [(True,"motion"),(False,"hero")]:
                    yield f"assets/{path}/{stem}-{theme}.svg",cover(c,small,motion,data)
        if static:
            for key,fn in [("passport",passport),("agent",agent),("stack",stack),("constellation",constellation)]:
                yield f"assets/systems/{key}-{theme}.svg",fn(c)
    if static:
        yield "assets/robot/surveyor.svg", svg(460,480,"Surveyor","Optical probe",probe(False))
        for name in SOCIAL:
            yield f"assets/social/{name}.svg",social(name)
