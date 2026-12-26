"""Checks of the Gold Mine coming back (T359): python3 verify_coming_back.py <work dir> <dir with gold-mine-{light,stage-1,stage-2}.glb> [level-2|level-3]"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

import coming_back as cb
import coming_back_level
import coming_back_level_2

WORK, APPROVED, LEVEL = Path(sys.argv[1]), Path(sys.argv[2]), next((n for n in (2, 3) if f"level-{n}" in sys.argv), 1)
NAME = f"gold-mine-level-{LEVEL}" if LEVEL > 1 else "gold-mine"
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
mine = {1: cb, 2: coming_back_level_2, 3: coming_back_level}[LEVEL].Return(WORK / "pieces.npz")
d = np.load(WORK / "pieces.npz")
face_part = mine.owner[mine.corner[np.cumsum(mine.sizes) - mine.sizes]]
tris = mine.sizes - 2
print("triangles", tris.sum(), "most at once", max(tris[mine.there(p)[face_part]].sum() for p in np.linspace(0, 1, 101)), "| parts", len(mine.parts))

check("empty ground at 0", not mine.there(0).any() and (mine.at(0)[:, 2] < 0).all())
before = {p: mine.at(p) for p in (.2, .47, .83)}
check("the same picture forwards and backwards", all((mine.at(p) == before[p]).all() for p in (.83, .47, .2)))

o = mine.owner
starts = np.r_[0, np.cumsum(d["verts"])]
unit_tris = np.array([(q - 2).sum() for q in np.split(d["sizes"], np.cumsum(d["faces"])[:-1])])
for s, p, name in ((1, .30, "stage-1"), (2, .56, "stage-2"), (3, 1.0, "light")):
    here = mine.there(p)
    on = [k for k in range(len(mine.t0)) if mine.t0[k] < p - 1e-9 < mine.t1[k] - 1e-9 and here[mine.seg_part[k]]]
    check(f"{name}: nothing on its way", not on, sorted({mine.names[mine.seg_part[k]] for k in on}))
    want = unit_tris[d["stage"] == s].sum()
    check(f"{name}: as many triangles as the approved model has before hidden faces are left out", tris[here[face_part]].sum() == want, (tris[here[face_part]].sum(), want))
    doc, get = load(APPROVED / f"{NAME}-{name}.glb")
    co = mine.at(p)
    loops = here[mine.owner[mine.corner]]
    grid = {}
    for q, uv in zip(co[mine.corner[loops]], mine.uv[loops]):
        grid.setdefault((round(uv[0] * 2000), round(uv[1] * 2000)), []).append((*q, *uv))
    far, count, off = 0, 0, []
    # The clods in the bucket were strewn anew for each stage; the return carries those of the finished mine.
    i = next(i for i in range(len(starts) - 1) if d["stage"][i] == s and d["group"][i] == "bucket" and d["stones"][i])
    clods = d["co"][starts[i]:starts[i + 1]] @ d["matrix"][i][:3, :3].T + d["matrix"][i][:3, 3]
    for prim in doc["meshes"][0]["primitives"]:
        at = prim["attributes"]
        for q, uv in zip(z_up(get(at["POSITION"])), get(at["TEXCOORD_0"])):
            uv = np.array([uv[0], 1 - uv[1]])
            a, b = round(uv[0] * 2000), round(uv[1] * 2000)
            near = [r for i in (-1, 0, 1) for j in (-1, 0, 1) for r in grid.get((a + i, b + j), ())]
            gap = min((np.linalg.norm(np.array(r[:3]) - q) for r in near), default=9)
            count += 1
            if gap > .003:
                own = np.linalg.norm(clods - q, axis=1).min()
                far += own > .003
                off.append(f"{mine.names[o[np.linalg.norm(co - q, axis=1).argmin()]]} {gap:.3f} {own:.3f}")
    check(f"{name}: every corner of the approved model is in its place, with its place on the picture", far == 0, f"{far} of {count} off, {len(off) - far} of the clods in the bucket {sorted({q for q in off if float(q.split()[-1]) > .003})[:6] if far else ''}")

# One frame of the film is 1/576, at level 2 1/648, at level 3 1/720.
steps = np.linspace(0, 1, mine.SECONDS * 24 + 1)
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
edges = np.unique(np.r_[mine.start, mine.end[mine.end < 1], mine.gap[mine.gap < 1]])
for t in edges:
    co = mine.at(t if (mine.start == t).any() or (mine.gap[:, 1] == t).any() else t - 1e-9)
    turning = (mine.start == t) | (mine.end == t) | (mine.gap == t).any(1)
    use = turning[o] & (co[:, 2] > .06)
    for n in np.unique(o[use]):
        if np.ptp(co[o == n], axis=0).max() > .05 and not mine.names[n].startswith("post-"):
            pop.add((str(mine.names[n]), round(float(t), 3)))
check("nothing appears or goes in sight, but a post that closes", not pop, sorted(pop)[:8])
for name in ("fl", "fr", "br", "bl"):
    t = next(q.start for q in mine.parts if q.name == f"post-{name}")
    a = mine.at(t - 1e-9)
    halves = np.isin(mine.names[o], [f"post-{name}-stump", f"post-{name}-top"]) & (a[:, 2] > -5)
    b = mine.at(t)[mine.names[o] == f"post-{name}"]
    check(f"post {name}: the halves meet where the whole post stands", halves.any() and abs(np.r_[a[halves].min(0) - b.min(0), a[halves].max(0) - b.max(0)]).max() < .02)

path = WORK / f"{NAME}-coming-back.glb"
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
            if what != "weights":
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
