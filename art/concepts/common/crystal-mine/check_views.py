"""Do the four sides of the Crystal Mine and of its stages match? (T346)

    python3 check_views.py <work folder of render_stages.sh> [largest side in metres, 10.4]

Seen without perspective the back is the front mirrored and the right the left mirrored, with one
ground line. The sizes printed by stages.py say whether foot and rubble stand on the same place in
every stage and all of it stays inside the 10 m of a level 1 mine (10.4 with loose pieces), or the 12 m of level 3.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad, sizes, ground = Path(sys.argv[1]), 0, {}, []
limit = float(sys.argv[2]) if len(sys.argv) > 2 else 10.4
for stage in "123":
    mask = {}
    for side in ("front", "left", "back", "right"):
        pixels = np.asarray(Image.open(root / f"stage-{stage}/views/{side}.png").convert("RGB")).astype(int)
        mask[side] = pixels.min(axis=2) < 235
        if (np.concatenate([pixels[0], pixels[-1], pixels[:, 0], pixels[:, -1]]) != 255).any():
            print(f"stage {stage} {side}: touches the edge")
            bad += 1
    rows = np.array([np.flatnonzero(m.any(axis=1))[[0, -1]] for m in mask.values()])
    ground += list(rows[:, 1])
    spread = np.ptp(rows, axis=0).max() / len(mask["front"])
    same = [(mask[a] & mask[b][:, ::-1]).sum() / (mask[a] | mask[b][:, ::-1]).sum() for a, b in (("front", "back"), ("left", "right"))]
    ok = spread < .004 and min(same) > .97
    bad += not ok
    print(f"stage {stage}: heights differ {spread:.2%}, front/back {same[0]:.1%}, left/right {same[1]:.1%} {'ok' if ok else 'CHECK'}")
    log = (root / f"stage-{stage}/log.txt").read_text()
    sizes[stage] = {k: [float(v) for v in vs.split()] for k, vs in re.findall(r"SIZE (\w+) ([-\d. ]+)", log)}
    x0, x1, y0, y1, _, z1 = sizes[stage]["all"]
    ok = max(x1 - x0, y1 - y0) <= limit
    bad += not ok
    print(f"stage {stage}: {x1 - x0:.1f} x {y1 - y0:.1f} m, {z1:.1f} m high {'ok' if ok else 'TOO LARGE'}")
for text, ok in (("ground line", np.ptp(ground) <= 4), ("foot and rubble", sizes["1"]["still"] == sizes["2"]["still"] == sizes["3"]["still"])):
    bad += not ok
    print(f"{text}: {'the same in the three stages' if ok else 'MOVED'}")
sys.exit(bool(bad))
