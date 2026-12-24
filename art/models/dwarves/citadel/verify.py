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
W = np.concatenate([b.corners for b in shape.bricks()]); check("finished: walls 14 m wide", abs(np.ptp(W[:, 0]) - 14) < .15, np.ptp(W, 0).round(2))
size = co.max(0) - co.min(0); check("finished: with stores and grass under 15.2 x 13 m", size[0] < 15.2 and size[1] < 13, size.round(2))
r = lambda h: shape.circle("body", h)[2]; check("the body is a cone: foot at least half wider than the top", r(0) / r(6.25) > 1.5, round(r(0) / r(6.25), 2))
seam = {}
for b in shape.bricks():
    if b.part == "body": seam.setdefault(round(b.h0, 3), []).append((b.a0, b.a1))
turn = [sum(q - p for p, q in v) + sum(g1 - g0 for g0, g1 in shape.hole("body", h, min(x for x in [*seam, 6.25] if x > h))) for h, v in seam.items()]
check("every course of the body closes its circle", all(abs(t - 360) < 1.5 for t in turn), (round(min(turn), 2), round(max(turn), 2)))
tone = np.array(light.tone); check("tones between 0 and 1", tone.min() >= 0 and tone.max() <= 1, (tone.min().round(2), tone.max().round(2)))
uv = np.array(light.uv); check("finished: texture coordinates inside the picture", uv.min() >= -.001 and uv.max() <= 1.001, (uv.min().round(3), uv.max().round(3)))
check("stage 1: walls knee to waist high", .4 < height(.30, body) < 1.3, height(.30, body))
check("stage 2: walls at two thirds", .6 < height(.56, body) / 6.25 < .75, round(height(.56, body) / 6.25, 2))
check("empty ground at 0", not any(k.start <= 0 < k.end for k in pieces))
left = [k for k in pieces if k.end > 1]; pts = np.concatenate([k.q.co for k in left])
check("finished: nothing of the site is left", abs(pts[:, 0]).max() < 7.6 and abs(pts[:, 1]).max() < 7.2, (abs(pts[:, 0]).max().round(2), abs(pts[:, 1]).max().round(2)))
check("every piece has landed at 1", all(k.start + k.dur <= 1 for k in left))
B = [(k.start, (np.array(k.q.co)[:4].min(0) + np.array(k.q.co)[:4].max(0)) / 2, np.ptp(np.array(k.q.co)[:4, 2]) / 2, k.brick.part) for k in bricks]
loose = [(a[1], a[3]) for a in B if a[1][2] - a[2] > .01 and not any(abs(b[1][2] + b[2] - a[1][2] + a[2]) < .02 and np.hypot(*(a[1] - b[1])[:2]) < .75 and b[0] <= a[0] + .004 for b in B)]
arch = lambda c: c[1] < 0 and min(abs(c[0]), *(np.hypot(*(c - shape.wall("body", s * shape.WINDOW, c[2]))[:2]) for s in (-1, 1))) < .9
floating = [c.round(2).tolist() for c, part in loose if not arch(c) and not any(o != part and shape.gap(o, c) < .45 for o in shape.WALL_TOP)]  # below, the wall is hidden in the other part
check("a brick is never laid before the wall below it", not floating, f"{len(bricks)} bricks, {len(loose)} rest on an arch or against the body; floating: {floating}")
for name, p in works.STAGES.items():
    _, there = works.at(pieces, p, still=True); check(f"{name}: one crane", sum(on for k, on in zip(pieces, there) if k.kind == "wheel") == 1)
raise SystemExit(len(bad))
