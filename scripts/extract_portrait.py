"""Deterministic portrait luminance, mask, and interior-edge extractor.

Converts a source photograph into compact quantized tonal matrices saved to
`design/portrait.json` so `scripts/portrait.py` can build all Hero SVG variants
reproducibly using Python's standard library alone.

Usage:
    /usr/bin/python3 scripts/extract_portrait.py /path/to/source.jpg
"""

from __future__ import annotations

import base64
from collections import deque
import json
import math
from pathlib import Path
import sys
import zlib

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "design/portrait.json"
GRID_SIZE = 128


def _draw_barrier(grid: list[list[bool]], x1: int, y1: int, x2: int, y2: int, radius: int = 3) -> None:
    h, w = len(grid), len(grid[0])
    steps = max(abs(x2 - x1), abs(y2 - y1), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x1 + (x2 - x1) * t))
        y = int(round(y1 + (y2 - y1) * t))
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    grid[ny][nx] = True


def extract(source_path: Path) -> dict:
    im = Image.open(source_path).convert("RGB")
    w, h = im.size
    px = im.load()

    # Locate outer circular screenshot boundary and bottom-right status badge
    acx, acy, ar = w * 0.4991, h * 0.4570, min(w, h) * 0.4892
    outside = [
        [math.hypot(x - acx, y - acy) > ar or y > int(h * 0.968) for x in range(w)]
        for y in range(h)
    ]

    # Detect optional red badge center in lower-right corner (if present in avatar screenshot)
    badge_xs, badge_ys = [], []
    for y in range(int(h * 0.72), int(h * 0.88)):
        for x in range(int(w * 0.85), w):
            r, g, b = px[x, y]
            if r > 150 and g < 80 and b < 80:
                badge_xs.append(x)
                badge_ys.append(y)
    has_badge = bool(badge_xs)
    bcx = (sum(badge_xs) / len(badge_xs)) if has_badge else w * 0.918
    bcy = (sum(badge_ys) / len(badge_ys)) if has_badge else h * 0.802
    br = min(w, h) * 0.083

    gray_raw = im.convert("L")
    gpx = gray_raw.load()

    # Locate suit lapel peaks flanking the enclosed white shirt collar
    left_peaks = [
        (x, y)
        for y in range(int(h * 0.57), int(h * 0.69))
        for x in range(int(w * 0.35), int(w * 0.43))
        if gpx[x, y] < 65
    ]
    right_peaks = [
        (x, y)
        for y in range(int(h * 0.52), int(h * 0.64))
        for x in range(int(w * 0.59), int(w * 0.69))
        if gpx[x, y] < 65
    ]
    lp = min(left_peaks, key=lambda p: p[1]) if left_peaks else (int(w * 0.40), int(h * 0.58))
    rp = min(right_peaks, key=lambda p: p[1]) if right_peaks else (int(w * 0.62), int(h * 0.52))

    # Seal narrow neck-to-lapel collar corners so studio-wall flood-fill preserves the white shirt collar
    barrier = [[False] * w for _ in range(h)]
    _draw_barrier(barrier, lp[0] + 6, lp[1] - 18, lp[0], lp[1] + 4, radius=3)
    _draw_barrier(barrier, rp[0] - 18, rp[1] - 18, rp[0], rp[1] + 4, radius=3)

    # Flood-fill neutral cool light-grey studio backdrop from outside the subject
    wall = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()
    seeds = [
        (int(w * 0.19), int(h * 0.25)),
        (int(w * 0.80), int(h * 0.25)),
        (int(w * 0.14), int(h * 0.45)),
        (int(w * 0.86), int(h * 0.45)),
        (int(w * 0.50), int(h * 0.03)),
        (int(w * 0.11), int(h * 0.61)),
        (int(w * 0.89), int(h * 0.61)),
    ]
    for sx, sy in seeds:
        if 0 <= sx < w and 0 <= sy < h and not outside[sy][sx]:
            wall[sy][sx] = True
            q.append((sx, sy))

    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not wall[ny][nx] and not outside[ny][nx] and not barrier[ny][nx]:
                r, g, b = px[nx, ny]
                lum = 0.299 * r + 0.587 * g + 0.114 * b
                sat = max(r, g, b) - min(r, g, b)
                if lum >= 184 and sat <= 22 and (r - b) <= 9:
                    wall[ny][nx] = True
                    q.append((nx, ny))

    badge_suit = [[False] * w for _ in range(h)]
    badge_bg = [[False] * w for _ in range(h)]
    if has_badge:
        for y in range(h):
            for x in range(w):
                if math.hypot(x - bcx, y - bcy) <= br + 3:
                    shoulder_x = w * 0.880 + (y - h * 0.717) * 0.16
                    if x <= shoulder_x and y >= int(h * 0.713):
                        badge_suit[y][x] = True
                    else:
                        badge_bg[y][x] = True

    mask_img = Image.new("L", (w, h), 0)
    mpx = mask_img.load()
    clean_rgb = im.copy()
    crpx = clean_rgb.load()

    for y in range(h):
        for x in range(w):
            if badge_suit[y][x]:
                mpx[x, y] = 255
                crpx[x, y] = (29, 30, 35)
            elif not outside[y][x] and not wall[y][x] and not badge_bg[y][x]:
                mpx[x, y] = 255

    # Remove bright 1-2px studio fringe halo around outer hair silhouette
    for y in range(int(h * 0.025), int(h * 0.30)):
        for x in range(int(w * 0.20), int(w * 0.78)):
            if mpx[x, y] == 255:
                r, g, b = crpx[x, y]
                lum = 0.299 * r + 0.587 * g + 0.114 * b
                near_wall = any(
                    0 <= x + dx < w and 0 <= y + dy < h and wall[y + dy][x + dx]
                    for dx in (-2, -1, 0, 1, 2)
                    for dy in (-2, -1, 0, 1, 2)
                )
                if near_wall and lum > 155 and abs(r - b) < 12:
                    mpx[x, y] = 0

    mask_img = mask_img.filter(ImageFilter.MedianFilter(3))
    # Slightly tighten hair/shoulder mask by 1px to strip studio-wall anti-aliasing fringe
    mask_tight = mask_img.filter(ImageFilter.MinFilter(3))
    mask_soft = mask_tight.filter(ImageFilter.GaussianBlur(0.8))
    # Eroded interior mask prevents outer boundary from triggering false interior edges
    mask_inner = mask_tight.filter(ImageFilter.MinFilter(7))

    # Replace studio background pixels with dark suit/hair neutral BEFORE unsharp & LANCZOS
    # so the white wall never causes bright ringing halos along hair or suit shoulders.
    mtpx = mask_tight.load()
    for y in range(h):
        for x in range(w):
            if mtpx[x, y] < 128:
                crpx[x, y] = (26, 28, 34)

    crop_box = (52, 16, 520, 484)
    crop_gray = clean_rgb.crop(crop_box).convert("L")
    crop_mask = mask_soft.crop(crop_box)
    crop_inner = mask_inner.crop(crop_box)

    # Local facial tonal clarity (preserves natural proportions while crisping eyes, nose, lips, collar, tie)
    enhanced = ImageOps.autocontrast(crop_gray, cutoff=0.5)
    enhanced = enhanced.filter(ImageFilter.UnsharpMask(radius=2.6, percent=175, threshold=3))

    # Interior structural edges + subtle clean outer contour rim
    raw_edges = crop_gray.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(0.7))
    silhouette_rim = crop_mask.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(0.6))

    lum_grid = enhanced.resize((GRID_SIZE, GRID_SIZE), Image.Resampling.LANCZOS)
    mask_grid = crop_mask.resize((GRID_SIZE, GRID_SIZE), Image.Resampling.LANCZOS)
    inner_grid = crop_inner.resize((GRID_SIZE, GRID_SIZE), Image.Resampling.LANCZOS)
    edge_grid = raw_edges.resize((GRID_SIZE, GRID_SIZE), Image.Resampling.LANCZOS)
    rim_grid = silhouette_rim.resize((GRID_SIZE, GRID_SIZE), Image.Resampling.LANCZOS)

    # Combine interior facial/lapel detail edges with clean outer contour rim
    lpx = lum_grid.load()
    m_px = mask_grid.load()
    ipx = inner_grid.load()
    epx = edge_grid.load()
    rpx = rim_grid.load()

    lum_bytes = bytearray()
    mask_bytes = bytearray()
    rim_bytes = bytearray()

    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            lum_bytes.append(lpx[x, y])
            mask_bytes.append(m_px[x, y])
            # Weight clean outer contour + interior collar/facial contrast edges smoothly
            interior_e = int(epx[x, y] * (ipx[x, y] / 255.0) * 0.65)
            outer_r = int(rpx[x, y] * 0.85)
            rim_bytes.append(min(255, max(interior_e, outer_r)))

    def encode(raw: bytes) -> str:
        return base64.b64encode(zlib.compress(bytes(raw), level=9)).decode("ascii")

    return {
        "version": 1,
        "width": GRID_SIZE,
        "height": GRID_SIZE,
        "encoding": "zlib+base64",
        "source_crop": list(crop_box),
        "luminance": encode(lum_bytes),
        "mask": encode(mask_bytes),
        "rim": encode(rim_bytes),
    }


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 scripts/extract_portrait.py <source-photo>")
    payload = extract(Path(sys.argv[1]))
    TARGET.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {TARGET} ({TARGET.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
