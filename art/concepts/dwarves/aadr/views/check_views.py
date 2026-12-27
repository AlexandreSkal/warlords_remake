"""Do the sides of the Dragon match? (T500)    python3 check_views.py <folder with body/ and wing/>

Compares the same measure in two views, in pixels of the 2048 px picture; fails above 2.5 % of the length.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
fig = {f"{p.parent.name}/{p.stem}": np.asarray(Image.open(p).convert("RGB")).min(2) < 225 for p in root.glob("*/*.png")}


def rng(v):
    i = np.flatnonzero(v)
    return i[0], i[-1]


def same(what, a, b, limit=.025 * 1843):
    global bad
    ok = abs(a - b) <= limit
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {what}: {a:.0f} and {b:.0f}")


def overlap(what, a, b, least):
    global bad
    v = (a & b).sum() / (a | b).sum()
    bad += v < least
    print(f"{'ok ' if v >= least else 'BAD'} {what}: outline shared {v:.3f}")


L, R, F, B, T, U = (fig["body/" + n] for n in ("left", "right", "front", "back", "top", "bottom"))
overlap("body left and right", L, R[:, ::-1], .99)
overlap("body top and bottom", T, U[:, ::-1], .93)
overlap("body front and back", F, B[:, ::-1], .80)    # the near legs hide different parts
for n, v in (("front", F), ("back", B)):
    for i, edge in enumerate(("horns", "claws")):
        same(f"{edge}, left and {n}", rng(L.any(1))[i], rng(v.any(1))[i])
    same(f"belly, left and {n}", rng(L[:, 900:940].any(1))[1], rng(v[:, 1014:1034].any(1))[1])
    same(f"width, top and {n}", np.ptp(rng(T.any(0))), np.ptp(rng(v.any(0))))


def forefoot(rgb, cols):
    """Lowest ivory pixel above the hind claws: the tips of the forefoot, in the given columns."""
    px = rgb[1090:, cols].astype(int)
    ivory = (px[..., 1] > 120) & (px[..., 0] - px[..., 1] < 75) & (px[..., 1] - px[..., 2] > 25)
    rows = np.flatnonzero(ivory.sum(1) > 1)
    claws = [g for g in np.split(rows, np.flatnonzero(np.diff(rows) > 3) + 1) if len(g) > 12]
    return 1090 + claws[0][-1]


rgb = {n: np.asarray(Image.open(root / f"body/{n}.png").convert("RGB")) for n in ("left", "front")}
same("tips of the forefoot, left and front", forefoot(rgb["left"], slice(560, 740)), forefoot(rgb["front"], slice(0, 1024)))
W = {n: fig["wing/" + n] for n in ("front", "back", "left", "right", "leading")}
overlap("wing front and back", W["front"], W["back"][:, ::-1], .97)
overlap("wing left and right", W["left"], W["right"][:, ::-1], .75)
for n in ("left", "right"):
    for i in (0, 1):
        same(f"wing height, front and {n}", rng(W["front"].any(1))[i], rng(W[n].any(1))[i])
same("wing thickness, left and leading", np.ptp(rng(W["left"].any(0))), np.ptp(rng(W["leading"].any(1))))
same("wing span, front and leading", np.ptp(rng(W["front"].any(0))), np.ptp(rng(W["leading"].any(0))))
sys.exit(int(bad > 0))
