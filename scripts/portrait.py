"""Programmatic ASCII + halftone dot-matrix portrait hero renderer (stdlib only).

Builds all static and subtle-motion Hero SVG assets deterministically from the
quantized facial luminance, foreground mask, and contour matrices in
`design/portrait.json`, while preserving the exact existing Hero typography
outlines from `design/lettering.json`.
"""

from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
import json
import math
from pathlib import Path
import zlib

from theme_tokens import svg

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "design"
ASCII_RAMP = " .:-=+*#%@"

MOTION_CSS = """<style>
@media (prefers-reduced-motion: no-preference) {
  .orbit-ring { animation: orbit 48s linear infinite; }
  .scan-band { animation: scan 11s ease-in-out infinite; }
  .rim-breathe { animation: breathe 7s ease-in-out infinite; }
  @keyframes orbit { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
  @keyframes scan {
    0%, 14% { transform: translateY(-220px); opacity: 0; }
    24% { opacity: .9; }
    62% { opacity: .75; }
    74%, 100% { transform: translateY(230px); opacity: 0; }
  }
  @keyframes breathe { 0%, 100% { opacity: .74; } 50% { opacity: 1; } }
}
</style>"""


@lru_cache(maxsize=1)
def _load_portrait() -> tuple[int, int, bytes, bytes, bytes]:
    raw = json.loads((DESIGN / "portrait.json").read_text(encoding="utf-8"))
    w, h = int(raw["width"]), int(raw["height"])
    lum = zlib.decompress(base64.b64decode(raw["luminance"]))
    mask = zlib.decompress(base64.b64decode(raw["mask"]))
    rim = zlib.decompress(base64.b64decode(raw["rim"]))
    if len(lum) != w * h or len(mask) != w * h or len(rim) != w * h:
        raise ValueError("Invalid portrait grid dimensions")
    return w, h, lum, mask, rim


@lru_cache(maxsize=1)
def _load_lettering() -> list:
    return json.loads((DESIGN / "lettering.json").read_text(encoding="utf-8"))


def _sample_bilinear(buf: bytes, sw: int, sh: int, u: float, v: float) -> float:
    """Sample a normalized [0,1]x[0,1] coordinate with bilinear interpolation."""
    x = max(0.0, min(sw - 1.0001, u * (sw - 1)))
    y = max(0.0, min(sh - 1.0001, v * (sh - 1)))
    x0, y0 = int(x), int(y)
    x1, y1 = min(sw - 1, x0 + 1), min(sh - 1, y0 + 1)
    fx, fy = x - x0, y - y0
    top = buf[y0 * sw + x0] * (1.0 - fx) + buf[y0 * sw + x1] * fx
    bot = buf[y1 * sw + x0] * (1.0 - fx) + buf[y1 * sw + x1] * fx
    return (top * (1.0 - fy) + bot * fy) / 255.0


def _portrait_art(c, pcx: float, pcy: float, pr: float, small: bool, motion: bool) -> str:
    sw, sh, lum_buf, mask_buf, rim_buf = _load_portrait()
    is_dark = c.ground.upper() != "#FFFFFF"
    orbit_col = "#60A5FA" if is_dark else "#0866FF"
    hairline = "#2E4A70" if is_dark else "#A7C4E4"

    defs = f"""<defs>
<radialGradient id="sky">
  <stop stop-color="{c.pool}" stop-opacity=".76"/>
  <stop offset=".58" stop-color="{c.pool}" stop-opacity=".34"/>
  <stop offset="1" stop-color="{c.pool}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="plate" cx="44%" cy="35%" r="70%">
  <stop offset="0%" stop-color="#152642"/>
  <stop offset="65%" stop-color="#0B1528"/>
  <stop offset="100%" stop-color="#060C18"/>
</radialGradient>
<linearGradient id="rimGrad" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop offset="0%" stop-color="#60A5FA" stop-opacity=".82"/>
  <stop offset="48%" stop-color="#E2E8F0" stop-opacity=".42"/>
  <stop offset="100%" stop-color="#0866FF" stop-opacity=".76"/>
</linearGradient>
<radialGradient id="blueGlow" cx="76%" cy="24%" r="64%">
  <stop offset="0%" stop-color="#0866FF" stop-opacity=".22"/>
  <stop offset="65%" stop-color="#0866FF" stop-opacity=".06"/>
  <stop offset="100%" stop-color="#0866FF" stop-opacity="0"/>
</radialGradient>
<linearGradient id="scanGrad" x1="0%" y1="0%" x2="0%" y2="100%">
  <stop offset="0%" stop-color="#60A5FA" stop-opacity="0"/>
  <stop offset="45%" stop-color="#93C5FD" stop-opacity=".12"/>
  <stop offset="50%" stop-color="#FFFFFF" stop-opacity=".16"/>
  <stop offset="55%" stop-color="#60A5FA" stop-opacity=".10"/>
  <stop offset="100%" stop-color="#0866FF" stop-opacity="0"/>
</linearGradient>
<clipPath id="aperture"><circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="{pr:.1f}"/></clipPath>
</defs>"""

    out = [defs]
    if motion:
        out.append(MOTION_CSS)

    # Ambient Meta Blue / ice sky halo matching existing hero balance
    out.append(f'<ellipse cx="{pcx:.1f}" cy="{pcy:.1f}" rx="{pr * 1.38:.1f}" ry="{pr * 1.16:.1f}" fill="url(#sky)"/>')
    if not is_dark:
        out.append(f'<circle cx="{pcx:.1f}" cy="{pcy + 5:.1f}" r="{pr + 2:.1f}" fill="#09182D" opacity=".10"/>')

    # Subtle outer technical orbit rings & cardinal degree ticks
    out.append(
        f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="{pr + 13:.1f}" fill="none" '
        f'stroke="{hairline}" stroke-width="1" stroke-opacity=".55"/>'
    )
    ticks = []
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        r1 = pr + 9
        r2 = pr + (17 if deg % 90 == 0 else 13 if deg % 45 == 0 else 11.5)
        ticks.append(
            f"M{pcx + r1 * math.cos(rad):.1f} {pcy + r1 * math.sin(rad):.1f}"
            f"L{pcx + r2 * math.cos(rad):.1f} {pcy + r2 * math.sin(rad):.1f}"
        )
    out.append(f'<path d="{"".join(ticks)}" stroke="{hairline}" stroke-width="1" stroke-opacity=".70"/>')

    # Animated slow-rotating outer technical orbit ring + orbital index pips
    orbit_cls = f' class="orbit-ring" style="transform-origin:{pcx:.1f}px {pcy:.1f}px"' if motion else ""
    out.append(f"<g{orbit_cls}>")
    out.append(
        f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="{pr + 22:.1f}" fill="none" '
        f'stroke="{orbit_col}" stroke-width="1" stroke-dasharray="3 9 28 9" stroke-opacity=".46"/>'
    )
    for deg in (28, 208):
        rad = math.radians(deg)
        out.append(
            f'<circle cx="{pcx + (pr + 22) * math.cos(rad):.1f}" '
            f'cy="{pcy + (pr + 22) * math.sin(rad):.1f}" r="2.3" fill="{orbit_col}" opacity=".88"/>'
        )
    out.append("</g>")

    # Clipped optical portrait aperture
    out.append('<g clip-path="url(#aperture)">')
    out.append(f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="{pr:.1f}" fill="url(#plate)"/>')
    glow_cls = ' class="rim-breathe"' if motion else ""
    out.append(f'<circle{glow_cls} cx="{pcx:.1f}" cy="{pcy:.1f}" r="{pr:.1f}" fill="url(#blueGlow)"/>')

    # Fine engineering coordinate grid inside aperture
    step = 18 if small else 24
    gpaths = []
    for gx in range(int(pcx - pr), int(pcx + pr) + 1, step):
        gpaths.append(f"M{gx} {pcy - pr:.0f}V{pcy + pr:.0f}")
    for gy in range(int(pcy - pr), int(pcy + pr) + 1, step):
        gpaths.append(f"M{pcx - pr:.0f} {gy}H{pcx + pr:.0f}")
    out.append(f'<path d="{"".join(gpaths)}" stroke="#60A5FA" stroke-width="0.6" stroke-opacity=".09"/>')

    # Portrait framing inside circular aperture
    box_w = pr * 1.94
    box_h = pr * 1.94
    x0 = pcx - box_w / 2.0
    y0 = pcy - box_h / 2.0 + (8.0 if small else 10.0)

    # Layer 1: Variable-radius halftone dot-matrix (continuous photographic tonal foundation)
    dcols = drows = 64 if small else 82
    ddx = box_w / dcols
    ddy = box_h / drows
    dot_buckets: dict[tuple[int, str], list[str]] = {}
    rim_accent_dots: list[str] = []

    for r_idx in range(drows):
        v = (r_idx + 0.5) / drows
        cy = y0 + (r_idx + 0.5) * ddy
        for c_idx in range(dcols):
            u = (c_idx + 0.5) / dcols
            cx = x0 + (c_idx + 0.5) * ddx
            if math.hypot(cx - pcx, cy - pcy) > pr - 2.5:
                continue
            m = _sample_bilinear(mask_buf, sw, sh, u, v)
            if m < 0.30:
                continue
            lum = _sample_bilinear(lum_buf, sw, sh, u, v)
            rim = _sample_bilinear(rim_buf, sw, sh, u, v)

            if lum < 0.13:
                lvl, col = 2, "#1D3252"
            elif lum < 0.24:
                lvl, col = 2, "#324F7A"
            elif lum < 0.37:
                lvl, col = 3, "#587BA8"
            elif lum < 0.52:
                lvl, col = 4, "#8CAAD0"
            elif lum < 0.68:
                lvl, col = 5, "#C4DAF2"
            elif lum < 0.83:
                lvl, col = 5, "#E9F3FF"
            else:
                lvl, col = 6, "#FFFFFF"

            # Clean Meta Blue directional rim accent strictly along right silhouette & collar rim
            if rim > 0.28 and lum < 0.42 and cx > pcx - pr * 0.05:
                rim_accent_dots.append(f"M{cx:.1f} {cy:.1f}h.01")
            else:
                dot_buckets.setdefault((lvl, col), []).append(f"M{cx:.1f} {cy:.1f}h.01")

    scale_r = 0.75 if small else 1.0
    radii = {1: 1.2 * scale_r, 2: 1.85 * scale_r, 3: 2.45 * scale_r,
             4: 3.05 * scale_r, 5: 3.65 * scale_r, 6: 4.2 * scale_r}
    out.append('<g stroke-linecap="round" opacity=".60">')
    for (lvl, col), cmds in sorted(dot_buckets.items()):
        out.append(f'<path d="{"".join(cmds)}" stroke="{col}" stroke-width="{radii[lvl]:.1f}"/>')
    out.append("</g>")
    if rim_accent_dots:
        out.append(
            f'<path{glow_cls} d="{"".join(rim_accent_dots)}" stroke="#60A5FA" '
            f'stroke-width="{2.6 * scale_r:.1f}" stroke-linecap="round" opacity=".76"/>'
        )

    # Layer 2: Precision Programmatic ASCII Character Matrix ( .:-=+*#%@ )
    arows = 48 if small else 62
    ady = box_h / arows
    fsize = ady * 1.03
    adx = fsize * 0.602
    acols = int(round(box_w / adx))
    ax0 = pcx - (acols * adx) / 2.0

    ascii_rows: list[str] = []
    for r_idx in range(arows):
        v = (r_idx + 0.5) / arows
        cy_center = y0 + (r_idx + 0.5) * ady
        cy_base = y0 + (r_idx + 0.78) * ady
        spans: list[str] = []
        run_x: float | None = None
        run_col: str | None = None
        run_chars: list[str] = []

        def flush() -> None:
            nonlocal run_x, run_col, run_chars
            if run_chars and run_x is not None and run_col is not None:
                spans.append(f'<tspan x="{run_x:.1f}" fill="{run_col}">{escape("".join(run_chars))}</tspan>')
                run_chars = []
                run_x = None
                run_col = None

        for c_idx in range(acols):
            u = (c_idx + 0.5) / acols
            cx = ax0 + c_idx * adx
            if math.hypot((cx + adx * 0.5) - pcx, cy_center - pcy) > pr - 2.5:
                flush()
                continue
            m = _sample_bilinear(mask_buf, sw, sh, u, v)
            if m < 0.30:
                flush()
                continue
            lum = _sample_bilinear(lum_buf, sw, sh, u, v)
            rim = _sample_bilinear(rim_buf, sw, sh, u, v)

            idx = max(1, min(len(ASCII_RAMP) - 1, int(round(pow(lum, 0.90) * (len(ASCII_RAMP) - 1)))))
            ch = ASCII_RAMP[idx]
            if lum < 0.14:
                col = "#28436B"
            elif lum < 0.27:
                col = "#496C99"
            elif lum < 0.45:
                col = "#83A3CA"
            elif lum < 0.66:
                col = "#C5DCF4"
            elif lum < 0.83:
                col = "#EDF5FF"
            else:
                col = "#FFFFFF"
            if rim > 0.30 and lum < 0.40 and cx > pcx - pr * 0.05:
                col = "#60A5FA"

            if run_col == col and run_x is not None:
                run_chars.append(ch)
            else:
                flush()
                run_x = cx
                run_col = col
                run_chars = [ch]
        flush()
        if spans:
            ascii_rows.append(f'<text y="{cy_base:.1f}">{"".join(spans)}</text>')

    out.append(
        f'<g font-family="ui-monospace,Menlo,Consolas,monospace" font-size="{fsize:.2f}" '
        f'font-weight="700" opacity=".86">{"".join(ascii_rows)}</g>'
    )

    # Subtle optical scanning highlight (motion variants only; never distorts facial geometry)
    if motion:
        band_h = pr * 0.42
        out.append(
            f'<rect class="scan-band" x="{pcx - pr:.1f}" y="{pcy - band_h / 2:.1f}" '
            f'width="{pr * 2:.1f}" height="{band_h:.1f}" fill="url(#scanGrad)"/>'
        )

    out.append("</g>")  # end clip aperture

    # Precision circular optical rim
    out.append(f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="{pr:.1f}" fill="none" stroke="url(#rimGrad)" stroke-width="1.8"/>')
    return "".join(out)


def cover(c, small: bool, motion: bool) -> str:
    w, h = (840, 330) if small else (1200, 450)
    pcx, pcy, pr = (672.0, 165.0, 134.0) if small else (958.0, 225.0, 184.0)
    art = _portrait_art(c, pcx, pcy, pr, small, motion)

    # Preserve exact existing Hero typography, positioning, hierarchy, and colors
    lines = _load_lettering()
    widths = [473, 505, 482] if small else [637, 654, 605]
    baselines = [125, 188, 246] if small else [165, 247, 332]
    tx = 8 if small else 26
    for i, (advance, path) in enumerate(lines):
        color = c.accent if i == 2 else c.ink
        art += (
            f'<path transform="translate({tx} {baselines[i]}) scale({widths[i] / advance:.6f})" '
            f'fill="{color}" d="{path}"/>'
        )

    return svg(
        w,
        h,
        "Dandi Setiawan",
        "Full-Stack Engineer & AI Engineer. Building software. Engineering AI. Programmatic ASCII and halftone portrait.",
        art,
    )
