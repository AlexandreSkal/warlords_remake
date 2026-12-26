"""Do the four sides match, and does every stage stand on the same foot? (T421, after the Armory's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber. The Foundry is not symmetrical, but seen straight on any building has at
the back the outline of its front, mirrored, and at the right that of its left. Nothing of a stage may
stand outside the outline of the finished building, what is missing is told, and the clay of the drum
and its foot roll have the same colour. BODY is the building alone, SIZE with its scaffolding.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 16.0, 4.2
SIDES = ("front", "left", "back", "right")
DRUM = {"front": (-6.3, -3.4), "back": (1.6, 6.0), "right": (-1.6, 1.9)}  # where the drum is free, metres to the right in the picture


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
        if side in DRUM:
            x0, x1 = (col(x) for x in DRUM[side])
            for name, z0, z1 in (("foot roll", 0.15, 0.6), ("clay wall", 0.95, 1.35)):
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
    plot = box["BODY", "3"]
    say(x0 >= plot[0] - .4 and y0 >= plot[1] - .4 and x1 <= plot[3] + .05 and y1 <= plot[4] + .05,
        f"stage {stage}: x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}, {z1:.2f} m high, with its scaffolding")
sys.exit(bool(bad))
