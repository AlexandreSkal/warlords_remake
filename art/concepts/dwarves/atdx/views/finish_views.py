"""The drawn views of king, bearer and helmet at one size on pure white, 2048 px (T518).

    python3 finish_views.py <raw folder> <out folder>

Reads <item>-<side>.png of 1254 px. Every side of an item gets the same height; the front
is 88 % of the frame wide. The right side of the helmet is its left one mirrored.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SIZE, SPAN = 2048, 0.88


def cut(path):
    """The figure alone, cropped; what is joined to the border and pale or a grey shadow is white."""
    im = Image.open(path).convert("RGB")
    px = np.asarray(im).astype(int)
    pale = (px.min(2) > 226) & (np.ptp(px, axis=2) < 9)
    fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    w, h = im.size
    for seed in [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 8)]:
        if fill.getpixel(seed) == 255:
            ImageDraw.floodfill(fill, seed, 128)
    figure = Image.fromarray(np.where(np.asarray(fill) != 128, 255, 0).astype("uint8")).filter(ImageFilter.MedianFilter(3))
    mask = np.asarray(figure) > 0
    rows, cols = np.where(mask.sum(1) > 5)[0], np.where(mask.sum(0) > 2)[0]
    out = Image.fromarray(np.where(mask[..., None], px, 255).astype("uint8"))
    return out.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1))


# The helmet was drawn with its gold band at three heights: rows of knob, band top and band
# bottom of each side, moved to those of the front (rows of the finished 2048 px picture).
LEVEL = {"left": (958, 1270, 1389), "back": (923, 1304, 1418)}
FRONT = (920, 1240, 1362)


def level(im, side):
    """Stretch the rows between the marks; top and bottom stay."""
    top = (SIZE - im.height) // 2
    marks = [0, *(r - top for r in FRONT), im.height - 1]
    drawn = [0, *(r - top for r in LEVEL[side]), im.height - 1]
    rows = np.interp(np.arange(im.height), marks, drawn)
    px, lo = np.asarray(im).astype(float), np.floor(rows).astype(int)
    f = (rows - lo)[:, None, None]
    return Image.fromarray((px[lo] * (1 - f) + px[np.minimum(lo + 1, im.height - 1)] * f + .5).astype("uint8"))


for item in ("king", "bearer", "helmet"):
    sides = {s: cut(f"{sys.argv[1]}/{item}-{s}.png") for s in (("front", "left", "back") if item == "helmet" else ("front", "left", "back", "right"))}
    if item == "helmet":
        sides["right"] = ImageOps.mirror(sides["left"])
    height = round(SIZE * SPAN * sides["front"].height / sides["front"].width)
    for side, im in sides.items():
        im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
        if item == "helmet" and side != "front":
            im = level(im, "back" if side == "back" else "left")
        out = Image.new("RGB", (SIZE, SIZE), "white")
        out.paste(im, ((SIZE - im.width) // 2, (SIZE - height) // 2))
        out.save(f"{sys.argv[2]}/{item}-{side}.png", optimize=True)
        print(item, side, im.size)
