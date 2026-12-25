"""Checks of the high detail Citadel (T300): python3 verify_high.py <dir of views/body> <dir of the pictures of look.py>"""
import sys

import numpy as np
from PIL import Image

import high_shape

bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info)
    ok or bad.append(name)


mesh = high_shape.build()
tris = sum(len(q) for m in mesh.values() for q in m["quad"]) * 2
check("under 2 million triangles", tris < 2e6, tris)
for name, m in mesh.items():
    co, no, q = np.concatenate(m["co"]).astype(float), np.concatenate(m["no"]), np.concatenate(m["quad"])
    face = np.cross(co[q[:, 1]] - co[q[:, 0]], co[q[:, 2]] - co[q[:, 0]]) + np.cross(co[q[:, 2]] - co[q[:, 0]], co[q[:, 3]] - co[q[:, 0]])
    size = np.linalg.norm(face, axis=1)
    use = size > 1e-6
    wrong = ((face * no[q].mean(1)).sum(1)[use] < -.2 * size[use]).mean()
    check(f"{name}: faces look the way of their normals", wrong < .002 and np.isfinite(co).all() and np.isfinite(no).all(), f"{wrong:.4f}")
# Bare wall: every place of a wall that can be seen has a stone near it, from the foot to the top.
for b in [*high_shape.YARD, *high_shape.GATES]:
    s = np.array(high_shape.STONES[b.name])
    others = [o for o in high_shape.YARD if o is not b]
    empty = []
    for h in np.arange(.15, b.high - .1, .2):
        for a in np.arange(0, 360, 6):
            p = b.at(a, h)
            if any(o.inside(p) and h < o.high for o in others):
                continue
            d = np.hypot((s[:, 0] - a + 180) % 360 - 180, 0) * np.pi / 180 * b.r(h)
            hole = any(abs((o[0] - a + 180) % 360 - 180) * np.pi / 180 * b.r(h) < o[2] + .35 and o[1] - .1 < h < o[4] + .1 for o in high_shape.HOLES[b.name]) if b.name in high_shape.HOLES else False
            if not hole and not ((d < s[:, 2] + .05) & (np.abs(s[:, 1] - h) < .32)).any():
                empty.append((int(a), round(float(h), 1)))
    check(f"{b.name}: stone from foot to top", not empty, empty[:4])
# Flush stones (owner, 2026-12-24): on the bare back of the keep nothing sticks out or sinks in much.
co = np.concatenate(mesh["stone"]["co"]).astype(float)
p = co - (0, high_shape.KY, 0)
back = (np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 1])) < 12) & (p[:, 2] > .8) & (p[:, 2] < 3.4)
off = np.hypot(p[:, 0], p[:, 1]) - high_shape.KEEP.r(p[:, 2])
back &= np.abs(off) < .3
low, high = np.percentile(off[back], (1, 99))
check("keep: stones lie flush", back.sum() > 1000 and high - low < .05, f"{high - low:.3f} m from joint to face")
if len(sys.argv) > 2:
    for side in ("front", "left", "back", "right"):
        def cut(path, alpha):
            im = Image.open(path)
            a = np.asarray(im.convert("RGBA"), float)
            on = a[..., 3] > 128 if alpha else a[..., :3].min(2) < 235
            y, x = np.nonzero(on)
            box = (x.min(), y.min(), x.max() + 1, y.max() + 1)
            return np.asarray(Image.fromarray(on).crop(box).resize((900, 640))), (box[3] - box[1]) / (box[2] - box[0])
        (p, ra), (q, rb) = cut(f"{sys.argv[1]}/{side}.png", False), cut(f"{sys.argv[2]}/{side}.png", True)
        same = (p & q).sum() / (p | q).sum()
        check(f"{side}: outline as in the view", same > .95 and abs(ra / rb - 1) < .05, f"{same:.3f}, proportions {ra:.3f} {rb:.3f}")
raise SystemExit(len(bad))
