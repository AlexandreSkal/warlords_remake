"""Make the egg of the body as high as wide, by a smooth warp of the drawing (T517).

    python3 flatten_body.py <front|side> <drawn.png 1672x941> <out.png>

front: only the belly below the muzzle rises. side: everything behind the neck is scaled in
height round the line of the wing; head and neck stay.
"""
import sys

import numpy as np
from PIL import Image

kind = sys.argv[1]
px = np.asarray(Image.open(sys.argv[2]).convert("RGB")).astype(float)
h, w, _ = px.shape
y, x = np.mgrid[0:h, 0:w].astype(float)


def step(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


if kind == "front":
    # The source row runs faster than the row below the muzzle; the wings lie outside the columns.
    BELLY, HALF, MORE = 505, 150, .35
    inside = (np.abs(x - w / 2) < HALF).astype(float)
    d = np.clip(y - BELLY, 0, None)
    src = y + inside * MORE * d * step(d, 0, 45)
else:
    AXIS, NECK, BODY, K = 405, 380, 640, .87
    k = 1 - (1 - K) * step(x, NECK, BODY)
    src = AXIS + (y - AXIS) / k
src = np.clip(src, 0, h - 1.001)
low = src.astype(int)
part = (src - low)[..., None]
col = x.astype(int)
out = px[low, col] * (1 - part) + px[low + 1, col] * part
Image.fromarray(out.round().astype("uint8")).save(sys.argv[3])
