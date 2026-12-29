"""Sample the transparent 460 × 480 Surveyor render into printable ASCII."""
from PIL import Image
import sys

im = Image.open(sys.argv[1]).convert("LA").resize((48, 25), Image.Resampling.LANCZOS)
ramp = "@%#*+=-:."
for y in range(im.height):
    row = ""
    for x in range(im.width):
        lum, alpha = im.getpixel((x,y))
        row += ramp[lum*len(ramp)//256] if alpha >= 92 else " "
    if row.strip() or y < im.height - 1:
        print(row.rstrip())
