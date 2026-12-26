"""Do the four sides match, and does every stage stand on the same foot? (T471, after the Workshop's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber. Seen straight on any building has at the back the outline of its front,
mirrored, and at the right that of its left. Nothing of a stage may stand outside the outline of the
finished machine, and wood, iron and brass that stand in two stages have the same colour in both.
BODY is the machine alone, SIZE with its scaffolding.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 8.8, 2.65
SIDES = ("front", "left", "back", "right")
# name, side, metres to the right in the picture, heights, stages that have it
AREAS = [("beam", "front", (1.6, 2.8), (0.3, 0.95), "12"), ("beam", "left", (-1.0, 0.3), (0.3, 0.95), "12"),
         ("beam", "back", (0.2, 1.3), (0.3, 0.95), "12"), ("beam", "right", (-2.8, -1.4), (0.3, 0.95), "12"),
         ("bowl", "front", (-1.3, -0.5), (1.15, 1.45), "12"), ("barrel", "front", (-1.3, -0.1), (2.0, 2.8), "2")]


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
        low = slice(row(0.9), row(0.02))
        foot = (m[low] & n[low]).sum() / n[low].sum()
        say(out < .01, f"stage {stage} {side}: {out:.2%} outside the finished outline")
        say(foot > .98, f"stage {stage} {side}: {foot:.1%} of the lowest 0.9 m of the finished machine is there")
for name, side, (x0, x1), (z0, z1), stages in AREAS:
    area = slice(row(z1), row(z0)), slice(col(x0), col(x1))
    for stage in stages:
        gap = np.abs(pixels[stage, side][area].mean((0, 1)) - pixels["3", side][area].mean((0, 1))).max()
        say(gap < 10, f"stage {stage} {side}: colour of the {name} differs {gap:.1f} of 255")
box = {}
for stage in "123":
    log = (root / f"log-{stage}-front.txt").read_text()
    for name in ("BODY", "SIZE"):
        box[name, stage] = np.array([float(v) for v in re.search(name + r" \d ([-\d. ]+)", log)[1].split()])
for stage in "123":
    gap = np.abs(box["BODY", stage][[0, 1, 3, 4]] - box["BODY", "3"][[0, 1, 3, 4]]).max()
    say(gap < .02, f"stage {stage}: footprint differs {gap:.2f} m from the finished machine")
    x0, y0, _, x1, y1, z1 = box["SIZE", stage]
    say(x0 >= -4 and y0 >= -3.6 and x1 <= 4 and y1 <= 3.6,  # 4 x 3 cells of 2 m; the machine itself passes them by 0.3 m
        f"stage {stage}: x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}, {z1:.2f} m high, with its scaffolding")
sys.exit(bool(bad))
