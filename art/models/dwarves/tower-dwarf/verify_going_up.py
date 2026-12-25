"""Checks of the Dwarf Tower going up (T364): python3 verify_going_up.py <places.pickle> <dir with tower-dwarf-{light,stage-1,stage-2}.glb> [tower-dwarf-going-up.glb]"""
import json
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
check("only the finished tower at 1", (w.there(1) == w.final).all())

first = np.r_[0, np.cumsum(w.size)[:-1]]
side = np.cross(w.co[first + 1] - w.co[first], w.co[first + 2] - w.co[first]) + np.cross(w.co[first + 2] - w.co[first], w.co[first + w.size - 1] - w.co[first]) * (w.size > 3)[:, None]
wrong = (side * np.add.reduceat(w.no, first)).sum(1) < -1e-7
check("faces look the way of their normals", wrong.mean() < .002, f"{wrong.sum()} of {len(wrong)}")

for p, name in ((.30, "stage-1"), (.56, "stage-2"), (1.0, "light")):
    here = w.there(p)
    check(f"{name}: nothing on its way", not (w.on_way(p)[here] * np.abs(w.path).reshape(-1, 3).max(1)[np.r_[0, np.cumsum(w.size)[:-1]]][here] > 1e-6).any())
    co = w.at(p)[here[o]]
    uv = w.uv[here[o]]
    for part, (q, place) in load(models / f"tower-dwarf-{name}.glb").items():
        far = nearest(q, co)
        # What nobody can see is not kept: the inside of the wall under the floor of stage 2.
        inside = (np.hypot(q[:, 0], q[:, 1]) < 1.62) & (q[:, 2] < 4.35) & (part == "wall")
        # The clay in the tub is heaped anew for each stage; the work carries that of stage 1.
        clay = (part == "crane") & (np.hypot(q[:, 0] - 1.28, q[:, 1] + .12) < .33) & (far < .1)
        off = (far > .02) & ~inside & ~clay
        check(f"{name}, {part}: every corner of the approved model is in its place", not off.any(), f"{off.sum()} of {len(q)}, farthest {far[~inside].max():.3f} {q[off][:3].round(2).tolist() if off.any() else ''}")
        if part == "wall":
            both = nearest(np.c_[q, place * 8], np.c_[co, uv * 8])
            check(f"{name}, wall: with its place on the picture", (both[~inside] < .03).mean() > .97, f"{(both[~inside] < .03).mean():.3f}")
    # And nothing else: corners of the work far from the approved model.
    every = np.concatenate([q for q, _ in load(models / f"tower-dwarf-{name}.glb").values()])
    seen = nearest(co, every)
    extra = (seen > .45) & ~((np.hypot(co[:, 0], co[:, 1]) < 1.66) & (co[:, 2] < 4.2))
    check(f"{name}: nothing more than the approved model", not extra.any(), f"{extra.sum()} corners, {co[extra][:4].round(2).tolist()}")

old, was, most, who = w.at(0), w.there(0), 0, None
for p in frames[1:]:
    co, here = w.at(p), w.there(p)
    move = np.where((was & here)[o], np.linalg.norm(co - old, axis=1), 0)
    if move.max() > most:
        most, who = float(move.max()), (int(w.kind[move.argmax()]), round(float(p), 3), co[move.argmax()].round(1).tolist())
    old, was = co, here
check("no jumps from one frame to the next", most < .8, (round(most, 2), who))

# Every layer of clay lies on another one.
walls = up.Walls(up.pickle.load(open(sys.argv[1], "rb")))
check("no clay before the clay under it", all((np.diff(r[:, 1]) > 0).all() and (np.diff(r[:, 0]) > -.02).all() for r in walls.laid.values()))
for p in (.12, .2, .30, .4, .5, .56, .65, .74):
    z, turn = up.shutters(p)
    tops = [max([h for h, t in r if t <= p], default=0) for r in walls.laid.values()]
    check(f"shutters stand on the wall at {p}", z - .5 < np.mean(tops) < z + 1.0, (round(z, 2), round(float(np.mean(tops)), 2)))
# The load keeps clear of the clay on its way over it.
clear = []
for p in np.linspace(*up.CRANE, 400):
    turn, lift, _, grown = up.crane(p)
    d = np.array((-1, -.22)) / np.hypot(1, .22) * 3.81
    at = up.BASE[:2] + np.array((d[0] * np.cos(turn) - d[1] * np.sin(turn), d[0] * np.sin(turn) + d[1] * np.cos(turn)))
    top = max([h for r in walls.laid.values() for h, t in r if t <= p], default=0)
    if np.hypot(*at) < 2.5:
        clear.append((round(lift - top, 2), round(float(p), 3)))
check("the load passes over the wall", min(clear)[0] > .3, min(clear))
check("the hook stays under the jib", all(up.crane(p)[1] + 1 < 8.4 + up.crane(p)[3] for p in np.linspace(*up.CRANE, 400)))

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
