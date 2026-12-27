"""The sheet of the final Firebat: from above and from the side, at one scale (T517).

    python3 make_sheet.py <top.png> <side.png> <out.png>

Both are drawn from muzzle to rear end, so that length gives the scale.
"""
import sys

import numpy as np
from PIL import Image

SIZE, SPAN = (2048, 1536), 1840


def cut(path):
    """The animal on pure white, cropped; the drawn background is a nearly white grain."""
    px = np.asarray(Image.open(path).convert("RGB")).copy()
    px[px.min(2) > 236] = 255
    solid = px.min(2) < 200
    rows, cols = np.where(solid.sum(1) > 1)[0], np.where(solid.sum(0) > 1)[0]
    return Image.fromarray(px).crop((cols[0] - 2, rows[0] - 2, cols[-1] + 3, rows[-1] + 3))


top, side = cut(sys.argv[1]), cut(sys.argv[2])
top = top.resize((SPAN, round(top.height * SPAN / top.width)), Image.LANCZOS)
side = side.resize((top.height, round(side.height * top.height / side.width)), Image.LANCZOS)
gap = (SIZE[1] - top.height - side.height) // 3
out = Image.new("RGB", SIZE, "white")
out.paste(top, ((SIZE[0] - top.width) // 2, gap))
out.paste(side, ((SIZE[0] - side.width) // 2, 2 * gap + top.height))
out.save(sys.argv[3], optimize=True)
print("top", top.size, "side", side.size, "gap", gap)
