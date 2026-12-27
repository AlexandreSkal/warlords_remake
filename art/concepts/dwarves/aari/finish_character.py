"""Finish the drawn views of the Griffon on pure white (T495, from the Eagle).

    python3 finish_character.py front <drawn.png> <out.png>            2048 px square, wings 90 % of the width
    python3 finish_character.py sheet <above.png> <side.png> <out.png>  both at the same scale, side by side
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL = 2048, 0.90
SPAN, BODY = 1500, 0.56   # sheet: pixels of the wing span; beak to rump in spans (wbc2-details.md)
BEAK_TO_RUMP = 0.843      # part of the side picture's width; the rest is the hanging tail and the wing


def cut(path):
    """The animal alone, cropped, everything round it pure white."""
    im = Image.open(path).convert("RGB")
    px = np.asarray(im).astype(int)
    # The background is a nearly white grain: flood it from the corners, so white feathers stay.
    pale = (px.min(2) > 238) & (px.max(2) - px.min(2) < 10)
    fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    w, h = im.size
    seeds = [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 8)]
    for seed in seeds:
        if fill.getpixel(seed) == 255:
            ImageDraw.floodfill(fill, seed, 128)
    beast = np.asarray(fill) != 128
    # Single stray grains are not the beast; the margin keeps thin ends such as the beak.
    rows, cols = np.where(beast.sum(1) > 6)[0], np.where(beast.sum(0) > 2)[0]
    box = (cols[0], max(rows[0] - 8, 0), cols[-1] + 1, min(rows[-1] + 9, h))
    return Image.fromarray(np.where(beast[..., None], px, 255).astype("uint8")).crop(box)


def scaled(im, k):
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


if sys.argv[1] == "front":
    im = cut(sys.argv[2])
    im = scaled(im, SIZE * FILL / im.width)
    out = Image.new("RGB", (SIZE, SIZE), "white")
    out.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
else:
    above, side = cut(sys.argv[2]), cut(sys.argv[3])
    above = scaled(above, SPAN / above.width)
    side = scaled(side, SPAN * BODY / (side.width * BEAK_TO_RUMP))
    h = max(above.height, side.height) + 160
    out = Image.new("RGB", (above.width + side.width + 300, h), "white")
    out.paste(above, (100, (h - above.height) // 2))
    out.paste(side, (above.width + 200, (h - side.height) // 2))
out.save(sys.argv[-1], optimize=True)
print(out.size)
