"""Optional static build from pinned public source checkouts. See tests/SOURCES.md."""
from pathlib import Path
import subprocess
import sys
from io import BytesIO
from PIL import Image, ImageDraw, ImageFilter
from theme_tokens import GALLERY_WIDTH, GALLERY_INK, GALLERY_PAPER

REVISIONS = {
    "AgentOs": "0ea98939f61656f7dfd8f16dc11ed758519ad093",
    "aurel-app": "40178d588b51f7dbb63ae1d371b853db6139895d",
    "zura": "67cb0b3526cf9719264ccebcfd43c6b95a571bfe",
}


def capture(repo, name):
    folder = "docs/screens" if repo == "zura" else "assets/screenshots"
    ref = f"{REVISIONS[repo]}:{folder}/{name}.png"
    raw = subprocess.check_output(["git", "-C", str(Path(sys.argv[1])/repo), "show", ref])
    return Image.open(BytesIO(raw)).convert("RGB")


def paper(h, tones):
    ramp = Image.linear_gradient("L").resize((GALLERY_WIDTH, h))
    return Image.composite(Image.new("RGB", ramp.size, tones[1]),
                           Image.new("RGB", ramp.size, tones[0]), ramp)


def place(canvas, shot, x, y, width, radius=18):
    size = (width, round(width*shot.height/shot.width))
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width-1, size[1]-1), radius, 255)
    shade = Image.new("L", canvas.size)
    shade.paste(mask, (x, y+18))
    canvas.paste("#081838", (0, 0, *canvas.size), shade.filter(ImageFilter.GaussianBlur(32)).point(lambda v: v//4))
    canvas.paste(shot.resize(size, Image.Resampling.LANCZOS), (x, y), mask)
    ImageDraw.Draw(canvas, "RGBA").rounded_rectangle((x, y, x+width-1, y+size[1]-1), radius,
                                                    outline=(240, 248, 255, 125), width=2)


def save(image, name):
    path = Path(__file__).resolve().parents[1]/"assets"/"projects"/name/"interface.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, quality=91, optimize=True, progressive=True, subsampling=0)


if __name__ == "__main__":
    # Two separate crops of the same offline test task.
    canvas = paper(596, GALLERY_INK)
    place(canvas, capture("AgentOs","assistant-dark").crop((229, 342, 832, 809)), 40, 65, 602)
    place(canvas, capture("AgentOs","tasks-inspector").crop((654, 213, 1266, 820)), 680, 35, 720)
    save(canvas, "agentos")

    canvas = paper(780, GALLERY_PAPER)
    for name, x, y, size in [("06-social-light", 1000, 130, 370),
                             ("04-chats-light", 62, 76, 450),
                             ("13-conversation-dark", 546, 26, 414)]:
        place(canvas, capture("aurel-app",name), x, y, size, 28)
    save(canvas, "aurel")

    canvas = paper(720, ("#23182A", "#100E19"))
    place(canvas, capture("zura", "zura-v4-macos-home-dark"), 326, 42, 1068)
    place(canvas, capture("zura", "zura-v4-android-now-playing"), 48, 78, 314, 31)
    save(canvas, "zura")
