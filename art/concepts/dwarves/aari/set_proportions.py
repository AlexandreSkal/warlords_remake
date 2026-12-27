"""Guides for the views from above and the side, at the sizes of wbc2-details.md (T495).

    python3 set_proportions.py <first sheet 1254x1254> <above-guide.png> <side-guide.png>

ImageGen drew the body from above too short (0.33 of the span, not 0.56) and the raised wing
of the side a third too long. The pieces are moved and stretched here; ImageGen redraws them clean.
"""
import sys

from PIL import Image, ImageDraw

sheet = Image.open(sys.argv[1]).convert("RGB")


def ink(im):
    return im.convert("L").point(lambda v: 255 if v < 244 else 0)


def put(out, im, at):
    out.paste(im, at, ink(im))


# From above: span 1210 px, so beak to mane end 312, mane end to rump 370, tail 0.2 of the span.
above = Image.new("RGB", (1254, 1100), "white")
for x0, x1 in ((0, 545), (712, 1254)):
    wing = sheet.crop((x0, 90, x1, 330))
    put(above, wing.resize((wing.width, 312), Image.LANCZOS), (x0, 190))
y = 40
for y0, y1, tall in ((22, 250, 312), (250, 424, 375), (424, 612, 235)):
    x0, x1 = (540, 716) if y1 < 440 else (606, 650)   # without the hind paws beside the tail
    put(above, sheet.crop((x0, y0, x1, y1)).resize((x1 - x0, tall), Image.LANCZOS), (x0, y))
    y += tall
above.save(sys.argv[2])

# From the side: the raised wing 0.75 as long, round its root; plain fur where it lay on the back.
side = sheet.crop((250, 540, 1040, 1254))
ImageDraw.Draw(side).rectangle((340, 0, 420, 74), fill="white")   # tail tuft of the view above it
outline = [(282, 385), (268, 335), (285, 245), (330, 170), (530, 35), (560, 0), (790, 0), (790, 240), (560, 350), (470, 385), (300, 428)]
mask = Image.new("L", side.size, 0)
ImageDraw.Draw(mask).polygon(outline, fill=255)
wing = Image.new("RGB", side.size, "white")
wing.paste(side, (0, 0), mask)
draw = ImageDraw.Draw(side)
draw.polygon(outline, fill="white")
draw.polygon([(262, 345), (300, 372), (380, 388), (470, 384), (500, 440), (280, 440)], fill=(178, 135, 90))
k, (rx, ry) = 0.75, (285, 385)
put(side, wing.resize((round(side.width * k), round(side.height * k)), Image.LANCZOS), (round(rx * (1 - k)), round(ry * (1 - k))))
side.save(sys.argv[3])
