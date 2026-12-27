"""Finish the drawn pictures of the final concept (T567): pure white round the subject, the team blue, 2048 px square.

    python3 finish_character.py <picture.png> <out.png> [<picture whose gold to match>]

The generator draws the cloth too bright: it gets the hue of #2F5FA8, a little darker, with its own light and dark folds.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL, TEAM = 2048, 0.92, np.array([0x2F, 0x5F, 0xA8], float)


def cut(path):
    """The subject, cropped, everything round it pure white."""
    im = Image.open(path).convert("RGB")
    px = np.asarray(im).astype(int)
    pale = (px.min(2) > 236) & (px.max(2) - px.min(2) < 12)
    fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    w, h = im.size
    for seed in [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 8)]:
        if fill.getpixel(seed) == 255:
            ImageDraw.floodfill(fill, seed, 128)
    subject = np.asarray(fill) != 128
    rows, cols = np.where(subject.sum(1) > 3)[0], np.where(subject.sum(0) > 3)[0]
    out = np.where(subject[..., None], px, 255).astype(float)
    return out[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]


def cloth(px):
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    return (b > 1.45 * r) & (b > 1.2 * g) & (b - r > 45)


def gold(px):
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    return (r > 90) & (r > g) & (g > 1.35 * b) & (g > 0.66 * r)


def move(px, mask, target):
    """The mean colour of the mask becomes the target; light and dark stay in proportion."""
    px[mask] = np.clip(px[mask] * (target / px[mask].mean(0)), 0, 255)


px = cut(sys.argv[1])
if cloth(px).sum() > 500:
    mask = cloth(px)
    light = px[mask] @ np.array([0.3, 0.59, 0.11])
    px[mask] = np.clip(TEAM * 0.88 * (light / np.median(light))[:, None], 0, 255)
if len(sys.argv) > 3:
    other = cut(sys.argv[3])
    move(px, gold(px), other[gold(other)].mean(0))
im = Image.fromarray(px.round().astype("uint8"))
scale = SIZE * FILL / max(im.size)
im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
out = Image.new("RGB", (SIZE, SIZE), "white")
out.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
out.save(sys.argv[2], optimize=True)
print(sys.argv[2], im.size)
