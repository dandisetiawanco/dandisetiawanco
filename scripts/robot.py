"""Surveyor. A gimballed optical probe with folding manipulators."""
import json
from pathlib import Path
from theme_tokens import materials, svg

MOTION = """<style>
.float{animation:drift 5s ease-in-out infinite}
@keyframes drift{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
.head{transform-origin:245px 259px;animation:look 10s ease-in-out infinite}
.eyes{animation:scan 10s ease-in-out infinite}
.lids{transform-origin:202px 179px;animation:blink 10s linear infinite}
.light{animation:breathe 5s ease-in-out infinite}
@keyframes look{0%,100%{transform:rotate(-3deg)}40%,55%{transform:rotate(2deg) translateY(-5px)}}
@keyframes blink{0%,24.1%,26.3%,81.1%,83.3%,100%{transform:scaleY(1)}25%,82%{transform:scaleY(.08)}}
@keyframes scan{0%,100%{transform:translateX(-5px)}32%,58%{transform:translate(8px,-2px)}}
@keyframes breathe{0%,100%{opacity:.55}50%{opacity:1}}
</style>"""


def bearing(x,y,r):
    return (f'<g transform="translate({x} {y})">' + ''.join(
        f'<circle r="{r*f:.1f}" fill="url(#{mat})"/>' for f,mat in
        [(1,"steel"),(.86,"shell"),(.68,"lens"),(.5,"glass"),(.32,"glow")]) + '</g>')


def probe(motion):
    ticks = ''.join(f'<path transform="rotate({a})" d="M0-40v6"/>' for a in range(0,360,20))
    return f"""<defs>{materials()}</defs>
{MOTION if motion else ''}
<g stroke-linejoin="round" stroke-linecap="round">
<!-- articulated arms -->
<path d="M183 317L103 346 72 283M337 306L397 352 371 405" fill="none" stroke="url(#steel)" stroke-width="36"/>
<path d="M183 307L103 336 72 273M337 296L397 342 371 395" fill="none" stroke="#BAD6F5" stroke-width="5"/>
<path d="M133 319Q100 307 83 357L100 381Q141 373 156 336ZM362 301Q419 319 420 356L395 378 340 337Z" fill="url(#shell)" stroke="white" stroke-width="2"/>
{bearing(107,349,23)}{bearing(396,354,25)}
<g fill="none" stroke="url(#steel)" stroke-width="14">
<path d="M69 284L42 268 34 242M74 280L92 253 91 234M377 400L399 421 394 442M367 399L345 413 348 438"/>
</g>
<path d="M39 258L31 242 35 229M88 250L96 238 91 224M397 422L394 441 383 447M344 419L347 438 357 446" fill="none" stroke="#8AB2E6" stroke-width="12"/>
<path d="M39 258L31 242 35 229M88 250L96 238 91 224M397 422L394 441 383 447M344 419L347 438 357 446" fill="none" stroke="#EBFBFF" stroke-width="5"/>
{bearing(70,284,19)}{bearing(373,402,19)}
<!-- suspension and power chamber -->
<path d="M183 363Q235 400 310 368L281 426Q245 449 204 422Z" fill="url(#glass)" stroke="url(#edge)" stroke-width="5"/>
<ellipse cx="244" cy="419" rx="43" ry="13" fill="url(#lens)"/>
<ellipse class="light" cx="244" cy="423" rx="32" ry="7" fill="#67EBFF"/>
<path d="M183 261Q111 283 140 352Q176 420 262 405Q367 398 360 303L305 253Z" fill="url(#steel)"/>
<path d="M181 276Q113 287 144 356Q160 389 206 398L194 322Q230 344 277 322L269 403Q371 386 357 301L311 262Z" fill="url(#shell)" stroke="#EBFFFF" stroke-width="3"/>
<path d="M190 306Q225 340 281 308L264 392Q235 411 206 386Z" fill="url(#glass)" stroke="url(#edge)" stroke-width="4"/>
<g stroke="#8DEAFF" fill="none" stroke-width="2"><path d="M206 332l10 12v28l12 15M262 330l-9 20v21l-12 17M237 336v46"/></g>
{bearing(235,349,27)}
<path d="M296 354l15-8m-17 16 15-8m-17 16 15-8" stroke="#4C688C" stroke-width="4"/>
<ellipse cx="246" cy="284" rx="84" ry="37" fill="url(#steel)"/>
<path d="M160 321l7 28 17 16m126-50-4 20-14 9" stroke="#C5F8FF" stroke-width="2" fill="none"/>
<!-- glass pressure shell and ceramic brow -->
<g class="head">
<path d="M337 118L382 35 412 16 400 105 374 138Z" fill="url(#glass)" stroke="url(#edge)" stroke-width="5"/>
<path d="M364 102L402 30 387 103" fill="none" stroke="#B6FDFF" stroke-width="3"/>
<path d="M113 123L108 65 151 93 169 132Z" fill="url(#steel)"/>
<path d="M99 187C77 42 245 14 348 73C456 134 399 262 296 290Q148 326 99 187Z" fill="url(#shell)" stroke="url(#edge)" stroke-width="6"/>
<path d="M111 142Q162 23 306 70Q367 83 382 149L327 223Z" fill="url(#glass)" opacity=".88"/>
<path d="M139 117Q226 18 356 104Q242 55 139 117Z" fill="white" opacity=".8"/>
<path d="M216 72Q313 44 367 126L328 126Q310 82 216 72Z" fill="#E3FAFF" opacity=".62"/>
<path d="M99 134C132 88 305 79 347 145C386 218 309 294 193 280C114 271 65 202 99 134Z" fill="url(#steel)" stroke="url(#shell)" stroke-width="12"/>
<path d="M105 141C132 104 293 89 334 147C375 207 303 275 196 264C122 259 79 194 105 141Z" fill="url(#lens)" stroke="url(#edge)" stroke-width="4"/>
<path d="M102 156Q122 95 279 116Q174 121 112 198Z" fill="#A2DEFF" opacity=".22"/>
<path d="M117 148Q167 102 282 116Q174 109 117 148" fill="#F0FCFF"/>
<path d="M134 223Q207 286 317 220Q225 302 134 223" fill="#328DFF" opacity=".5"/>
<path d="M113 142Q155 99 279 115Q227 123 179 160L138 195Q114 203 113 142" fill="#C2FFF9" opacity=".065"/>
<path d="M126 214Q193 293 310 232" stroke="#68BFFF" stroke-width="1.6" fill="none" opacity=".6"/>
<g class="eyes"><g class="lids">
<g fill="url(#glow)" stroke="#123F92" stroke-width="6"><ellipse cx="158" cy="179" rx="18" ry="30"/><ellipse cx="253" cy="179" rx="21" ry="33"/></g>
<path d="M154 163v19M248 160v23" stroke="white" stroke-width="7"/>
</g></g>
<path d="M193 224q12 7 24-1" fill="none" stroke="#80EFFF" stroke-width="4"/>
<g transform="translate(375 182) scale(.78 1)">
{bearing(0,0,61)}
<g stroke="#093D9A" stroke-width="2">{ticks}</g></g>
<path d="M351 106Q389 100 410 143M326 254Q370 248 391 232" stroke="#F2FFFF" stroke-width="4" fill="none"/>
</g></g>"""


def cover(c, small, motion):
    w,h = (840,330) if small else (1200,450)
    lines = json.loads((Path(__file__).resolve().parents[1]/"design/lettering.json").read_text())
    art = f"""<defs><radialGradient id="sky">
    <stop stop-color="{c.pool}" stop-opacity=".85"/>
    <stop offset=".55" stop-color="{c.pool}" stop-opacity=".5"/>
    <stop offset="1" stop-color="#BDECEB" stop-opacity="0"/>
    </radialGradient></defs>
    <ellipse cx="{w*.78}" cy="{h*.5}" rx="{w*.22}" ry="{h*.5}" fill="url(#sky)"/>"""
    art += f'<g transform="translate({520 if small else 736} 4) scale({.67 if small else .92})">'
    for i in range(8):
        art += f'<ellipse cx="244" cy="460" rx="{134-i*13}" ry="{13-i}" fill="{c.shadow}" opacity=".10"/>'
    art += '<g class="float">'+probe(motion)+'</g></g>'
    widths = [473,505,482] if small else [637,654,605]
    baselines = [125,188,246] if small else [165,247,332]
    for i,(advance,path) in enumerate(lines):
        color = c.accent if i==2 else c.ink
        art += f'<path transform="translate({8 if small else 26} {baselines[i]}) scale({widths[i]/advance:.6f})" fill="{color}" d="{path}"/>'
    return svg(w,h,"Dandi Setiawan","Full-Stack Engineer & AI Engineer. Building software. Engineering AI.",art)
