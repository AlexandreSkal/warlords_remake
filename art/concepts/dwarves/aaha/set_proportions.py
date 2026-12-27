"""The drawn front of the Harpy with the right span, as the guide of the next drawing (T520).

    python3 set_proportions.py <front.png 1254 px> <out.png>

VA01 has a span of 1.1 heights, the original 1.7. Each row of the wing is stretched outwards from the edge
of hair, arm and hand, so the body stays as drawn. The left half (of the picture) is mirrored below the
hips, so that both shanks stand alike. A guide, not a finished picture: the feathers get wider.
"""
import sys

import numpy as np
from PIL import Image

SPAN = 1.65
# Edge between wing and body on the left of the picture: (y, x).
EDGE = [(0, 505), (130, 500), (240, 520), (262, 535), (285, 480), (330, 462), (450, 440), (520, 412), (600, 388), (625, 350), (1254, 300)]
KNEES = 700

px = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
h, w, _ = px.shape
drawn = px.min(2) < 225
rows, cols = np.where(drawn.sum(1) > 3)[0], np.where(drawn.sum(0) > 3)[0]
middle, tip = w // 2, cols[0]
half = round(SPAN * (rows[-1] - rows[0]) / 2)
wide = half + 90
ys, xs = zip(*EDGE)


def left_half(px):
    """Everything left of the middle, on a canvas `wide` pixels wide."""
    out = np.full((h, wide, 3), 255.)
    for y in range(h):
        edge = np.interp(y, ys, xs)
        to = np.arange(wide) - wide + middle             # column of each pixel in the drawing, before stretching
        k = (edge - (middle - half)) / (edge - tip)
        source = np.where((to < edge) & (y < 800), edge - (edge - to) / k, to)
        for c in range(3):
            out[y, :, c] = np.interp(source, np.arange(w), px[y, :, c], left=255, right=255)
    return out


left, right = left_half(px), left_half(px[:, ::-1])
right[KNEES:] = left[KNEES:]
Image.fromarray(np.hstack([left, right[:, ::-1]]).clip(0, 255).astype("uint8")).save(sys.argv[2])
print("span", 2 * half, "height", rows[-1] - rows[0])
