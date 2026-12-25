"""Checks of the light Citadel and its stages (T318): python3 verify_light.py"""
import json
import os

import numpy as np

import high_shape as high
import light_shape as light

bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info)
    ok or bad.append(name)


HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = json.load(open(os.path.join(HERE, "../../../../../content/art/building-standard.json")))["limits"]["triangles"]
light.pack()
models = {"finished": light.finished(), "stage 1": light.stage(1), "stage 2": light.stage(2)}
got = {k: m.arrays() for k, m in models.items()}
for name, (co, no, uv, tone, _, _) in got.items():
    tri = int((2 - (np.linalg.norm(co - np.roll(co, -1, 1), axis=2) < 1e-5).sum(1)).sum())
    check(f"{name}: within {LIMIT} triangles", tri <= LIMIT, tri)
    g = np.cross(co[:, 2] - co[:, 0], co[:, 3] - co[:, 1])
    check(f"{name}: faces look the way of their normals", ((g * no.mean(1)).sum(1) > 0).all())
    check(f"{name}: places on the picture", np.isfinite(uv).all() and uv.min() >= 0 and uv.max() <= 1)
boxes = np.array([(c.x, c.y, c.x + c.w * c.scale, c.y + c.h * c.scale) for c in light.CHARTS.values()])
over = (boxes[:, None, :2] < boxes[None, :, 2:]).all(2) & (boxes[None, :, :2] < boxes[:, None, 2:]).all(2)
check("no chart lies on another", over.sum() == len(boxes), len(boxes))
# Timber looks outwards: from the middle of the crane's mast every side points away.
co, no = got["stage 1"][:2]
c = co.mean(1) - (3.2, -6.6, 0)
mast = (np.hypot(c[:, 0], c[:, 1]) < .3) & (c[:, 2] > 3.5) & (c[:, 2] < 4.6) & (abs(no[:, 0, 2]) < .1)
check("timber looks outwards", mast.any() and ((c * no.mean(1))[mast].sum(1) > 0).all(), int(mast.sum()))
# The walls of the stages stand exactly on those of the finished building.
wall = lambda k: (got[k][0][np.array(got[k][5]) == "wall"], got[k][2][np.array(got[k][5]) == "wall"])
fin, fuv = wall("finished")
for k in ("stage 1", "stage 2"):
    p, q = wall(k)
    p, q = p.reshape(-1, 3), q.reshape(-1, 2)
    foot = p[:, 2] < .001
    full = {tuple(np.round(np.r_[a, b], 4)) for a, b in zip(fin.reshape(-1, 3), fuv.reshape(-1, 2))}
    same = np.array([tuple(np.round(np.r_[a, b], 4)) in full for a, b in zip(p[foot], q[foot])])
    out = np.zeros(foot.sum(), bool)
    for b in [*high.YARD, *high.GATES]:
        out |= abs(np.hypot(p[foot][:, 0] - b.x, p[foot][:, 1] - b.y) - b.r(0)) < .012
    use = out & ~np.array([any(o.inside(v) for o in high.YARD + high.GATES) for v in p[foot]])
    check(f"{k}: feet of the walls and their stones as in the finished building", same[use].mean() > .93, f"{same[use].mean():.3f} of {use.sum()}")
    # Every wall ends on a course.
    for name, b in (("keep", high.KEEP), ("gatehouse 1", high.GATES[1])):
        r = np.hypot(p[:, 0] - b.x, p[:, 1] - b.y)
        t = p[(abs(r - (b.r(p[:, 2]) + .008)) < .03) & (p[:, 2] > .6)][:, 2]
        high_ = t[t > light.CUT[int(k[-1])][name] - .32]
        beds = np.array(high.BEDS[name])
        tops = [h for h in np.unique(high_.round(3)) if abs(beds - h).min() < .002]
        check(f"{k}: {name} ends on courses of stone", len(tops) >= 2, tops)
raise SystemExit(len(bad))
