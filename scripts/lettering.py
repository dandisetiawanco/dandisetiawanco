"""Optional Inter outline build. Pass the variable TTF from Google Fonts."""
import json
from pathlib import Path
import sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

font = TTFont(sys.argv[1])
face = hb.Face(Path(sys.argv[1]).read_bytes())
shaper = hb.Font(face)


def outline(line,weight,tracking):
    location = {"wght":weight,"opsz":28}
    shaper.set_variations(location)
    glyphs = font.getGlyphSet(location=location)
    buf = hb.Buffer()
    buf.add_str(line)
    buf.guess_segment_properties()
    hb.shape(shaper,buf)
    x = 0
    scale = 1000/face.upem
    pen = SVGPathPen(glyphs,ntos=lambda n:str(round(n)))
    for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
        transform = (scale,0,0,-scale,x+pos.x_offset*scale,-pos.y_offset*scale)
        glyphs[font.getGlyphName(info.codepoint)].draw(TransformPen(pen,transform))
        x += pos.x_advance*scale+tracking
    return [round(x-tracking),pen.getCommands()]


lines = [("Dandi Setiawan",680,-38),("Full-Stack Engineer & AI Engineer",510,-15),
         ("Building software. Engineering AI.",420,-10)]
target = Path(__file__).resolve().parents[1]/"design/lettering.json"
target.write_text(json.dumps([outline(*line) for line in lines])+"\n")
