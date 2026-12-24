"""Finish the Daemon T-pose body, wing, whip and their four sides (T298): 2048 px,
pure white, one height per item, plus a preview with the wings on.

Usage: finish-views.py DRAWN_FOLDER OUT_FOLDER
DRAWN_FOLDER: {body,wing}-{front,left,back,right}.png (no wing-back) and whip-front.png.
Needs numpy, Pillow and scipy.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

SIZE = 2048
src, dst = Path(sys.argv[1]), Path(sys.argv[2])


def clean(im):
    """White outside the figure, without touching teeth or light spots in it."""
    a = np.asarray(im.convert("RGB")).copy()
    pale = (a.min(2) > 228) & (a.max(2).astype(int) - a.min(2) < 14)
    areas, _ = ndimage.label(pale)
    outside = {areas[0, 0], areas[-1, a.shape[1] // 2]} - {0}
    a[np.isin(areas, list(outside))] = 255
    return Image.fromarray(a)


def box(im):
    solid = np.asarray(im).min(2) < 200
    rows, cols = np.flatnonzero(solid.sum(1) > 2), np.flatnonzero(solid.sum(0) > 2)
    return cols[0], rows[0], cols[-1] + 1, rows[-1] + 1


def finish(im, height, name):
    """Same height for every side, centred in the frame."""
    x0, y0, x1, y1 = box(im)
    ky = height / (y1 - y0)
    print(f"{name}: drawn top {y0}, bottom {y1}, width {x1 - x0}, scale {ky:.3f}")
    ox, oy = SIZE / 2 - ky * (x0 + x1) / 2, (SIZE - height) / 2 - ky * y0
    out = im.transform((SIZE, SIZE), Image.AFFINE, (1 / ky, 0, -ox / ky, 0, 1 / ky, -oy / ky),
                       Image.BICUBIC, fillcolor=(255, 255, 255))
    out = clean(out)
    path = dst / name
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, optimize=True)
    return out


front = clean(Image.open(src / "body-front.png"))
x0, y0, x1, y1 = box(front)
height = 0.88 * SIZE * (y1 - y0) / (x1 - x0)
body = finish(front, height, "body/front.png")
for side in ("left", "back", "right"):
    finish(clean(Image.open(src / f"body-{side}.png")), height, f"body/{side}.png")

wing = finish(clean(Image.open(src / "wing-front.png")), 0.88 * SIZE, "wing/front.png")
wing.transpose(Image.FLIP_LEFT_RIGHT).save(dst / "wing/back.png", optimize=True)
for side in ("left", "right"):
    finish(clean(Image.open(src / f"wing-{side}.png")), 0.88 * SIZE, f"wing/{side}.png")

# The whip is round: every side looks the same.
whip = finish(clean(Image.open(src / "whip-front.png")), 0.92 * SIZE, "whip/front.png")
for side in ("left", "back", "right"):
    whip.save(dst / f"whip/{side}.png", optimize=True)

# Preview: sizes and places measured on concept/character v001 (1932 px picture).
k = SIZE / 1932
canvas = Image.new("RGB", (SIZE, SIZE), "white")


def paste(im, h, left, top):
    part = im.crop(tuple(int(v) for v in box(im)))
    part = part.resize((round(part.width * h * k / part.height), round(h * k)), Image.LANCZOS)
    mask = Image.fromarray(np.where(np.asarray(part).min(2) < 250, 255, 0).astype("uint8"))
    x = SIZE / 2 - part.width / 2 if left is None else SIZE / 2 + left * k
    canvas.paste(part, (round(x), round(top * k)), mask)


paste(wing, 890, 100, 325)
canvas = Image.composite(canvas, canvas.transpose(Image.FLIP_LEFT_RIGHT),
                         Image.fromarray(np.where(np.arange(SIZE)[None].repeat(SIZE, 0) >= SIZE // 2, 255, 0).astype("uint8")))
paste(body, 858, None, 750)
canvas.save(dst / "with-wings.png", optimize=True)
