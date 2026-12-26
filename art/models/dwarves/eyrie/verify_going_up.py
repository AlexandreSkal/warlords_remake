"""Checks of the Dwarf Eyrie going up (T456): python3 verify_going_up.py <level> <work dir> <dir of the approved light GLBs> [the model for the game]

Level 1: empty ground at 0, the approved stages at .30 and .56, the approved building at 1. Levels 2 and 3: the approved
building of the level below at 0 and that of the level at 1. From ../citadel-wbc2/ and ../workshop/; new is the look for
holes on the way. About half a minute, in eight processes.
"""
import json
import multiprocessing
import struct
import sys
from pathlib import Path

import numpy as np

import work
from holes import GAME, holes

KIND = {5126: "f4", 5125: "u4", 5123: "u2", 5121: "u1"}
LEVEL, WORK, models = int(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info, flush=True)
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
        if "mesh" in node:
            prims = doc["meshes"][node["mesh"]]["primitives"]
            co, uv = (np.concatenate([get(p["attributes"][k]) for p in prims]) for k in ("POSITION", "TEXCOORD_0"))
            out[node["name"].split(".")[0]] = np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1), np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    return out


def nearest(a, b):
    """Distance from each of a to the closest of b."""
    a, back = np.unique(a.round(5), axis=0, return_inverse=True)
    b = np.unique(b.round(4), axis=0)
    b, d = b[np.argsort(b[:, 0])], np.empty(len(a))
    for k in np.array_split(np.argsort(a[:, 0]), len(a) // 100 + 1):  # neighbours in x first, all of them only for what is far
        lo, hi = np.searchsorted(b[:, 0], (a[k][:, 0].min() - .05, a[k][:, 0].max() + .05))
        some = b[lo:hi]
        d[k] = np.sqrt(((a[k][:, None] - some[None]) ** 2).sum(2).min(1)) if len(some) else 9
        late = k[d[k] > .05]
        if len(late):
            d[late] = np.sqrt(((a[late][:, None] - b[None]) ** 2).sum(2).min(1))
    return d[back.reshape(-1)]


if LEVEL == 1:
    import going_up
    w = going_up.everything(WORK)
    moments = ((.30, "eyrie-stage-1"), (.56, "eyrie-stage-2"), (1.0, "eyrie-light"))
else:
    import upgrades
    w = upgrades.everything(WORK, LEVEL)
    name_ = lambda n: "eyrie-light" if n == 1 else f"eyrie-level-{n}-light"  # noqa: E731
    moments = ((0.0, name_(LEVEL - 1)), (1.0, name_(LEVEL)))
tri, o, first = w.size - 2, w.owner, np.r_[0, np.cumsum(w.size)[:-1]]
frames = np.linspace(0, 1, w.seconds * 24 + 1)  # those of the film
H = w.crane


def stage(p, name):
    out = []
    here = w.there(p)
    far = np.maximum.reduceat(np.abs(w.path).max(1), first)
    moving = w.on_way(p)[here] * far[here] > 1e-6
    out.append((f"{name}: nothing on its way", not moving.any(), (int(moving.sum()), sorted(set(w.start[here][moving].round(4).tolist()))[:12])))
    co, uv = w.at(p)[here[o]], w.uv[here[o]]
    model = load(models / f"{name}.glb")
    for part, (q, place) in model.items():
        d = nearest(q, co)
        off = d > .02
        out.append((f"{name}, {part}: every corner of the approved model is in its place", not off.any(), f"{off.sum()} of {len(q)}, farthest {d.max():.3f} {q[off][:: max(1, off.sum() // 6)][:7].round(2).tolist() if off.any() else ''}"))
        both = nearest(np.c_[q, place * 8], np.c_[co, uv * 8])
        share = (both[~off] < .03).mean()
        # The two stages took the wood of the crane and the stock from other places of the same picture; the film keeps one.
        out.append((f"{name}, {part}: with its place on the picture", share > (.97 if part in ("wall", "works") else .3), f"{share:.3f}"))
    extra = nearest(co, np.concatenate([q for q, _ in model.values()])) > .8
    out.append((f"{name}: nothing more than the approved model", not extra.any(), f"{extra.sum()} corners, {co[extra][:: max(1, extra.sum() // 5)][:6].round(2).tolist()}"))
    return out


def jumps(lo, hi):
    """The longest way of a corner between two frames; also from one copy of a face to the next one at its place."""
    old, was, most = w.at(frames[lo]), w.there(frames[lo]), []
    for p in frames[lo + 1:hi + 1]:
        co, here = w.at(p), w.there(p)
        move = np.where((was & here)[o], np.linalg.norm(co - old, axis=1), 0)
        i = int(move.argmax())
        most.append((round(float(move[i]), 2), int(w.kind[i]), round(float(p), 3), co[i].round(1).tolist()))
        old, was = co, here
    return sorted(most)[-3:]


def clear(some):
    """How far what hangs on the hook stays over what is under it."""
    out, kinds = [], w.kind
    rest = ~np.isin(kinds, (work.KINDS["load"], work.KINDS["jib"], work.KINDS["wheel"]))
    for p in some:
        co, here = w.at(p), w.there(p)[o]
        use = (kinds == work.KINDS["load"]) & here & (w.on_way(p)[o] < 1e-6)
        if not use.any():
            continue
        a, b = co[use], co[rest & here & (w.on_way(p)[o] < 1e-6)]
        mid, low = a[a[:, 2] < a[:, 2].min() + .7][:, :2].mean(0), a[:, 2].min()
        near = b[np.hypot(*(b[:, :2] - mid).T) < .55]
        if len(near) and H.at(p)[1] > 2.2:
            out.append((round(float(low - near[:, 2].max()), 2), round(float(p), 3), near[near[:, 2].argmax()].round(2).tolist()))
    return sorted(out)[:3]


def open_(p):
    """Share of looks from the game camera that end on the back of a face of the building."""
    here = w.there(p) & ~straw  # the approved sheaves are open at the top
    corner = np.stack([first, first + 1, first + 2], 1)[here]
    more = np.stack([first, first + 2, first + 3], 1)[here & (w.size == 4)]
    seen, back = holes(w.at(p)[np.concatenate([corner, more])], .07, GAME)
    return round(len(back) / max(seen, 1), 4), round(float(p), 3), back[len(back) // 2].round(1).tolist() if len(back) else None


straw = np.isin(w.uv[first].round(5) @ (1, 7), np.concatenate([q["uv"].round(5) @ (1, 7) for S in w.S.values() for q in S if q["name"].startswith("sheaf")]))
print("triangles", tri.sum(), "| most at once", max((int(tri[w.there(p)].sum()), round(float(p), 2)) for p in frames[::4]), "| at the moments", [int(tri[w.there(p)].sum()) for p, _ in moments])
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

with multiprocessing.get_context("fork").Pool(8) as pool:
    n = len(frames) - 1
    stages = [pool.apply_async(stage, q) for q in moments]
    moves = [pool.apply_async(jumps, (n * i // 8, n * (i + 1) // 8)) for i in range(8)]
    loads = [pool.apply_async(clear, (q,)) for q in np.array_split(np.linspace(H.first, H.last, 360), 8)]
    looks = pool.map_async(open_, np.linspace(.03, .97, 48), chunksize=1)
    for q in stages:
        for row in q.get():
            check(*row)
    far = sorted(sum((q.get() for q in moves), []))
    check("no jumps from one frame to the next", far[-1][0] < 1.0, far[-3:])
    near = sorted(sum((q.get() for q in loads), []))
    check("the load passes over everything under it", near[0][0] > -.35, near[:3])  # it goes down among boards and rock
    back = sorted(looks.get(), key=lambda q: q[0])
    check("no holes on the way, from the game camera", back[-1][0] < .012, back[-4:])
check("the hook stays under the jib", all(H.at(p)[1] + 1.27 < 11.0 + H.raised for p in np.linspace(H.first, H.last, 400)))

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
