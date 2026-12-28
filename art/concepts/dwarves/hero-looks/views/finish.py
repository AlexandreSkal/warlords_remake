"""The drawn sides of a hero body at one height on pure white, 2048 px, and a check that they match (T599).

    python3 finish.py <folder with front, back, left(, right).png> <out folder>

Without a right side it is the left one mirrored. The cloth goes most of the way to the team blue, as in ../final/finish.py.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SIZE, SPAN, TEAM = 2048, 0.88, np.array([0x2F, 0x5F, 0xA8], float) * .92
src, dst = sys.argv[1:]
os.makedirs(dst, exist_ok=True)


def cut(path):
    """The figure alone, cropped; what is pale and joined to the border is white."""
    im = Image.open(path).convert("RGB")
    px = np.asarray(im).astype(int)
    pale = (px.min(2) > 226) & (np.ptp(px, axis=2) < 9)
    fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    w, h = im.size
    for seed in [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 8)]:
        if fill.getpixel(seed) == 255:
            ImageDraw.floodfill(fill, seed, 128)
    mask = np.asarray(Image.fromarray(np.where(np.asarray(fill) != 128, 255, 0).astype("uint8")).filter(ImageFilter.MedianFilter(3))) > 0
    rows, cols = np.where(mask.sum(1) > 5)[0], np.where(mask.sum(0) > 2)[0]
    px = np.where(mask[..., None], px, 255).astype(float)[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    cloth = (b > 1.45 * r) & (b > 1.2 * g) & (b - r > 45)
    if cloth.sum() > 3000:
        weights = np.array([.3, .59, .11])
        light = px[cloth] @ weights
        px[cloth] = np.clip(.6 * TEAM * (light / light.mean())[:, None] + .4 * px[cloth] * (TEAM @ weights / light.mean()), 0, 215)
    return Image.fromarray(px.round().astype("uint8"))


sides = {s: cut(f"{src}/{s}.png") for s in ("front", "back", "left", "right") if os.path.exists(f"{src}/{s}.png")}
sides.setdefault("right", ImageOps.mirror(sides["left"]))
height = round(SIZE * SPAN * sides["front"].height / sides["front"].width)
mask = {}
for side, im in sides.items():
    im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    out = Image.new("RGB", (SIZE, SIZE), "white")
    out.paste(im, ((SIZE - im.width) // 2, (SIZE - height) // 2))
    out.save(f"{dst}/{side}.png", optimize=True)
    mask[side] = np.asarray(out).min(2) < 250
share = lambda a, b: (a & b[:, ::-1]).sum() / (a | b[:, ::-1]).sum()
print(f"{src.rstrip('/').split('/')[-1]}: front/back {share(mask['front'], mask['back']):.1%}  left/right {share(mask['left'], mask['right']):.1%}")
