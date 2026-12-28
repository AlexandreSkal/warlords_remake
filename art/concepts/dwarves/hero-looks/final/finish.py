"""Finish a drawn figure or weapon of a hero body (T597): pure white round it, team blue, 2048 px square.

    python3 finish.py <picture.png> <out.png>

As finish_character.py of the Dwarf Hero, but the MEAN of the cloth becomes the team blue: that script goes by the median,
and folds with deep shadows came out far too bright.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL, TEAM = 2048, 0.92, np.array([0x2F, 0x5F, 0xA8], float)
im = Image.open(sys.argv[1]).convert("RGB")
px = np.asarray(im).astype(int)
pale = (px.min(2) > 236) & (px.max(2) - px.min(2) < 12)
fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
w, h = im.size
for seed in [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 8)]:
    if fill.getpixel(seed) == 255:
        ImageDraw.floodfill(fill, seed, 128)
subject = np.asarray(fill) != 128
rows, cols = np.where(subject.sum(1) > 3)[0], np.where(subject.sum(0) > 3)[0]
px = np.where(subject[..., None], px, 255).astype(float)[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
r, g, b = px[..., 0], px[..., 1], px[..., 2]
cloth = (b > 1.45 * r) & (b > 1.2 * g) & (b - r > 45)
if cloth.sum() > 5000:
    light = px[cloth] @ np.array([0.3, 0.59, 0.11])
    before = px[cloth].mean(0)
    team = TEAM * 0.92 * (light / light.mean())[:, None]
    drawn = px[cloth] * (TEAM @ [0.3, 0.59, 0.11] * 0.92 / light.mean())
    px[cloth] = np.clip(0.4 * team + 0.6 * drawn, 0, 215)  # some of the drawn grey stays: worn wool
    print("cloth", before.round(), "->", px[cloth].mean(0).round())
im = Image.fromarray(px.round().astype("uint8"))
scale = SIZE * FILL / max(im.size)
im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
out = Image.new("RGB", (SIZE, SIZE), "white")
out.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
out.save(sys.argv[2], optimize=True)
