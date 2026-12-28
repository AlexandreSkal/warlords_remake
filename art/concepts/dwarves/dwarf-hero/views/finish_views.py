"""The drawn sides of the body at one height on pure white, team blue, 2048 px (T572).

    python3 finish_views.py <folder with body-<side>-raw.png> <out folder>

Nothing on him differs between left and right, so the right side is the left one mirrored.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SIZE, SPAN, TEAM = 2048, 0.88, np.array([0x2F, 0x5F, 0xA8], float) * 0.88  # as in ../finish_character.py


def cut(path):
    """The figure alone, cropped; what is pale or a grey shadow and joined to the border is white."""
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
    out = np.where(mask[..., None], px, 255).astype(float)
    return out[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]


def team(px):
    """The sash gets the team blue and keeps its own light and dark folds."""
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    cloth = (b > 1.45 * r) & (b > 1.2 * g) & (b - r > 45)
    light = px[cloth] @ np.array([0.3, 0.59, 0.11])
    px[cloth] = np.clip(TEAM * (light / np.median(light))[:, None], 0, 255)
    return Image.fromarray(px.round().astype("uint8"))


sides = {s: team(cut(f"{sys.argv[1]}/body-{s}-raw.png")) for s in ("front", "left", "back")}
sides["right"] = ImageOps.mirror(sides["left"])
height = round(SIZE * SPAN * sides["front"].height / sides["front"].width)
for side, im in sides.items():
    im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    out = Image.new("RGB", (SIZE, SIZE), "white")
    out.paste(im, ((SIZE - im.width) // 2, (SIZE - height) // 2))
    out.save(f"{sys.argv[2]}/body-{side}.png", optimize=True)
    print(side, im.size)
