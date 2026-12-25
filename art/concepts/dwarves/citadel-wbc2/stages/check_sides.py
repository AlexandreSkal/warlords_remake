"""Do the four sides match, and do stages and levels stand on the same foot? (T392, after the Armory's)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without timber: the back is the front mirrored and the right the left mirrored; a stage
has, up to the height where it is cut, the outline and the wall colour of the finished building; a
level covers the outline of the level below. Checks what is there, so it can run after each level.
stages.py prints the size: all must stay inside the 16 m plot.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 17.6, 7.3
CUT = {"1-1": 1.0, "1-2": 3.6}  # metres, a little under the lowest top: that of the wings
SIDES = ("front", "left", "back", "right")


def row(z):
    return round(N / 2 - (z - MIDDLE) * N / SPAN)


def say(ok, text):
    global bad
    bad += not ok
    print("ok   " if ok else "CHECK", text)


have, mask, colour = [], {}, {}
for name in ("1-1", "1-2", "1-3", "2-3", "3-3", "4-3", "5-3"):
    pre = "flat-" if name in CUT else ""
    if not (root / name / f"{pre}right.png").exists():
        print("not there yet:", name)
        continue
    have.append(name)
    for side in SIDES:
        a = np.asarray(Image.open(root / name / f"{pre}{side}.png").convert("RGBA").resize((N, N), Image.BOX)).astype(float)
        mask[name, side], colour[name, side] = a[..., 3] > 127, a[..., :3]
for name in have:
    for a, b in (("front", "back"), ("left", "right")):
        m, n = mask[name, a].copy(), mask[name, b][:, ::-1].copy()
        m[:row(CUT.get(name, 99))] = n[:row(CUT.get(name, 99))] = False
        same = (m & n).sum() / (m | n).sum()
        say(same > .98, f"{name}: {b} against {a} mirrored {same:.1%}")
    log = next(p for p in (root / name).glob("log-*.txt") if "game" not in p.name and "SIZE" in p.read_text())
    x0, y0, z0, x1, y1, z1 = (float(v) for v in re.search(r"SIZE ([-\d. ]+)", log.read_text())[1].split())
    say(max(-x0, -y0, x1, y1) <= 8.0, f"{name}: {x1 - x0:.2f} x {y1 - y0:.2f} m, {z1:.2f} high, on the 16 m plot")
for name in CUT:
    if name in have and "1-3" in have:
        for side in SIDES:
            cut = np.zeros((N, N), bool)
            cut[row(CUT[name]):] = True
            if name == "1-1" and side in ("left", "right"):  # the foundation has no porch yet, it stands before the wall
                front = round(3.45 * N / SPAN)
                cut[:, :N // 2 - front] &= side != "left"
                cut[:, N // 2 + front:] &= side != "right"
            m, n = mask[name, side] & cut, mask["1-3", side] & cut
            same = (m & n).sum() / (m | n).sum()
            both = m & n
            if side == "front":  # the doorway is open in the stages
                both[:, N // 2 - 80:N // 2 + 80] = False
            gap = np.abs(colour[name, side][both].mean(0) - colour["1-3", side][both].mean(0)).max()
            say(same > .985 and gap < 10, f"{name} {side}: outline of the finished building {same:.1%}, wall colour differs {gap:.1f} of 255")
for low, high in zip("1234", "2345"):
    if f"{low}-3" in have and f"{high}-3" in have:
        for side in SIDES:
            m, n = mask[f"{low}-3", side], mask[f"{high}-3", side]
            kept = (m & n).sum() / m.sum()
            say(kept > .97, f"level {high} {side}: covers {kept:.1%} of the outline of level {low}")
sys.exit(bool(bad))
