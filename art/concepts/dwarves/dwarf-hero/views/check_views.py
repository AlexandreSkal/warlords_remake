"""Do the four sides of every piece of the Dwarf Hero match? (T572)

    python3 check_views.py <folder with item-side.png>

Without perspective the back is the front mirrored and the right the left mirrored, all at one height,
inside the picture and on pure white. Renders must agree almost exactly, the drawn body within looser
limits, and its blue sash must lie at one height on all sides.
"""
import sys

import numpy as np
from PIL import Image

bad = 0
for item in ("body", "standard", "hammer", "headband"):
    drawn, mask, sash = item == "body", {}, []
    for side in ("front", "left", "back", "right"):
        px = np.asarray(Image.open(f"{sys.argv[1]}/{item}-{side}.png").convert("RGB")).astype(int)
        assert px.shape == (2048, 2048, 3), (item, side, px.shape)
        assert (np.concatenate([px[0], px[-1], px[:, 0], px[:, -1]]) == 255).all(), f"{item} {side}: background"
        mask[side] = px.min(2) < 250
        if drawn:
            sash.append(np.flatnonzero(((px[..., 2] - px[..., 0]) > 60).sum(1) > 200)[[0, -1]] / 2048)
    share = lambda a, b: (a & b[:, ::-1]).sum() / (a | b[:, ::-1]).sum()
    height = np.ptp([np.flatnonzero(m.sum(1) > 2)[[0, -1]] for m in mask.values()], axis=0).max() / 2048
    a, b = share(mask["front"], mask["back"]), share(mask["left"], mask["right"])
    level = np.ptp(sash, axis=0).max() if drawn else 0
    ok = height < .006 and level < .01 and min(a, b) > (.93 if drawn else .985)
    bad += not ok
    print(f"{item:9} heights differ {height:.2%}  front/back {a:.1%}  left/right {b:.1%}  sash {level:.2%}  {'ok' if ok else 'BAD'}")
sys.exit(bad > 0)
