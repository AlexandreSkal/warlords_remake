"""Finish a drawn view of the Eagle: 2048 px square, wings 90 % of the width, pure white background (T321).

    python3 finish_character.py <drawn.png> <out.png>
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL = 2048, 0.90

im = Image.open(sys.argv[1]).convert("RGB")
px = np.asarray(im).astype(int)
# The background is a nearly white grain: flood it from the corners, so white feathers stay.
pale = (px.min(2) > 238) & (px.max(2) - px.min(2) < 10)
fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
w, h = im.size
seeds = [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 8)]
for seed in seeds:
    if fill.getpixel(seed) == 255:
        ImageDraw.floodfill(fill, seed, 128)
bird = np.asarray(fill) != 128
# Single stray grains are not the bird; the margin keeps thin ends such as the beak.
rows, cols = np.where(bird.sum(1) > 6)[0], np.where(bird.sum(0) > 2)[0]
box = (cols[0], max(rows[0] - 8, 0), cols[-1] + 1, min(rows[-1] + 9, h))
clean = Image.fromarray(np.where(bird[..., None], px, 255).astype("uint8")).crop(box)
k = SIZE * FILL / clean.width
clean = clean.resize((round(clean.width * k), round(clean.height * k)), Image.LANCZOS)
out = Image.new("RGB", (SIZE, SIZE), "white")
out.paste(clean, ((SIZE - clean.width) // 2, (SIZE - clean.height) // 2))
out.save(sys.argv[2], optimize=True)
print("bird", box, "scale %.2f" % k)
