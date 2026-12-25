"""Do the four sides of the mine and of its stages match? (T342)

    python3 check_views.py <out_dir of render_all.sh> [largest side in metres] [parts that never move]

Seen without perspective the back is the front mirrored and the right the left mirrored,
all with one ground line and one height. The sizes that build_mine.py prints say whether
feet and shaft stand on the same place in every stage and all of it stays inside the
10 m of a level 1 mine.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad, sizes = Path(sys.argv[1]), 0, {}
limit, parts = float(sys.argv[2]) if len(sys.argv) > 2 else 10.4, sys.argv[3:] or ["feet", "shaft"]
for stage in "123":
    mask = {}
    for side in ("front", "left", "back", "right"):
        pixels = np.asarray(Image.open(root / f"stage-{stage}/views/{side}.png").convert("RGB")).astype(int)
        mask[side] = pixels.min(axis=2) < 235
        edge = np.concatenate([pixels[0], pixels[-1], pixels[:, 0], pixels[:, -1]])
        if (edge != 255).any():
            print(f"stage {stage} {side}: touches the edge")
            bad += 1
    size = len(mask["front"])
    rows = {s: np.flatnonzero(m.any(axis=1))[[0, -1]] for s, m in mask.items()}
    spread = np.ptp(list(rows.values()), axis=0).max() / size
    same = [(mask[a] & mask[b][:, ::-1]).sum() / (mask[a] | mask[b][:, ::-1]).sum() for a, b in (("front", "back"), ("left", "right"))]
    ok = spread < .004 and min(same) > .97
    bad += not ok
    print(f"stage {stage}: heights differ {spread:.2%}, front/back {same[0]:.1%}, left/right {same[1]:.1%} {'ok' if ok else 'CHECK'}")
    log = (root / f"log-{stage}-front-left-back-right.txt").read_text()
    sizes[stage] = {k: [float(v) for v in vs.split()] for k, vs in re.findall(r"SIZE (\w+) ([-\d. ]+)", log)}
for part in parts:
    ok = max(np.ptp([sizes[s][part] for s in "123"], axis=0)) < .03  # the stones are laid a little unevenly
    bad += not ok
    print(f"{part}: {'same place in the three stages' if ok else 'MOVED ' + str([sizes[s][part] for s in '123'])}")
for stage in "123":
    x0, x1, y0, y1, _, z1 = sizes[stage]["all"]
    ok = max(x1 - x0, y1 - y0) <= limit
    bad += not ok
    print(f"stage {stage}: {x1 - x0:.1f} x {y1 - y0:.1f} m, {z1:.1f} m high {'ok' if ok else 'TOO LARGE'}")
sys.exit(bool(bad))
