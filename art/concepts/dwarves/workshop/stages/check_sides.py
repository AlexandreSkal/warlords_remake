"""Do the four sides match, and does every stage stand on the same foot? (T429, after the Foundry's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber. Seen straight on any building has at the back the outline of its front,
mirrored, and at the right that of its left. Nothing of a stage may stand outside the outline of the
finished building, what is missing is told, and the clay of the wall and of both parts of the foot
have the same colour. BODY is the building alone, SIZE with its scaffolding.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 11.8, 4.5
SIDES = ("front", "left", "back", "right")
WALL = {"front": (-1.1, 0.1), "back": (-0.7, 1.0), "right": (-1.0, 0.0)}  # where the wall is free, metres to the right in the picture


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
        low = slice(row(0.7), row(0.02))
        foot = (m[low] & n[low]).sum() / n[low].sum()
        say(out < .01, f"stage {stage} {side}: {out:.2%} outside the finished outline; {foot:.1%} of its lowest 0.7 m is there")
        if side in WALL:
            x0, x1 = (col(x) for x in WALL[side])
            for name, z0, z1 in (("foot step", 0.08, 0.42), ("foot roll", 0.65, 0.95), ("clay wall", 1.15, 1.55)):
                area = slice(row(z1), row(z0)), slice(x0, x1)
                gap = np.abs(pixels[stage, side][area].mean((0, 1)) - pixels["3", side][area].mean((0, 1))).max()
                say(gap < 10, f"stage {stage} {side}: colour of the {name} differs {gap:.1f} of 255")
box = {}
for stage in "123":
    log = (root / f"log-{stage}-front.txt").read_text()
    for name in ("BODY", "SIZE"):
        box[name, stage] = np.array([float(v) for v in re.search(name + r" \d ([-\d. ]+)", log)[1].split()])
for stage in "123":
    x0, y0, z0, x1, y1, z1 = box["SIZE", stage]
    say(x0 >= -5.3 and y0 >= -4.5 and x1 <= 5.3 and y1 <= 4.3,  # 5 x 4 cells of 2 m; the ramp and a ladder pass them a little
        f"stage {stage}: x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}, {z1:.2f} m high, with its scaffolding")
sys.exit(bool(bad))
