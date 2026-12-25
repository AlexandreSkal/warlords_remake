"""Checks of the Quarry coming back (T379): python3 verify_coming_back.py <work dir> <dir with quarry-{light,stage-1,stage-2}.glb> [level-3]"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

import coming_back as cb
import coming_back_level

WORK, APPROVED, LEVEL = Path(sys.argv[1]), Path(sys.argv[2]), "level-3" in sys.argv
NAME = "quarry-level-3" if LEVEL else "quarry"
KIND, WIDE = {5126: "f4", 5125: "u4", 5123: "u2", 5121: "u1"}, {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info, flush=True)
    ok or bad.append(name)


def load(path):
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = doc["accessors"][i]
        v, w = doc["bufferViews"][a["bufferView"]], WIDE[a["type"]]
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w).astype(float)
    return doc, get


z_up = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
mine = (coming_back_level if LEVEL else cb).Return(WORK / "pieces.npz")
o = mine.owner
face_part = o[mine.corner[np.cumsum(mine.sizes) - mine.sizes]]
tris = mine.sizes - 2
print("triangles", tris.sum(), "most at once", max(tris[mine.there(p)[face_part]].sum() for p in np.linspace(0, 1, 101)), "| parts", len(mine.parts), "| shapes", [len(k.shapes) for k in mine.skins])

check("empty ground at 0", not mine.there(0).any() and (mine.at(0)[:, 2] < 0).all())
before = {p: mine.at(p) for p in (.2, .47, .83)}
check("the same picture forwards and backwards", all((mine.at(p) == before[p]).all() for p in (.83, .47, .2)))
order = [(mine.names[k], round(a, 3), round(b, 3)) for k, a, b, c in zip(mine.seg_part[1:], mine.t1[:-1], mine.t0[1:], mine.seg_part[:-1]) if k == c and b < a - 1e-6]
check("no part has two ways at once", not order, order[:6])
gaps = [(str(mine.names[k]), round(float(mine.t0[n]), 3), round(float(np.linalg.norm(mine.ac[n] - mine.bc[n - 1])), 3)) for n, k in enumerate(mine.seg_part) if n and mine.seg_part[n - 1] == k and mine.gap[k, 1] != mine.t0[n]
        and np.linalg.norm(mine.ac[n] - mine.bc[n - 1]) > .02]
check("each way starts where the last one ended", not gaps, gaps[:6])

for s, p, name in ((1, .30, "stage-1"), (2, .56, "stage-2"), (3, 1.0, "light")):
    here = mine.there(p)
    on = [k for k in range(len(mine.t0)) if mine.t0[k] < p - 1e-9 < mine.t1[k] - 1e-9 and here[mine.seg_part[k]]]
    check(f"{name}: nothing on its way", not on, sorted({str(mine.names[mine.seg_part[k]]) for k in on}))
    # The approved model itself: every corner in its place, with its place on the picture.
    doc, get = load(APPROVED / f"{NAME}-{name}.glb")
    co, loops, grid = mine.at(p), here[o[mine.corner]], {}
    co[:, 2] = np.where(co[:, 2] > -5, np.maximum(co[:, 2], 0), co[:, 2])  # the approved models are cut flat at the ground
    for q, uv in zip(co[mine.corner[loops]], mine.uv[loops]):
        grid.setdefault((round(uv[0] * 2000), round(uv[1] * 2000)), []).append(q)
    count, off = 0, []
    for prim in doc["meshes"][0]["primitives"]:
        for q, uv in zip(z_up(get(prim["attributes"]["POSITION"])), get(prim["attributes"]["TEXCOORD_0"])):
            a, b = round(uv[0] * 2000), round((1 - uv[1]) * 2000)
            near = [r for i in (-1, 0, 1) for j in (-1, 0, 1) for r in grid.get((a + i, b + j), ())]
            gap = np.linalg.norm(np.array(near) - q, axis=1).min() if near else 9
            count += 1
            if gap > .003:
                off.append(f"{mine.names[o[np.linalg.norm(co - q, axis=1).argmin()]]} {gap:.3f}")
    check(f"{name}: every corner of the approved model is in its place, with its place on the picture", not off, f"{len(off)} of {count} off {sorted(set(off))[:6]}")
    # and nothing more in sight: what is over the ground belongs to the stage
    have = np.array([co[o == n].mean(0) for n in np.where(here)[0] if mine.names[n] in ("stone", "slab", "bit")])
    want = []
    for i in np.where(mine.kind == "load")[0]:
        want += [np.maximum((mine.co_[i] @ m[:3, :3].T + m[:3, 3]) * (1, 1, 1), (-99, -99, 0)).mean(0) for m in mine.where[i][s]]
    want = np.array(want)
    check(f"{name}: loose rock lies where the stage has it, no stone more", len(have) == len(want) and max(np.linalg.norm(want - q, axis=1).min() for q in have) < .003, (len(have), len(want)))

# One frame of the film is 1/576.
most, who = 0, None
old, was = mine.at(0), mine.there(0)
for p in np.linspace(0, 1, 577)[1:]:
    co, here = mine.at(p), mine.there(p)
    move = np.where((was & here)[o], np.linalg.norm(co - old, axis=1), 0)
    if move.max() > most:
        most, who = move.max(), (str(mine.names[o[move.argmax()]]), round(p, 3))
    old, was = co, here
check("no jumps from one frame to the next", most < .75, (round(float(most), 2), who))


# What appears or goes must be under the ground or inside the rock: the highest corner over the hill at that hour.
def over_rock(p, co):
    h = mine.height(1, co[:, 0], co[:, 1])
    for s in (1, 2):
        h = h + (mine.height(s + 1, co[:, 0], co[:, 1]) - mine.height(s, co[:, 0], co[:, 1])) * cb.smooth(mine.phase(s, co[:, 0], co[:, 1], p))
    return co[:, 2] - np.maximum(h, 0)


X, Y = np.meshgrid(mine.gx, mine.gy)
over_rock.top = lambda p: -over_rock(p, np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)).reshape(X.shape)
pop = []
for t in np.unique(np.r_[mine.start, mine.end[mine.end < 1], mine.gap[mine.gap < 1]]):
    starts = (mine.start == t).any() or (mine.gap[:, 1] == t).any()
    co = mine.at(t if starts else t - 1e-9)
    turning = (mine.start == t) | (mine.end == t) | (mine.gap == t).any(1)
    for n in np.where(turning)[0]:
        some = co[o == n]
        if some[:, 2].max() < -5 or str(mine.names[n]).startswith("rock"):
            continue
        out = over_rock(t, some)
        if (out > .06).any() and some[:, 2].max() > .06:
            pop.append((str(mine.names[n]), round(float(t), 3), round(float(out.max()), 2)))
# A slab takes the place of the fallen stone it is, which goes in the same moment from the same place.
check("nothing appears or goes in sight", not pop, (len(pop), sorted(pop, key=lambda q: -q[2])[:8]))
seen = []
for k in mine.skins:  # a rock that goes or comes does so under the other one
    for t in (k.part.start, k.part.end):
        if .3 < t < 1:
            whole = np.zeros((len(mine.co), 3))
            whole[k.rows] = k.at(t)
            some = np.concatenate([[*(c := whole[mine.corner[a:a + n]]), *(c + np.roll(c, -1, 0)) / 2, c.mean(0)] for a, n in zip(np.cumsum(mine.sizes) - mine.sizes, mine.sizes) if o[mine.corner[a]] == o[k.rows[0]]])
            out = over_rock(t, some)
            far = [min(z, np.hypot(X - q[0], Y - q[1])[over_rock.top(t) >= q[2]].min(initial=9)) for q, z in zip(some[out > .05], out[out > .05])]
            seen.append((str(k.part.name), round(float(t), 3), round(float((out > .05).mean()), 3), round(float(max(far, default=0)), 2)))
check("rock appears and goes under other rock: share of its points over it, and how far out", all(q[2] < .02 and q[3] < .10 for q in seen), seen)

path = WORK / f"{NAME}-coming-back.glb"
if path.exists():
    doc, get = load(path)
    clip, joints = doc["animations"][0], len(doc["skins"][0]["joints"])
    prims = doc["meshes"][0]["primitives"]
    pos = np.concatenate([get(m["attributes"]["POSITION"]) for m in prims])
    bone = np.concatenate([get(m["attributes"]["JOINTS_0"])[:, 0] for m in prims]).astype(int)
    tracks = [(c["target"]["node"], c["target"]["path"], get(clip["samplers"][c["sampler"]]["input"])[:, 0], get(clip["samplers"][c["sampler"]]["output"])) for c in clip["channels"]]
    worst, who = 0, None
    for p in (.12, .30, .347, .43, .56, .70, .845, .95, 1):  # never within 0.00002 of an end, where the size runs to 0
        v = {k: np.array([n.get(k, (0, 0, 0)) for n in doc["nodes"][:joints]], float) for k in ("translation", "rotation", "scale")}
        for node, what, t, out in tracks:
            if node < joints:
                v[what][node] = [np.interp(p, t, out[:, i]) for i in range(out.shape[1])]
        q = v["rotation"] / np.linalg.norm(v["rotation"], axis=1, keepdims=True)
        got = z_up(v["translation"][bone] + cb.q_turn(q[bone][:, [3, 0, 1, 2]], pos * v["scale"][bone]))
        c, q2, s = mine.pose(p)
        want = c[bone] + cb.q_turn(q2[bone], z_up(pos) * s[bone])
        use = mine.there(p)[bone]
        gone = v["scale"][bone].max(1) < .01
        assert use.sum() > 3000 and gone[~use].all() and not gone[use].any(), p
        gap = np.linalg.norm(got - want, axis=1) * use
        if gap.max() > worst:
            worst, who = gap.max(), (p, str(mine.names[bone[gap.argmax()]]))
    check("the model for the game moves as the film does", worst < .06, (round(float(worst), 3), who))
    worst, who = 0, None
    for j, k in enumerate(mine.skins):
        node = joints + 2 + j
        prim = doc["meshes"][doc["nodes"][node]["mesh"]]["primitives"][0]
        base, to = z_up(get(prim["attributes"]["POSITION"])), [z_up(get(t["POSITION"])) for t in prim["targets"]]
        now = {what: (t, out) for n, what, t, out in tracks if n == node}
        for p in np.linspace(max(k.part.start, .01) + .004, min(k.part.end, 1) - .004, 7):
            t, out = now["weights"]
            w = [np.interp(p, t, q) for q in out.reshape(len(t), -1).T]
            if "scale" in now:
                assert np.interp(p, now["scale"][0], now["scale"][1][:, 0]) > .99, (k.part.name, p)
            got, want = base + sum(a * b for a, b in zip(w, to)), k.at(p)
            gap = max(np.linalg.norm(want - q, axis=1).min() for q in got[::9])
            worst, who = max((worst, who), (gap, (k.part.name, round(float(p), 3))), key=lambda q: q[0])
    check("the rock of the model for the game changes shape as in the film", worst < .03, (round(float(worst), 3), who))
raise SystemExit(len(bad))
