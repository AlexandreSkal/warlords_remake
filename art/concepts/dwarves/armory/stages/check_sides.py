"""Do the four sides match, and does every stage stand on the same foot? (T376, after the Tower's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber: the back is the front mirrored and the right the left mirrored
(the ramp and the gate are on one side only and have their own place); up to the height where
the walls are cut, a stage has the outline and the wall colour of the finished building.
stages.py prints the size; all must stay inside the 12 m of cells, but for the end of the ramp.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 13.6, 5.95
CUT = {"1": 1.05, "2": 5.40, "3": 12.0}  # metres, a little under the lowest top
SIDES = ("front", "left", "back", "right")


def row(z):
    return round(N / 2 - (z - MIDDLE) * N / SPAN)


def col(x):
    return round(N / 2 + x * N / SPAN)


def say(ok, text):
    global bad
    bad += not ok
    print("ok   " if ok else "CHECK", text)


mask, colour = {}, {}
for stage in "123":
    for side in SIDES:
        file = root / f"stage-{stage}/{'' if stage == '3' else 'flat-'}{side}.png"
        a = np.asarray(Image.open(file).convert("RGBA").resize((N, N), Image.BOX)).astype(float)
        mask[stage, side] = a[..., 3] > 127
        for z0, z1 in ((0.45, 0.95), (2.4, 3.6)):  # the foot, and the pillars of stage 2
            patch = np.concatenate([a[row(z1):row(z0), col(x0):col(x1), :3] for x0, x1 in ((-3.9, -2.3), (2.3, 3.9))], 1)
            colour[stage, side, z0] = patch.mean((0, 1))
for stage in "123":
    for a, b in (("front", "back"), ("left", "right")):
        m, n = mask[stage, a].copy(), mask[stage, b][:, ::-1].copy()
        m[:row(CUT[stage])] = n[:row(CUT[stage])] = False
        same = (m & n).sum() / (m | n).sum()
        say(same > .98, f"stage {stage}: {b} against {a} mirrored {same:.1%}")
for stage in "12":
    for side in SIDES:
        cut = slice(row(CUT[stage]), N)
        m, n = mask[stage, side][cut], mask["3", side][cut]
        same = (m & n).sum() / (m | n).sum()
        z = 0.45 if stage == "1" else 2.4
        gap = np.abs(colour[stage, side, z] - colour["3", side, z]).max()
        say(same > .985 and gap < 8, f"stage {stage} {side}: outline of the finished building {same:.1%}, wall colour differs {gap:.1f} of 255")
for stage in "123":
    x0, y0, z0, x1, y1, z1 = (float(v) for v in re.search(r"SIZE \d ([-\d. ]+)", (root / f"log-{stage}-front.txt").read_text())[1].split())
    say(max(-x0, x1, y1) <= 6.0 and y0 >= -6.2, f"stage {stage}: {x1 - x0:.2f} x {y1 - y0:.2f} m, {z1:.2f} high, with its scaffolding")
sys.exit(bool(bad))
