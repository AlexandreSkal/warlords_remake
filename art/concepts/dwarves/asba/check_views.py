"""Do the four sides of every part match? (T337)

    python check_views.py <folder with the pictures of render_parts.sh and level_head.py>

Seen without perspective, the back must be the front mirrored and the right the left
mirrored, all four at the same height, inside the picture and on pure white.
"""
import sys

import numpy as np
from PIL import Image

bad = 0
for part in ("body", "wheel", "log", "sling", "head"):
    mask = {}
    for side in ("front", "left", "back", "right"):
        pixels = np.asarray(Image.open(f"{sys.argv[1]}/{part}-{side}.png").convert("RGB")).astype(int)
        mask[side] = pixels.min(axis=2) < 235
        assert (pixels[0] == 255).all() and (pixels[-1] == 255).all(), f"{part} {side}: background"
    size = len(mask["front"])
    rows = {s: np.flatnonzero(m.any(axis=1))[[0, -1]] for s, m in mask.items()}
    fill = max(np.ptp(np.flatnonzero(m.any(axis=a))) + 1 for m in mask.values() for a in (0, 1)) / size
    spread = np.ptp(list(rows.values()), axis=0).max() / size
    same = [(mask[a] & mask[b][:, ::-1]).sum() / (mask[a] | mask[b][:, ::-1]).sum() for a, b in (("front", "back"), ("left", "right"))]
    # The head is drawn, not rendered: its sides may differ a little more.
    apart, alike = (.01, .93) if part == "head" else (.004, .97)
    ok = fill <= .92 and fill >= .70 and spread < apart and min(same) > alike
    bad += not ok
    print(f"{part:6} fills {fill:.0%}, heights differ {spread:.2%}, front/back {same[0]:.1%}, left/right {same[1]:.1%} {'ok' if ok else 'CHECK'}")
sys.exit(bad)
