"""Public-data instruments and reproducible static observatory artwork."""
from collections import Counter
from math import sqrt
from instruments import SOCIAL, ecosystem, social
from robot import cover
from blueprint import architecture, practice
from theme_tokens import THEMES, gradient, svg, text


def height(n):
    return round(30*sqrt(n)) if n else 0


def city(c,d,motion=False):
    days = d["days"]
    roof = max(40, max(height(n)+22-11*(25-(i//7)%26+i%7+7*(i//182)) for i,n in enumerate(days)))
    art = '<defs>'+gradient("west","E4FFFF 63BCFF 0866FF 95E4FF", 'x2="0" y2="1"')
    art += gradient("east","38C7FF 0060D0 00398E 459DFF",'x2=".2" y2="1"')
    art += gradient("top","FFFFFF 81FAFF 267EFF")
    art += gradient("bed",f"{c.pool[1:]} {c.ground[1:]} {c.pool[1:]}")
    art += '</defs><g transform="scale(1 .70)">'
    if motion:
        art += """<style>
        @media (prefers-reduced-motion:no-preference) {
          .reflection {animation:light 14s ease-in-out infinite}
          @keyframes light {0%,36%,68%,100%{opacity:.12}52%{opacity:.62}}
        }</style>"""
    # Two adjoining 26-week districts. Painter order follows projected depth.
    cells = []
    for i,n in enumerate(days):
        week, day = divmod(i,7)
        a,b = week%26,day+7*(week//26)
        cells.append((roof+11*(25-a+b),43+23*(a+b),i,n))
    art += f'<path d="M20 {roof+275}l598-286 322 154-598 286Z" fill="url(#bed)"/>'
    for y,x,i,n in sorted(cells):
        art += f'<path d="M{x} {y-10}l21 10-21 10-21-10Z" fill="{c.pool}" fill-opacity=".36" stroke="{c.grid}" stroke-width="1.2"/>'
    for y,x,i,n in sorted(cells):
        if not n:
            continue
        h = height(n)
        art += f'''<g transform="translate({x} {y})">
<path d="M-20 0l20 10 20-10 19-9-22-8Z" fill="#0049C7" opacity=".24"/>
<path d="M-20 0l20 10v-{h}l-20-10Z" fill="url(#west)" fill-opacity=".69" stroke="#67C8FF"/>
<path d="M20 0L0 10v-{h}l20-10Z" fill="url(#east)" fill-opacity=".8" stroke="#348AFF"/>
<path d="M-20 -{h}l20-10 20 10-20 10Z" fill="url(#top)" stroke="#DEFFFF" stroke-width="2"/>
<path d="M0 10v-{h}M-16 -{h-3}v{h//2}M15 -{h-4}v{h*2//3}" stroke="white" opacity=".76" stroke-width="2"/>
<path d="M-19 -{h//2}l19 10 19-10" stroke="#ABEFFF" fill="none" opacity=".55"/>
<path d="M-15 -{h}l15-7 15 7-15 7Z" fill="none" stroke="white" stroke-opacity=".6"/>
<path class="reflection" style="animation-delay:{x/400:.2f}s" d="M-18 -{h-1}l15 8v{h//4}l-15 {h//3}Z" fill="#E5FFFF" opacity=".18"/></g>'''
    art += '</g>'
    bottom = round((roof+448)*.70)
    metrics = [("contributions",sum(days)),("active days",d["active_days"]),
               ("public repos",len(d["repositories"])),("stable releases",sum(d["release_counts"].values()))]
    for i,(label,value) in enumerate(metrics):
        x = 121+i*239
        if i:
            art += f'<path d="M{x-120} {bottom+9}v58" stroke="{c.grid}" stroke-width="2"/>'
        art += text(x,bottom+35,44,str(value),c.accent,600,-1,True,"middle")
        art += text(x,bottom+74,32,label,c.ink,500,anchor="middle")
    return svg(962,bottom+88,"Public activity","364 daily tiles. " +
               ", ".join(f"{value} {label}" for label,value in metrics),art)


def distribution(d):
    totals = Counter()
    for sizes in d["languages"].values():
        totals.update(sizes)
    top = sorted(totals.items(),key=lambda item:(-item[1],item[0]))[:4]
    total = sum(totals.values())
    return [(k,v/total) for k,v in top+[("Other",total-sum(v for _,v in top))]]


def ribbon(c,d):
    colors = {"Kotlin":"#A97BFF","TypeScript":"#3178C6","Python":"#3572A5",
              "JavaScript":"#F1E05A","Java":"#B07219","Go":"#00ADD8","PHP":"#4F5D95"}
    art = gradient("shine","FFFFFF BDECEB FFFFFF",'x2="0" y2="1"')
    left = 0
    for name,fraction in distribution(d):
        length = round(860*fraction, 4)
        color = colors.get(name,"#97A8BD")
        art += f'<rect x="{left:.4f}" y="2" width="{length:.4f}" height="13" fill="{color}"/>'
        left += length
    art += '<path d="M0 4H860" stroke="white" stroke-width="2" opacity=".44"/>'
    art += '<rect y="3" width="860" height="6" fill="url(#shine)" opacity=".12"/>'
    return svg(860,17,"Repository language distribution by bytes","Descending byte shares with other languages in silver.",art)


def visuals(data, static=False):
    for theme,c in THEMES.items():
        yield f"assets/analytics/city-{theme}.svg",city(c,data)
        yield f"assets/analytics/reflection-{theme}.svg",city(c,data,True)
        yield f"assets/analytics/languages-{theme}.svg",ribbon(c,data)
        if static:
            for small, stem in [(False,"hero"),(True,"compact")]:
                for motion, path in [(True,"motion"),(False,"hero")]:
                    yield f"assets/{path}/{stem}-{theme}.svg",cover(c,small,motion)
                layout = "stacked" if small else "columns"
                yield f"assets/systems/{layout}-{theme}.svg",ecosystem(c,small)
                for key,draw in [("architecture",architecture),("practice",practice)]:
                    yield f"assets/engineering/{key}-{layout}-{theme}.svg",draw(c,small)
    if static:
        for name in SOCIAL:
            yield f"assets/social/{name}.svg",social(name)
