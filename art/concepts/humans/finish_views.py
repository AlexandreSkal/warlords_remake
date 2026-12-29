"""Four views of a T-pose on one height and scale, 2048 px, pure white (T607).

    python3 finish_views.py <folder with tpose.png, side.png, back.png> <out folder> [--right <picture>]

The figure of every view gets the height of the front one, the back also its middle. right.png is the left side
mirrored unless --right gives one. Prints how far each drawing was off before.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps

SIZE, WIDE = 2048, .90
src, out = sys.argv[1:3]; right = sys.argv[sys.argv.index("--right") + 1] if "--right" in sys.argv else None
os.makedirs(out, exist_ok=True)


def figure(path):
    im = Image.open(path).convert("RGB"); px = np.asarray(im).astype(int)
    pale = (px.min(2) > 234) & (px.max(2) - px.min(2) < 14)
    fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy(); w, h = im.size
    for seed in [(x, y) for x in range(0, w, 6) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(0, h, 6)]:
        if fill.getpixel(seed) == 255: ImageDraw.floodfill(fill, seed, 128)
    a = np.asarray(fill) != 128
    rows, cols = np.where(a.sum(1) > 3)[0], np.where(a.sum(0) > 3)[0]
    return Image.fromarray(np.where(a[..., None], px, 255).astype("uint8")).crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1))


front = figure(os.path.join(src, "tpose.png")); k = SIZE * WIDE / max(front.size); height = round(front.height * k)
views = {"front": front, "left": figure(os.path.join(src, "side.png")), "back": figure(os.path.join(src, "back.png"))}
views["right"] = figure(right) if right else ImageOps.mirror(views["left"])
for name, im in views.items():
    s = height / im.height; w = round(im.width * s)
    print(name, "drawn", im.size, "scale to the front", round(im.height / front.height, 3), "width", round(w / SIZE, 3))
    page = Image.new("RGB", (SIZE, SIZE), "white"); page.paste(im.resize((w, height), Image.LANCZOS), ((SIZE - w) // 2, (SIZE - height) // 2))
    page.save(os.path.join(out, name + ".png"), optimize=True)
