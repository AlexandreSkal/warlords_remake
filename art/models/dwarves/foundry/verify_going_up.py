"""Checks of the Dwarf Foundry going up (T442), from ../armory/verify_going_up.py: python3 verify_going_up.py <places.pickle> <dir with foundry-{light,stage-1,stage-2}.glb> [foundry-going-up.glb]

The slow parts (the three stages, the jumps, the load) run in five processes of their own."""
import json
import multiprocessing
import struct
import sys
from pathlib import Path

import numpy as np

import going_up as up

KIND = {5126: "f4", 5125: "u4", 5123: "u2", 5121: "u1"}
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
        prims = doc["meshes"][node["mesh"]]["primitives"]
        co, uv = (np.concatenate([get(p["attributes"][k]) for p in prims]) for k in ("POSITION", "TEXCOORD_0"))
        out[node["name"].split(".")[0]] = np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1), np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    return out


def nearest(a, b):
    """Distance from each of a to the closest of b."""
    a, back = np.unique(a.round(5), axis=0, return_inverse=True)
    b = np.unique(b.round(4), axis=0)
    d = np.concatenate([np.sqrt(((q[:, None] - b[None]) ** 2).sum(2).min(1)) for q in np.array_split(a, len(a) // 200 + 1)])
    return d[back.reshape(-1)]


w = up.everything(sys.argv[1])
models = Path(sys.argv[2])
tri, o = w.size - 2, w.owner
frames = np.linspace(0, 1, 721)
print("triangles", tri.sum(), "| most at once", max((int(tri[w.there(p)].sum()), round(p, 2)) for p in frames[::4]), "| at the stages", [int(tri[w.there(p)].sum()) for p in (.30, .56, 1)])
check("empty ground at 0", not w.there(0).any() and (w.at(0)[:, 2] < 0).all())
before = {p: w.at(p) for p in (.2, .47, .83)}
check("the same picture forwards and backwards", all((w.at(p) == before[p]).all() for p in (.83, .47, .2)))
check("only the finished building at 1", (w.there(1) == w.final).all())

first = np.r_[0, np.cumsum(w.size)[:-1]]
side = np.cross(w.co[first + 1] - w.co[first], w.co[first + 2] - w.co[first]) + np.cross(w.co[first + 2] - w.co[first], w.co[first + w.size - 1] - w.co[first]) * (w.size > 3)[:, None]
wrong = (side * np.add.reduceat(w.no, first)).sum(1) < -1e-7
check("faces look the way of their normals", wrong.mean() < .002, f"{wrong.sum()} of {len(wrong)}")

def stage(p, name):
    out = []
    here = w.there(p)
    moving = (w.on_way(p)[here] * np.abs(w.path).reshape(-1, 3).max(1)[np.r_[0, np.cumsum(w.size)[:-1]]][here] > 1e-6)
    out.append((f"{name}: nothing on its way", not moving.any(), (moving.sum(), sorted(set(np.c_[w.start, w.end, w.dur][here][moving].round(4)[:, 0].tolist()))[:12])))
    co = w.at(p)[here[o]]
    uv = w.uv[here[o]]
    for part, (q, place) in load(models / f"foundry-{name}.glb").items():
        far = nearest(q, co)
        # The clay in the tub is heaped anew for each stage; the work carries that of stage 1.
        clay = (part == "crane") & (np.hypot(q[:, 0] - up.r.Crane.HOOK[0], q[:, 1] - up.r.Crane.HOOK[1]) < .60) & (far < .12)
        off = (far > .04) & ~clay
        out.append((f"{name}, {part}: every corner of the approved model is in its place", not off.any(), f"{off.sum()} of {len(q)}, farthest {far.max():.3f} {q[off][:4].round(2).tolist() if off.any() else ''}"))
        if part == "wall":
            both = nearest(np.c_[q, place * 8], np.c_[co, uv * 8])
            out.append((f"{name}, wall: with its place on the picture", (both < .03).mean() > .97, f"{(both < .03).mean():.3f}"))
    # And nothing else: corners of the work far from the approved model.
    every = np.concatenate([q for q, _ in load(models / f"foundry-{name}.glb").values()])
    seen = nearest(co, every)
    extra = (seen > .8) & ~(np.hypot(co[:, 0] - up.D[0], co[:, 1] - up.D[1]) < 3.65)  # what the walls hide is not in the approved model
    out.append((f"{name}: nothing more than the approved model", not extra.any(), f"{extra.sum()} corners, {co[extra][:4].round(2).tolist()}"))
    return out


def jumps(lo, hi):
    old, was, most, who = w.at(frames[lo]), w.there(frames[lo]), 0, None
    for p in frames[lo + 1:hi + 1]:
        co, here = w.at(p), w.there(p)
        move = np.where((was & here)[o], np.linalg.norm(co - old, axis=1), 0)
        if move.max() > most:
            most, who = float(move.max()), (int(w.kind[move.argmax()]), round(float(p), 3), co[move.argmax()].round(1).tolist())
        old, was = co, here
    return most, who


def load_clear():
    clear = []
    tub = (w.kind == up.KINDS["load"]) & (w.start[o] < .2)
    rest = ~np.isin(w.kind, (up.KINDS["load"], up.KINDS["jib"], up.KINDS["wheel"]))
    for p in np.linspace(up.CRANE.first, up.CRANE.last, 240):
        co, here = w.at(p), w.there(p)[o]
        if not (tub & here).any():
            continue
        a, b = co[tub & here], co[rest & here]
        low, mid = a[:, 2].min(), a[a[:, 2] < a[:, 2].min() + .7][:, :2].mean(0)
        near = b[np.hypot(*(b[:, :2] - mid).T) < .60]
        if len(near):
            clear.append((round(float(low - near[:, 2].max()), 2), round(float(p), 3), near[near[:, 2].argmax()].round(2).tolist()))
    return min(clear)


with multiprocessing.get_context("fork").Pool(5) as pool:
    stages = [pool.apply_async(stage, q) for q in ((.30, "stage-1"), (.56, "stage-2"), (1.0, "light"))]
    moves = [pool.apply_async(jumps, q) for q in ((0, 240), (240, 480), (480, 720))]
    load_ = pool.apply_async(load_clear)
    for q in stages:
        for row in q.get():
            check(*row)
    most = max((q.get() for q in moves), key=lambda q: q[0])
    check("no jumps from one frame to the next", most[0] < .8, (round(most[0], 2), most[1]))
    clear = load_.get()
check("the load passes over everything under it", clear[0] > .15, clear)

# The big pieces: whole on their way, on the ground or on what carries them; and the load keeps clear of what is under it.
for way, name, origin, pieces in ((up.BLADE, "blade", up.B, ("blade", "blade edge")), (up.AXLE, "axle", up.C, ("axle", "hub")), (up.HOOP, "hoop", up.C + .6 * up.U, ("wheel hoop",))):
    q = np.concatenate([p["co"] for p in w.pieces if up.chart(p) in pieces]) - origin
    z = min(float((q @ R.T + c)[:, 2].min()) for c, R in zip(way.c, way.R))
    check(f"the {name} never sinks into the ground", z > -.12, round(z, 2))
check("the hook stays under the jib", all(up.CRANE.at(p)[1] + 1.4 < 11.0 for p in np.linspace(up.CRANE.first, up.CRANE.last, 400)))

if len(sys.argv) > 3:  # the model for the game carries the same hours, paths and kinds
    raw = Path(sys.argv[3]).read_bytes()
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
raise SystemExit(len(bad))
