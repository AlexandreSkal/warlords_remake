"""Do the four sides match, and does every stage stand on the same foot? (T354)

    python3 check_sides.py <work dir of render_all.sh>

Straight on, without scaffolding: the back is the front mirrored and the right the left
mirrored; up to the height where the wall is cut, a stage has the outline and the wall
colour of the finished tower. site.py prints the size; all must stay inside 6 x 6 m.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
N, SPAN, MIDDLE = 1024, 13.0, 5.75
CUT = {"1": 0.80, "2": 4.95, "3": 11.4}  # metres, a little under the lowest top


def row(z):
    return round(N / 2 - (z - MIDDLE) * N / SPAN)


def say(ok, text):
    global bad
    bad += not ok
    print("ok   " if ok else "CHECK", text)


mask, colour = {}, {}
for stage in "123":
    for side in ("front", "left", "back", "right"):
        file = root / f"stage-{stage}/{'' if stage == '3' else 'flat-'}{side}.png"
        a = np.asarray(Image.open(file).convert("RGBA").resize((N, N), Image.BOX)).astype(float)
        mask[stage, side] = a[..., 3] > 127
        colour[stage, side] = a[row(1.3):row(0.5), N // 2 - 110:N // 2 + 110, :3].mean((0, 1)) if stage != "1" else a[row(0.75):row(0.45), N // 2 - 110:N // 2 + 110, :3].mean((0, 1))
        if stage == "3":
            colour["low", side] = a[row(0.75):row(0.45), N // 2 - 110:N // 2 + 110, :3].mean((0, 1))
for stage in "123":
    for a, b in (("front", "back"), ("left", "right")):
        m, n = mask[stage, a].copy(), mask[stage, b][:, ::-1].copy()
        m[:row(CUT[stage])] = n[:row(CUT[stage])] = False
        same = (m & n).sum() / (m | n).sum()
        say(same > .98, f"stage {stage}: {b} against {a} mirrored {same:.1%}")
for stage in "12":
    for side in ("front", "left", "back", "right"):
        cut = slice(row(CUT[stage]), N)
        m, n = mask[stage, side][cut], mask["3", side][cut]
        same = (m & n).sum() / (m | n).sum()
        gap = np.abs(colour[stage, side] - colour["low" if stage == "1" else "3", side]).max()
        say(same > .985 and gap < 8, f"stage {stage} {side}: outline of the finished tower {same:.1%}, wall colour differs {gap:.1f} of 255")
    size = [float(v) for v in re.search(r"SIZE \d ([-\d. ]+)", (root / f"log-{stage}-front.txt").read_text())[1].split()]
    say(max(map(abs, size[:2] + size[3:5])) <= 3.0, f"stage {stage}: {size[3] - size[0]:.2f} x {size[4] - size[1]:.2f} m with its scaffolding")
sys.exit(bool(bad))
