"""Checks of the Crystal Mine coming back (T374): python3 verify_coming_back.py <work dir> <dir with crystal-mine-{light,stage-1,stage-2}.glb>"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

import coming_back as cb

WORK, APPROVED = Path(sys.argv[1]), Path(sys.argv[2])
KIND = {5126: "f4", 5125: "u4", 5123: "u2", 5121: "u1"}
bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info)
    ok or bad.append(name)


def load(path):
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w).astype(float)
    return doc, get


z_up = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
mine = cb.Return(WORK / "pieces.npz")
d = np.load(WORK / "pieces.npz")
o = mine.owner
face_part = o[mine.corner[np.cumsum(mine.sizes) - mine.sizes]]
tris = mine.sizes - 2
print("triangles", tris.sum(), "most at once", max(tris[mine.there(p)[face_part]].sum() for p in np.linspace(0, 1, 101)), "| parts", len(mine.parts))

check("empty ground at 0", not mine.there(0).any() and (mine.at(0)[:, 2] < 0).all())
before = {p: mine.at(p) for p in (.2, .47, .83)}
check("the same picture forwards and backwards", all((mine.at(p) == before[p]).all() for p in (.83, .47, .2)))

rest = lambda p: [k for k in range(len(mine.t0)) if mine.t0[k] < p - 1e-9 < mine.t1[k] - 1e-9 and mine.there(p)[mine.seg_part[k]]]
at_stage = np.isfinite(d["matrix"]).all((2, 3))
for s, p, name in ((1, .30, "stage-1"), (2, .56, "stage-2"), (3, 1.0, "light")):
    here = mine.there(p)
    check(f"{name}: nothing on its way", not rest(p), sorted({mine.names[mine.seg_part[k]] for k in rest(p)}))
    want = set(d["name"][at_stage[:, s - 1]].tolist())
    check(f"{name}: the pieces of that stage and no other", set(mine.names[here].tolist()) == want, (here.sum(), len(want)))
    # The approved model itself: every corner in its place, with its place on the picture. Its corners stop at the ground.
    doc, get = load(APPROVED / f"crystal-mine-{name}.glb")
    co, loops, grid = mine.at(p), here[o[mine.corner]], {}
    co[:, 2] = np.where(co[:, 2] > -20, np.maximum(co[:, 2], 0), co[:, 2])
    for q, uv in zip(co[mine.corner[loops]], mine.uv[loops]):
        grid.setdefault((round(uv[0] * 2000), round(uv[1] * 2000)), []).append((*q, *uv))
    count, off = 0, []
    for prim in doc["meshes"][0]["primitives"]:
        at = prim["attributes"]
        for q, uv in zip(z_up(get(at["POSITION"])), get(at["TEXCOORD_0"])):
            a, b = round(uv[0] * 2000), round((1 - uv[1]) * 2000)
            near = [r for i in (-1, 0, 1) for j in (-1, 0, 1) for r in grid.get((a + i, b + j), ())]
            gap = min((np.linalg.norm(np.array(r[:3]) - q) for r in near), default=9)
            count += 1
            if gap > .003:
                off.append(f"{mine.names[o[np.linalg.norm(co - q, axis=1).argmin()]]} {gap:.3f}")
    check(f"{name}: every corner of the approved model is in its place, with its place on the picture", not off, f"{len(off)} of {count} off {sorted(set(off))[:5]}")

# One frame of the film is 1/576.
steps = np.linspace(0, 1, 577)
most, who, pop = 0, None, set()
old, was = mine.at(0), mine.there(0)
for p in steps[1:]:
    co, here = mine.at(p), mine.there(p)
    both = (was & here)[o]
    move = np.where(both, np.linalg.norm(co - old, axis=1), 0)
    if move.max() > most:
        most, who = move.max(), (mine.names[o[move.argmax()]], round(p, 3))
    old, was = co, here
check("no jumps from one frame to the next", most < .75, (round(float(most), 2), who))
# These begin or end inside another piece: crystals in their stumps, the load floor between the sides, the top of the foot in the stone.
HIDDEN = ("1 crystal", "crystal", "Cube.033", "foot top")
edges = np.unique(np.r_[mine.start, mine.end[mine.end < 1], mine.gap[mine.gap < 1]])
for t in edges:
    co = mine.at(t if (mine.start == t).any() or (mine.gap[:, 1] == t).any() else t - 1e-9)
    turning = (mine.start == t) | (mine.end == t) | (mine.gap == t).any(1)
    use = turning[o] & (co[:, 2] > .06)
    for n in np.unique(o[use]):
        if np.ptp(co[o == n], axis=0).max() > .05 and not str(mine.names[n]).startswith(HIDDEN):
            pop.add((str(mine.names[n]), round(float(t), 3)))
check("nothing appears or goes in sight, but what others cover", not pop, sorted(pop)[:8])
# The new crystal begins inside its stump, and the stump ends inside the crystal.
part = {str(n): k for k, n in enumerate(mine.names)}
for t, inner, outer in ((cb.GROW[0][0], "crystal", "1 crystal"), (cb.GROW[0][1] - 1e-6, "1 crystal", "crystal")):
    co = mine.at(t)
    boxes = [(co[o == part[inner + k]], co[o == part[outer + k]]) for k in ("", *(f".{n:03d}" for n in range(1, 7)))]
    check(f"{inner} is inside {outer} at {t:.3f}", all((a.max(0) <= b.max(0) + .06).all() and (a.min(0)[:2] >= b.min(0)[:2] - .06).all() for a, b in boxes), [np.maximum(a.max(0) - b.max(0), 0).round(2).tolist() for a, b in boxes if (a.max(0) > b.max(0) + .06).any()])
path = WORK / "crystal-mine-coming-back.glb"
if path.exists():
    doc, get = load(path)
    clip = doc["animations"][0]
    joints = len(doc["skins"][0]["joints"])
    prims = [m for m in doc["meshes"][0]["primitives"]]
    pos = np.concatenate([get(m["attributes"]["POSITION"]) for m in prims])
    bone = np.concatenate([get(m["attributes"]["JOINTS_0"])[:, 0] for m in prims]).astype(int)
    tracks = [(c["target"]["node"], c["target"]["path"], get(clip["samplers"][c["sampler"]]["input"])[:, 0], get(clip["samplers"][c["sampler"]]["output"])) for c in clip["channels"]]
    worst = 0
    for p in (.12, .30, .347, .43, .56, .70, .84, .95, 1):
        v = {k: np.array([n.get(k, (0, 0, 0)) for n in doc["nodes"][:joints]], float) for k in ("translation", "rotation", "scale")}
        for node, what, t, out in tracks:
            if node < joints:
                v[what][node] = [np.interp(p, t, out[:, i]) for i in range(out.shape[1])]
        q = v["rotation"] / np.linalg.norm(v["rotation"], axis=1, keepdims=True)
        got = z_up(v["translation"][bone] + cb.q_turn(q[bone][:, [3, 0, 1, 2]], pos * v["scale"][bone]))
        shown = v["scale"][bone].max(1) > .5
        c, q2, s = mine.pose(p)
        local = z_up(pos)
        want = c[bone] + cb.q_turn(q2[bone], local * s[bone])
        use = shown & mine.there(p)[bone]
        assert use.sum() > 3000
        gap = np.linalg.norm(got - want, axis=1) * use
        if gap.max() > worst:
            worst, who = gap.max(), (p, str(mine.names[bone[gap.argmax()]]))
    check("the model for the game moves as the film does", worst < .06, (round(float(worst), 3), who))
raise SystemExit(len(bad))
