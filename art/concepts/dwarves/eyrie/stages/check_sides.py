"""Do the sides match, and do stages and levels stand on the same foot? (T439, after the Workshop's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber. Any building has at the back the outline of its front, mirrored, and at the right
that of its left. Nothing of a stage may stand outside the finished building, and what a picture shares
with level 1 (the painted stones; in the stages the crag too) is at the same pixels with the same colour.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 12.4, 5.35
SIDES = ("front", "left", "back", "right")
ALL = ("1", "2", "3", "level-2", "level-3")


def row(z):
    return round(N / 2 - (z - MIDDLE) * N / SPAN)


def say(ok, text):
    global bad
    bad += not ok
    print("ok   " if ok else "CHECK", text)


mask, pixels = {}, {}
for what in ALL:
    for side in SIDES:
        im = Image.open(root / what / f"{'flat-' if what in '12' else ''}{side}.png").convert("RGBA").resize((N, N), Image.BOX)
        a = np.asarray(im).astype(float)
        mask[what, side], pixels[what, side] = a[..., 3] > 127, a[..., :3]
        edge = np.concatenate([a[:6, :, 3].ravel(), a[-6:, :, 3].ravel(), a[:, :6, 3].ravel(), a[:, -6:, 3].ravel()])
        if edge.max() > 0:
            say(False, f"{what} {side}: touches the edge of the picture")
for what in ALL:
    for a, b in (("front", "back"), ("left", "right")):
        m, n = mask[what, a], mask[what, b][:, ::-1]
        same = (m & n).sum() / (m | n).sum()
        say(same > .99, f"{what}: {b} against {a} mirrored {same:.1%}")
crag = slice(row(5.2), row(.02))  # under the nest
for what in "12":
    for side in SIDES:
        m, n = mask[what, side], mask["3", side]
        out, there = (m & ~n).sum() / m.sum(), (m[crag] & n[crag]).sum() / n[crag].sum()
        both = m[crag] & n[crag]
        gap = np.abs(pixels[what, side][crag][both].mean(0) - pixels["3", side][crag][both].mean(0)).max()
        say(out < .01 and there > .99, f"stage {what} {side}: {out:.2%} outside the finished outline; {there:.1%} of the crag is there")
        say(gap < 12, f"stage {what} {side}: colour of the crag differs {gap:.1f} of 255")
for what in ALL:  # the blue of the stones: the same places at every stage and level
    for side in SIDES:
        blue = {}
        for w in ("3", what):
            p = pixels[w, side]
            blue[w] = mask[w, side] & (p[..., 2] > p[..., 0] * 1.5) & (p[..., 2] > 60)
            blue[w][:row(2.2)] = False
        seen = (blue["3"] & blue[what]).sum() / blue["3"].sum()
        if what != "3":
            say(seen > (.97 if what in "12" else .60), f"{what} {side}: {seen:.1%} of the blue of level 1 at the same pixels")
for what in ALL:
    x0, y0, z0, x1, y1, z1 = (float(v) for v in re.search(r"BODY \S+ ([-\d. ]+)", (root / what / "log-front.txt").read_text())[1].split())
    print(f"      {what}: x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}, {z1:.2f} m high (plot x -5 to 5, y -3 to 3)")
sys.exit(bool(bad))
