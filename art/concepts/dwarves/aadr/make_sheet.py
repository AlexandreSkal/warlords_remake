"""The sheet of the final Dragon: from above and from the side, at one scale (T493).

    python3 make_sheet.py <top.png> <side.png> <out.png>

top.png and side.png are the drawings after ../aaeg/finish_character.py (2048 px, white).
Both are drawn from snout to tail, so that length gives the scale.
"""
import sys

from PIL import Image, ImageChops

SIZE, LENGTH = 2048, 1110


def cut(path):
    im = Image.open(path).convert("RGB")
    return im.crop(ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox())


top, side = cut(sys.argv[1]), cut(sys.argv[2])
top = top.resize((round(top.width * LENGTH / top.height), LENGTH), Image.LANCZOS)
side = side.resize((LENGTH, round(side.height * LENGTH / side.width)), Image.LANCZOS)
gap = (SIZE - top.height - side.height) // 3
assert gap > 20 and top.width < SIZE - 80, (gap, top.size, side.size)
out = Image.new("RGB", (SIZE, SIZE), "white")
out.paste(top, ((SIZE - top.width) // 2, gap))
out.paste(side, ((SIZE - side.width) // 2, 2 * gap + top.height))
out.save(sys.argv[3], optimize=True)
print("top", top.size, "side", side.size, "gap", gap)
