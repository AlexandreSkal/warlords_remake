"""Checks of the clay Citadel going up (T413): python3 verify_going_up.py <level> <work dir> <dir of the approved light GLBs> [the model for the game]

Level 1: empty ground at 0, the approved stages at .30 and .56, the approved building at 1. Levels 2 to 5: the approved
building of the level below at 0 and that of the level at 1.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

import raising as r

KIND = {5126: "f4", 5125: "u4", 5123: "u2", 5121: "u1"}
LEVEL, WORK, models = int(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info)
    ok or bad.append(name)


def load(path):
    """{object: (points, places on the picture)} of an approved model, z up."""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        w = {"VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w).astype(float)
    out = {}
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        prims = doc["meshes"][node["mesh"]]["primitives"]
        co, uv = (np.concatenate([get(p["attributes"][k]) for p in prims]) for k in ("POSITION", "TEXCOORD_0"))
        out[node["name"].split(".")[0]] = np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1), np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    return out


def nearest(a, b):
    """Distance from each of a to the closest of b."""
    a, back = np.unique(a.round(5), axis=0, return_inverse=True)
    b = np.unique(b.round(4), axis=0).astype(np.float32)
    order = np.argsort(a[:, 2])
    b = b[np.argsort(b[:, 2])]
    out = np.zeros(len(a))
    for q in np.array_split(order, len(a) // 150 + 1):
        for wide in (.3, 99):  # most have a neighbour at their height
            lo, hi = np.searchsorted(b[:, 2], (a[q, 2].min() - wide, a[q, 2].max() + wide))
            if hi > lo:
                d = np.sqrt(((a[q].astype(np.float32)[:, None] - b[None, lo:hi]) ** 2).sum(2).min(1))
                if d.max() < wide:
                    break
        out[q] = d
    return out[back.reshape(-1)]


if LEVEL == 1:
    import going_up
    w = going_up.everything(WORK)
    moments = ((.30, "citadel-stage-1"), (.56, "citadel-stage-2"), (1.0, "citadel-light"))
else:
    import upgrades
    w = upgrades.everything(WORK, LEVEL)
    name = lambda n: "citadel-light" if n == 1 else f"citadel-level-{n}-light"  # noqa: E731
    moments = ((0.0, name(LEVEL - 1)), (1.0, name(LEVEL)))
tri, o, first = w.size - 2, w.owner, np.r_[0, np.cumsum(w.size)[:-1]]
frames = np.linspace(0, 1, 961 if LEVEL == 1 else 577)  # those of the film
print("triangles", tri.sum(), "| most at once", max((int(tri[w.there(p)].sum()), round(p, 2)) for p in frames[::4]), "| at the moments", [int(tri[w.there(p)].sum()) for p, _ in moments])
if LEVEL == 1:
    check("empty ground at 0", not w.there(0).any() and (w.at(0)[:, 2] < 0).all())
else:
    check("only the level below at 0", (w.start[w.there(0)] < 0).all() and not (w.on_way(0)[w.there(0)] > 0).any())
before = {p: w.at(p) for p in (.2, .47, .83)}
check("the same picture forwards and backwards", all((w.at(p) == before[p]).all() for p in (.83, .47, .2)))
check("only the finished building at 1", (w.there(1) == w.final).all())

side = np.cross(w.co[first + 1] - w.co[first], w.co[first + 2] - w.co[first]) + np.cross(w.co[first + 2] - w.co[first], w.co[first + w.size - 1] - w.co[first]) * (w.size > 3)[:, None]
wrong = (side * np.add.reduceat(w.no, first)).sum(1) < -1e-6
check("faces look the way of their normals", wrong.mean() < .002, f"{wrong.sum()} of {len(wrong)}")

for p, name in moments:
    here = w.there(p)
    far = np.maximum.reduceat(np.abs(w.path).max(1), first)
    moving = w.on_way(p)[here] * far[here] > 1e-6
    check(f"{name}: nothing on its way", not moving.any(), (moving.sum(), sorted(set(w.start[here][moving].round(4).tolist()))[:12]))
    co, uv = w.at(p)[here[o]], w.uv[here[o]]
    model = load(models / f"{name}.glb")
    for part, (q, place) in model.items():
        d = nearest(q, co)
        off = d > .02
        if part == "crane":  # the clay in its tub is heaped anew for each stage; the work carries that of stage 1
            off &= np.hypot(q[:, 0] - r.Crane.HOOK[0], q[:, 1] - r.Crane.HOOK[1]) > .5
        check(f"{name}, {part}: every corner of the approved model is in its place", not off.any(), f"{off.sum()} of {len(q)}, farthest {d.max():.3f} {q[off][:: max(1, off.sum() // 6)][:7].round(2).tolist() if off.any() else ''}")
        both = nearest(np.c_[q, place * 8], np.c_[co, uv * 8])
        # Beams turned end to end look the same, and the turned wheel shows the picture of its other quarter.
        least = {"works": .94, "crane": .5}.get(part, .97)
        check(f"{name}, {part}: with its place on the picture", (both[~off] < .03).mean() > least, f"{(both[~off] < .03).mean():.3f}")
    extra = nearest(co, np.concatenate([q for q, _ in model.values()])) > .8
    extra &= ~((np.hypot(co[:, 0], co[:, 1] - 2) < 5.75) & (co[:, 2] < 7) | (abs(co[:, 0]) < 1.45) & (co[:, 1] < -2) & (co[:, 1] > -5))  # hidden by the walls
    check(f"{name}: nothing more than the approved model", not extra.any(), f"{extra.sum()} corners, {co[extra][:: max(1, extra.sum() // 5)][:6].round(2).tolist()}")

old, was, jumps = w.at(0), w.there(0), []
for p in frames[1:]:
    co, here = w.at(p), w.there(p)
    move = np.where((was & here)[o], np.linalg.norm(co - old, axis=1), 0)
    jumps.append((round(float(move.max()), 2), int(w.kind[move.argmax()]), round(float(p), 3), co[move.argmax()].round(1).tolist()))
    old, was = co, here
check("no jumps from one frame to the next", max(jumps)[0] < (1.0 if LEVEL == 1 else 1.3), sorted(jumps)[-3:])

# The load keeps clear of what stands in its way.
clear, C = [], w.crane
load_ = w.kind == r.KINDS["load"]
rest = ~np.isin(w.kind, (r.KINDS["load"], r.KINDS["jib"], r.KINDS["wheel"]))
for p in np.linspace(C.first, C.last, 40 * C.count):
    co, here = w.at(p), w.there(p)[o]
    if not (load_ & here).any():
        continue
    a, b = co[load_ & here], co[rest & here]
    low, mid = a[:, 2].min(), a[a[:, 2] < a[:, 2].min() + .7][:, :2].mean(0)
    near = b[np.hypot(*(b[:, :2] - mid).T) < .55]
    if len(near):
        clear.append((round(float(low - near[:, 2].max()), 2), round(float(p), 3), near[near[:, 2].argmax()].round(2).tolist()))
check("the load passes over everything under it", min(clear)[0] > -.35, sorted(clear)[:3])  # the tub goes down among boards and beams
check("the hook stays under the jib", all(C.at(p)[1] + 1.5 < 12.6 + C.at(p)[3] for p in np.linspace(C.first, C.last, 400)))

if len(sys.argv) > 4:  # the model for the game carries the same hours, paths and kinds
    raw = Path(sys.argv[4]).read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]
    prims = doc["meshes"][0]["primitives"]

    def read(name, wide):
        rows = []
        for q in prims:
            a = doc["accessors"][q["attributes"][name]]
            v = doc["bufferViews"][a["bufferView"]]
            rows.append(np.frombuffer(data, "f4", a["count"] * wide, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide).astype(float))
        return np.concatenate(rows)
    q = read("POSITION", 3)
    uv = [read(f"TEXCOORD_{i}", 2) * (1, -1) + (0, 1) for i in (1, 2, 3, 4)]
    got = np.column_stack([q[:, 0], -q[:, 2], q[:, 1], *uv])
    want = np.column_stack([w.co, w.start[o], w.end[o], w.path[:, :2], w.path[:, 2], (w.dur * np.where(w.leaves, 1, -1))[o], w.kind, 0 * w.kind])
    some = np.random.default_rng(1).choice(len(got), 3000, replace=False)
    want = want[np.argsort(want[:, 0])]
    lo, hi = np.searchsorted(want[:, 0], got[some, 0] - .003), np.searchsorted(want[:, 0], got[some, 0] + .003)
    far = np.array([abs(want[a:b] - g).max(1).min() if b > a else 9 for g, a, b in zip(got[some], lo, hi)])
    check("the model for the game carries the same hours, paths and kinds", (far < .003).all() and all("TANGENT" in q["attributes"] for q in prims), f"{(far >= .003).sum()} of 3000")
print("problems:", len(bad))
raise SystemExit(len(bad) > 0)
