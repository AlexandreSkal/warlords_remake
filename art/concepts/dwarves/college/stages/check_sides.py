"""Do the four sides match, and does every stage stand on the same foot? (T485, after the Brewery's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber, rails and the door with its frame, which is only set after stage 2.
Seen straight on any building has at the back the outline of its front, mirrored, and at the right that of
its left. Nothing of a stage may stand outside the outline of the finished building, its foot is the same,
and the clay has the same colour in all. SIZE is the building with its scaffolding.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 16.4, 7.1
SIDES = ("front", "left", "back", "right")
WALL = {"front": (-0.55, 0.55), "left": (-0.3, 0.8), "back": (-0.8, 0.8), "right": (-0.8, 0.8)}  # free wall, metres to the right


def row(z):
    return round(N / 2 - (z - MIDDLE) * N / SPAN)


def col(x):
    return round(N / 2 + x * N / SPAN)


def say(ok, text):
    global bad
    bad += not ok
    print("ok   " if ok else "CHECK", text)


def load(path):
    a = np.asarray(Image.open(path).convert("RGBA").resize((N, N), Image.BOX)).astype(float)
    return a[..., 3] > 127, a[..., :3]


mask, pixels = {}, {}
for side in SIDES:
    mask["whole", side], _ = load(root / f"stage-3/{side}.png")
    for stage in "123":
        mask[stage, side], pixels[stage, side] = load(root / f"stage-{stage}/flat-{side}.png")
for stage in ("1", "2", "3", "whole"):
    for a, b in (("front", "back"), ("left", "right")):
        m, n = mask[stage, a], mask[stage, b][:, ::-1]
        same = (m & n).sum() / (m | n).sum()
        say(same > .99, f"stage {stage}: {b} against {a} mirrored {same:.1%}")
ends = lambda stage, side: np.flatnonzero(mask[stage, side][row(0.4):row(0.05)].any(0))[[0, -1]] * SPAN / N  # noqa: E731
for stage in "12":
    for side in SIDES:
        m, n = mask[stage, side], mask["3", side]
        out = (m & ~n).sum() / m.sum()
        low = slice(row(0.8), row(0.02))
        foot = (m[low] & n[low]).sum() / n[low].sum()
        say(out < .01 and foot > .95, f"stage {stage} {side}: {out:.2%} outside the finished outline; {foot:.1%} of its lowest 0.8 m is there")
        area = slice(row(2.05), row(1.55)), slice(*(col(x) for x in WALL[side]))
        gap = np.abs(pixels[stage, side][area].mean((0, 1)) - pixels["3", side][area].mean((0, 1))).max()
        say(gap < 10, f"stage {stage} {side}: colour of the clay differs {gap:.1f} of 255")
    gap = max(np.abs(ends(stage, side) - ends("3", side)).max() for side in SIDES)
    say(gap < 0.04, f"stage {stage}: the foot ends within {gap:.2f} m of the finished building")
for stage in "123":
    log = (root / f"log-{stage}-front.txt").read_text()
    x0, y0, z0, x1, y1, z1 = (float(v) for v in re.search(r"SIZE \d ([-\d. ]+)", log)[1].split())
    say(min(x0, y0) >= -4.6 and max(x1, y1) <= 4.6,  # cells: 8 x 8 m; ends of poles and the foot of the ladder pass them
        f"stage {stage}: x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}, {z1:.2f} m high, with its scaffolding")
sys.exit(bool(bad))
