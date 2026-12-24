"""Checks of the building site; plain Python: python3 verify.py"""
import numpy as np
import shape, works

pieces = works.everything(); bricks = [k for k in pieces if k.kind == "brick"]; bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info); ok or bad.append(name)


def standing(p): return [k for k in bricks if k.start + k.dur <= p < k.end]
def height(p, x): return max(np.array(k.q.co)[:, 2].max() for k in standing(p) if x(np.array(k.q.co)[:4].mean(0)))
body = lambda c: abs(c[0]) < 2 and c[1] > 2
tri = lambda q: len(q.co) // 2

light = shape.finished(); co = np.array(light.co); check("finished: under 15000 triangles", tri(light) < 15000, tri(light))
size = co.max(0) - co.min(0); check("finished: 14 m wide", abs(size[0] - 14) < .15, size.round(2))
uv = np.array(light.uv); check("finished: texture coordinates inside the picture", uv.min() >= -.001 and uv.max() <= 1.001, (uv.min().round(3), uv.max().round(3)))
check("stage 1: walls knee to waist high", .4 < height(.30, body) < 1.3, height(.30, body))
check("stage 2: walls at two thirds", .6 < height(.56, body) / 6.25 < .75, round(height(.56, body) / 6.25, 2))
check("empty ground at 0", not any(k.start <= 0 < k.end for k in pieces))
left = [k for k in pieces if k.end > 1]; pts = np.concatenate([k.q.co for k in left])
check("finished: nothing of the site is left", abs(pts[:, 0]).max() < 7.4 and abs(pts[:, 1]).max() < 6.2, (abs(pts[:, 0]).max().round(2), abs(pts[:, 1]).max().round(2)))
check("every piece has landed at 1", all(k.start + k.dur <= 1 for k in left))
B = [(k.start, (np.array(k.q.co)[:4].min(0) + np.array(k.q.co)[:4].max(0)) / 2, np.ptp(np.array(k.q.co)[:4, 2]) / 2) for k in bricks]
loose = [a[1] for a in B if a[1][2] - a[2] > .01 and not any(abs(b[1][2] + b[2] - a[1][2] + a[2]) < .02 and np.hypot(*(a[1] - b[1])[:2]) < .75 and b[0] <= a[0] + .004 for b in B)]
over_door = [c for c in loose if abs(c[0]) < 1.1 and c[1] < 0 and (2.3 < c[2] < 3 or 4.8 < c[2] < 5.4)]
check("a brick is never laid before the wall below it", len(loose) == len(over_door), f"{len(bricks)} bricks, {len(over_door)} rest on the door arch; others: {[c.round(2).tolist() for c in loose if not any(c is o for o in over_door)]}")
for name, p in works.STAGES.items():
    _, there = works.at(pieces, p, still=True); check(f"{name}: one crane", sum(on for k, on in zip(pieces, there) if k.kind == "wheel") == 1)
raise SystemExit(len(bad))
