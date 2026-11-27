"""Render the README header as outlined SVG paths (Clash Display Bold + Twemoji wave)."""
import re
import sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT = "/Users/osman/Library/Fonts/ClashDisplay-Bold.otf"
TEXT = "Hey, I’m Osman"
SIZE = 64           # px font size
PAD = 8
EMOJI_GAP = 0.28    # em

blob = hb.Blob.from_file_path(FONT)
hbfont = hb.Font(hb.Face(blob))
buf = hb.Buffer()
buf.add_str(TEXT)
buf.guess_segment_properties()
hb.shape(hbfont, buf, {"kern": True, "liga": True})

tt = TTFont(FONT)
upem = tt["head"].unitsPerEm
gs = tt.getGlyphSet()
order = tt.getGlyphOrder()
ascent, descent = tt["hhea"].ascent, tt["hhea"].descent
cap = getattr(tt["OS/2"], "sCapHeight", 0) or int(upem * 0.7)
s = SIZE / upem

pen = SVGPathPen(gs)
x = 0
for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
    # font units, y flipped, baseline at ascent
    t = TransformPen(pen, (s, 0, 0, -s, (x + pos.x_offset) * s + PAD, ascent * s + PAD))
    gs[order[info.codepoint]].draw(t)
    x += pos.x_advance
text_w = x * s

# Emoji: sized to ~1.15x cap height, sitting on the baseline
emoji_src = open("wave.svg").read()
inner = re.search(r"<svg[^>]*>(.*)</svg>", emoji_src, re.S).group(1)
e_size = cap * s * 1.25
ex = PAD + text_w + EMOJI_GAP * SIZE
ey = PAD + ascent * s - e_size + 0.08 * e_size
width = ex + e_size + PAD
height = (ascent - descent) * s + 2 * PAD

for name, color in (("header-dark.svg", "#F0F6FC"), ("header-light.svg", "#1F2328")):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="0 0 {width:.2f} {height:.2f}" role="img" aria-label="Hey, I\'m Osman">'
        f'<path fill="{color}" d="{pen.getCommands()}"/>'
        f'<g transform="translate({ex:.2f} {ey:.2f}) scale({e_size/36:.4f})">{inner}</g></svg>\n'
    )
    open(name, "w").write(svg)
print(f"{width:.0f}x{height:.0f}")
