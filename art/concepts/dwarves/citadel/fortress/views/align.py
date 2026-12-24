"""Puts one side on its block guide: same width, same centre, same lowest point (T293).

    python3 align.py <picture.png> <guide> <out.png>

2048 x 2048 on pure white. Prints the change of scale and how much of the outline
fits the guide (overlap of both shapes, 1 is perfect).
"""
import sys
import numpy as np
from PIL import Image, ImageDraw

N = 2048
picture, guide, out = sys.argv[1:]


def shape(im):
    """Everything that is not background: white reached from the border."""
    white = Image.fromarray((np.asarray(im).min(2) > 232).astype("uint8") * 255).convert("L")
    for corner in ((0, 0), (N - 1, 0), (0, N - 1), (N - 1, N - 1)):
        if white.getpixel(corner) == 255:
            ImageDraw.floodfill(white, corner, 128)
    return np.asarray(white) != 128


def box(m):
    ys, xs = np.where(m.sum(1) > 8)[0], np.where(m.sum(0) > 8)[0]
    return xs[0], xs[-1], ys[-1]


im = Image.open(picture).convert("RGB").resize((N, N), Image.LANCZOS)
a = np.asarray(im).copy()
a[~shape(im)] = 255
im = Image.fromarray(a)
target = shape(Image.open(guide).convert("RGB").resize((N, N), Image.LANCZOS))
(l, r, b), (gl, gr, gb) = box(shape(im)), box(target)
k = (gr - gl) / (r - l)
moved = im.resize((round(N * k),) * 2, Image.LANCZOS)
im = Image.new("RGB", (N, N), "white")
im.paste(moved, (round((gl + gr) / 2 - (l + r) / 2 * k), round(gb - b * k)))
im.save(out)
m = shape(im)
print(f"{out}: scale {k:.3f}, overlap {(m & target).sum() / (m | target).sum():.3f}")
