"""Do the four sides match, and does every stage stand on the same foot? (T472, after the Workshop's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber. Seen straight on any building has at the back the outline of its front,
mirrored, and at the right that of its left. Nothing of a stage may stand outside the outline of the
finished building, what is missing is told, and the clay at the foot has the same colour in all.
SIZE is the building with its scaffolding, without barrels and rail.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 14.8, 3.7
SIDES = ("front", "left", "back", "right")
WALL = {"front": (0.0, 3.0), "left": (-3.2, -0.5), "back": (0.0, 4.0), "right": (-3.0, 0.5)}  # free wall, metres to the right in the picture


def row(z):
    return round(N / 2 - (z - MIDDLE) * N / SPAN)


def col(x):
    return round(N / 2 + x * N / SPAN)


def say(ok, text):
    global bad
    bad += not ok
    print("ok   " if ok else "CHECK", text)


mask, pixels = {}, {}
for stage in "123":
    for side in SIDES:
        a = np.asarray(Image.open(root / f"stage-{stage}/{'' if stage == '3' else 'flat-'}{side}.png").convert("RGBA").resize((N, N), Image.BOX)).astype(float)
        mask[stage, side], pixels[stage, side] = a[..., 3] > 127, a[..., :3]
for stage in "123":
    for a, b in (("front", "back"), ("left", "right")):
        m, n = mask[stage, a], mask[stage, b][:, ::-1]
        same = (m & n).sum() / (m | n).sum()
        say(same > .99, f"stage {stage}: {b} against {a} mirrored {same:.1%}")
for stage in "12":
    for side in SIDES:
        m, n = mask[stage, side], mask["3", side]
        out = (m & ~n).sum() / m.sum()
        low = slice(row(0.8), row(0.02))
        foot = (m[low] & n[low]).sum() / n[low].sum()
        say(out < .01 and foot > .97, f"stage {stage} {side}: {out:.2%} outside the finished outline; {foot:.1%} of its lowest 0.8 m is there")
        area = slice(row(0.6), row(0.15)), slice(*(col(x) for x in WALL[side]))
        gap = np.abs(pixels[stage, side][area].mean((0, 1)) - pixels["3", side][area].mean((0, 1))).max()
        say(gap < 10, f"stage {stage} {side}: colour of the clay differs {gap:.1f} of 255")
box = {}
for stage in "123":
    log = (root / f"log-{stage}-front.txt").read_text()
    box[stage] = [float(v) for v in re.search(r"SIZE \d ([-\d. ]+)", log)[1].split()]
ends = lambda stage, side: np.flatnonzero(mask[stage, side][row(0.4):row(0.05)].any(0))[[0, -1]] * SPAN / N  # noqa: E731
for stage in "12":
    gap = max(np.abs(ends(stage, side) - ends("3", side)).max() for side in SIDES)
    say(gap < 0.04, f"stage {stage}: the foot of the walls ends within {gap:.2f} m of the finished building")
for stage in "123":
    x0, y0, z0, x1, y1, z1 = box[stage]
    say(x0 >= -7.5 and y0 >= -6.6 and x1 <= 7.5 and y1 <= 5.6,  # cells: 14 x 10 m; the hall itself is 11 m deep, a ladder passes it
        f"stage {stage}: x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}, {z1:.2f} m high, with its scaffolding")
sys.exit(bool(bad))
