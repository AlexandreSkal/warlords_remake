"""Do the four sides of every piece of the Titan match? (T518)

    python3 check_views.py <folder with item-side.png>

Without perspective the back is the front mirrored and the right the left mirrored, all at one
height, inside the picture and on pure white. Renders must agree almost exactly; the drawn
pieces have looser limits, and the yellow or gold band must also lie at one height.
"""
import sys

import numpy as np
from PIL import Image

RENDERED = ("throne", "standard", "pole", "hammer", "shield")
DRAWN = ("king", "bearer", "helmet")
bad = 0


def share(a, b):
    return (a & b).sum() / (a | b).sum()


def band(px):
    """First and last row of the largest yellow or gold band, in parts of the frame."""
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    rows = ((r > 140) & (g > 80) & (b < 75) & (r - b > 95)).sum(1) > 60
    edges = np.flatnonzero(np.diff(np.concatenate([[0], rows.astype(int), [0]])))
    runs = edges.reshape(-1, 2)
    lo, hi = runs[np.argmax(runs[:, 1] - runs[:, 0])]
    return np.array([lo, hi]) / len(px)


for item in RENDERED + DRAWN:
    mask, bands = {}, []
    for side in ("front", "left", "back", "right"):
        px = np.asarray(Image.open(f"{sys.argv[1]}/{item}-{side}.png").convert("RGB")).astype(int)
        assert px.shape == (2048, 2048, 3), (item, side, px.shape)
        border = np.concatenate([px[0], px[-1], px[:, 0], px[:, -1]])
        assert (border == 255).all(), f"{item} {side}: background"
        mask[side] = px.min(2) < 250  # polished steel is nearly white
        if item in DRAWN:
            bands.append(band(px))
    rows = [np.flatnonzero(m.sum(1) > 2)[[0, -1]] for m in mask.values()]
    height = np.ptp(rows, axis=0).max() / 2048
    a, b = share(mask["front"], mask["back"][:, ::-1]), share(mask["left"], mask["right"][:, ::-1])
    level = np.ptp(bands, axis=0).max() if bands else 0
    ok = height < .006 and (a > .985 and b > .985 if item in RENDERED else a > .90 and b > .95 and level < .03)
    bad += not ok
    print(f"{item:9} heights differ {height:.2%}  front/back {a:.1%}  left/right {b:.1%}  band {level:.2%}  {'ok' if ok else 'BAD'}")
sys.exit(bad > 0)
