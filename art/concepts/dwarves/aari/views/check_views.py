"""Do the sides of the Griffon match? Heights are parts of the body's height, from the ground (T499).

    python3 check_views.py <folder with body/ and wing/> <character/v001 folder>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, approved = Path(sys.argv[1]), Path(sys.argv[2])
bad = 0


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(int)


def solid(a):
    m = a.min(2) < 236
    m &= m.sum(1)[:, None] > 3
    return m


def box(m):
    r, c = np.flatnonzero(m.sum(1) > 3), np.flatnonzero(m.sum(0) > 3)
    return c[0], r[0], c[-1] + 1, r[-1] + 1


def say(text, values, limit):
    global bad
    gap = max(values) - min(values)
    bad += gap > limit
    print(f"{'ok ' if gap <= limit else 'BAD'} {text}: {', '.join(f'{v:.3f}' for v in values)} (apart {gap:.3f}, limit {limit})")


def marks(a):
    m = solid(a)
    x0, y0, x1, y1 = box(m)
    a, m = a[y0:y1, x0:x1], m[y0:y1, x0:x1]
    h = len(a)
    z = lambda rows: (1 - rows[0] / h, 1 - (rows[-1] + 1) / h)
    red, green, blue = a[..., 0], a[..., 1], a[..., 2]
    cloth = m & (blue > red + 35) & (blue > 60)
    beak = m & (red > 170) & (red - blue > 110) & (green < 200)
    beak[h // 2:] = False
    rows = np.flatnonzero(cloth.sum(1) > .03 * h)
    band = rows[rows > .74 * h]
    mane = np.flatnonzero(cloth[:int(.74 * h)].sum(1) > 4)
    tail = m & (a.max(2) < 85) & (red >= blue)
    tail[:int(.72 * h)] = False
    tuft = np.flatnonzero(tail.sum(1) > .012 * h)
    return dict(y0=y0, y1=y1, wide=(x1 - x0) / h, band=z(band), mane=z(mane), beak=z(np.flatnonzero(beak.sum(1) > 3)) if beak.sum() > 200 else None, tuft=z(tuft) if len(tuft) else None)


v = {n: load(root / "body" / f"{n}.png") for n in ("front", "left", "back", "right")}
k = {n: marks(a) for n, a in v.items()}
print("body")
say("top row / 2048", [k[n]["y0"] / 2048 for n in k], .002)
say("ground row / 2048", [k[n]["y1"] / 2048 for n in k], .002)
say("ankle bands, top", [k[n]["band"][0] for n in k], .03)
say("ankle bands, bottom", [k[n]["band"][1] for n in k], .03)
say("point of the mane, front and left", [k["front"]["mane"][1], k["left"]["mane"][1]], .03)
say("beak tip, front and left", [k["front"]["beak"][1], k["left"]["beak"][1]], .03)
say("width, front and back", [k["front"]["wide"], k["back"]["wide"]], .06)
print("   right is left mirrored:", bool((v["right"][:, ::-1] == v["left"]).all()))
bad += not (v["right"][:, ::-1] == v["left"]).all()

print("against VA02")
sheet = load(approved / "sheet.png")
side = sheet[:, 1690:]                                   # without the view from above
m = solid(side)
floor = box(m)[3]
cols = lambda mm: np.flatnonzero(mm.sum(0) > 3)
crown = np.flatnonzero(((side[..., 2] > side[..., 0] + 35) & m)[:, :380].sum(1) > 4)[0]
paws = lambda mm, y1, tall: np.flatnonzero(mm[int(y1 - .05 * tall):y1].sum(0) > 3)
old_tall = floor - crown
new = solid(v["left"])
_, t, _, g = box(new)
length = lambda mm, y1, tall: (paws(mm, y1, tall)[-1] - cols(mm)[0]) / tall
say("beak to hind heel, side", [length(m, floor, old_tall), length(new, g, g - t)], .06)
front = load(approved / "character-front.png")
fm = solid(front)
_, y0, _, y1 = box(fm)
low = fm[y0 + (y1 - y0) // 2:]
c = np.flatnonzero(low.sum(0) > 3)
say("width at the paws, front", [(c[-1] - c[0]) / (y1 - y0), k["front"]["wide"]], .04)

print("wing")
w = {n: solid(load(root / "wing" / f"{n}.png")) for n in ("front", "left", "back", "right")}
flip = w["back"][:, ::-1]
same = (w["front"] & flip).sum() / (w["front"] | flip).sum()
bad += same < .94
print(f"{'ok ' if same >= .94 else 'BAD'} outline of both faces the same: {same:.3f} (limit 0.94)")
say("top row / 2048", [box(m)[1] / 2048 for m in w.values()], .012)
say("lowest row / 2048", [box(m)[3] / 2048 for m in w.values()], .012)
print("ALL MATCH" if not bad else f"{bad} DO NOT MATCH")
sys.exit(bool(bad))
