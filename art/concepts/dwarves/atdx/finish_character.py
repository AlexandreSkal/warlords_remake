"""Finish the drawn views of the Titan on pure white (T513, from the Griffon).

    python3 finish_character.py front <front.png> <out.png>                  2048 px square, 94 % of the height
    python3 finish_character.py sheet <front.png> <side.png> <back.png> <out.png>  the three at one scale

Every view runs from the tip of the pole to the soles, 5.6 m, so its height gives the scale.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL, SHEET, GAP = 2048, 0.94, 1500, 90


def cut(path):
    """The group alone, cropped, everything round it pure white."""
    im = Image.open(path).convert("RGB")
    px = np.asarray(im).astype(int)
    pale = (px.min(2) > 238) & (px.max(2) - px.min(2) < 10)
    fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    w, h = im.size
    seeds = [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 8)]
    for seed in seeds:
        if fill.getpixel(seed) == 255:
            ImageDraw.floodfill(fill, seed, 128)
    group = np.asarray(fill) != 128
    rows, cols = np.where(group.sum(1) > 6)[0], np.where(group.sum(0) > 1)[0]
    box = (cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)
    return Image.fromarray(np.where(group[..., None], px, 255).astype("uint8")).crop(box)


def high(im, height):
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


if sys.argv[1] == "front":
    im = high(cut(sys.argv[2]), round(SIZE * FILL))
    out = Image.new("RGB", (SIZE, SIZE), "white")
    out.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
else:
    views = [high(cut(p), SHEET) for p in sys.argv[2:-1]]
    out = Image.new("RGB", (sum(v.width for v in views) + GAP * (len(views) + 1), SHEET + 2 * GAP), "white")
    x = GAP
    for v in views:
        out.paste(v, (x, GAP))
        x += v.width + GAP
        print("width in metres:", round(v.width / SHEET * 5.6, 2))
out.save(sys.argv[-1], optimize=True)
print(out.size)
