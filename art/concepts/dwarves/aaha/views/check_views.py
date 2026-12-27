"""Do the sides of the Harpy match? (T526)   python3 check_views.py <folder with body/ and wing/> <character-front.png of VA02>

Heights are rows of a 1024 px page. Outlines: shared area of front and mirrored back.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[1])
bad = 0


def load(p): return np.asarray(Image.open(p).convert("RGB")).astype(int)


def solid(a): return a.min(2) < 236


def say(text, values, limit):
    global bad
    gap = max(values) - min(values); bad += gap > limit
    print(f"{'ok ' if gap <= limit else 'BAD'} {text}: {', '.join(f'{v:.1f}' for v in values)} (apart {gap:.1f}, limit {limit})")


def same(text, a, b, least):
    global bad
    v = (a & b).sum() / (a | b).sum(); bad += v < least
    print(f"{'ok ' if v >= least else 'BAD'} {text}: {v:.3f} (at least {least})")


def ends(m, few=4):
    r = np.flatnonzero(m.sum(1) > few); return r[0] / 2, r[-1] / 2


v = {n: load(root / "body" / f"{n}.png") for n in ("front", "left", "back", "right")}
three = ("front", "left", "back")
m = {n: solid(a) for n, a in v.items()}
cloth = {n: (a[..., 2] > a[..., 0] * 1.15) & (a[..., 2] > 45) & m[n] for n, a in v.items()}
red = {n: (a[..., 0] > a[..., 1] * 1.7) & (a[..., 0] > a[..., 2] * 1.25) & (a[..., 0] > 40) & m[n] for n, a in v.items()}
print("body")
say("top of the tufts", [ends(m[n])[0] for n in three], 4)
say("lowest claw", [ends(m[n])[1] for n in three], 4)
say("top of the straps", [ends(cloth[n], 12)[0] for n in three], 12)
say("end of the garment", [ends(cloth[n], 12)[1] for n in three], 20)
say("lowest end of the hand claws", [ends(red[n][:900])[1] for n in three], 8)
say("span of the claws, front and back", [np.ptp(np.flatnonzero(m[n].sum(0) > 2)) / 2 for n in ("front", "back")], 6)
same("outline, front and back", m["front"], m["back"][:, ::-1], .90)
same("right is left mirrored", m["right"][:, ::-1], m["left"], 1)
for n, a in v.items():
    e = solid(a); hit = e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()
    bad += hit; print("BAD" if hit else "ok ", n, "inside the page, white corners", a[0, 0].tolist(), a.shape[:2])

print("against VA02: legs, widths by height (above .66 its hanging hands are in the way)")
c = load(sys.argv[2]); cm = solid(c)
r = np.flatnonzero(cm[:, 900:1150].any(1)); f = np.flatnonzero(m["front"].any(1))
k = (r[-1] - r[0]) / (f[-1] - f[0])
for part in (.66, .72, .85, .95):
    w = [np.ptp(np.flatnonzero(x[int(y0 + part * h), int(1024 - s):int(1024 + s)])) / h * 1000 for x, y0, h, s in
         ((cm, r[0], r[-1] - r[0], 420 * k), (m["front"], f[0], f[-1] - f[0], 420))]
    say(f"at {part}", w, 12)

print("wing")
w = {n: solid(load(root / "wing" / f"{n}.png")) for n in ("front", "left", "back", "right")}
say("top row", [ends(x, 0)[0] for x in w.values()], 4)
say("lowest row", [ends(x, 0)[1] for x in w.values()], 4)
same("outline of both faces", w["front"], w["back"][:, ::-1], .97)
same("outline of both edges", w["left"], w["right"][:, ::-1], .95)
print("ALL MATCH" if not bad else f"{bad} DO NOT MATCH"); sys.exit(bool(bad))
