"""Checks of the Ore Mine coming back (T365): python3 verify_coming_back.py <work dir> <dir with ore-mine-{light,stage-1,stage-2}.glb> [level-2|level-3]"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

import coming_back as cb
import coming_back_level
import coming_back_level_2

WORK, APPROVED, LEVEL = Path(sys.argv[1]), Path(sys.argv[2]), next((n for n in (2, 3) if f"level-{n}" in sys.argv), 0)  # 0: level 1
NAME = f"ore-mine-level-{LEVEL}" if LEVEL else "ore-mine"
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
mine = {0: cb, 2: coming_back_level_2, 3: coming_back_level}[LEVEL].Return(WORK / "pieces.npz")
d = np.load(WORK / "pieces.npz")
o = mine.owner
face_part = o[mine.corner[np.cumsum(mine.sizes) - mine.sizes]]
tris = mine.sizes - 2
print("triangles", tris.sum(), "most at once", max(tris[mine.there(p)[face_part]].sum() for p in np.linspace(0, 1, 101)), "| parts", len(mine.parts))

check("empty ground at 0", not mine.there(0).any() and (mine.at(0)[:, 2] < 0).all())
before = {p: mine.at(p) for p in (.2, .47, .83)}
check("the same picture forwards and backwards", all((mine.at(p) == before[p]).all() for p in (.83, .47, .2)))

rows = np.r_[0, np.cumsum(d["verts"])]
middles = lambda s, use: np.array([d["co"][rows[i]:rows[i + 1]].mean(0) for i in range(len(rows) - 1) if d["stage"][i] == s and use(i)])
for s, p, name in ((1, .30, "stage-1"), (2, .56, "stage-2"), (3, 1.0, "light")):
    here = mine.there(p)
    on = [k for k in range(len(mine.t0)) if mine.t0[k] < p - 1e-9 < mine.t1[k] - 1e-9 and here[mine.seg_part[k]]]
    check(f"{name}: nothing on its way", not on, sorted({mine.names[mine.seg_part[k]] for k in on}))
    want = d["verts"][d["stage"] == s].sum()
    check(f"{name}: as many corners as the pieces of that stage", here[o].sum() == want, (here[o].sum(), want))
    # The approved model itself: every corner in its place, with its place on the picture.
    doc, get = load(APPROVED / f"{NAME}-{name}.glb")
    co, loops, grid = mine.at(p), here[o[mine.corner]], {}
    for q, uv in zip(co[mine.corner[loops]], mine.uv[loops]):
        grid.setdefault((round(uv[0] * 2000), round(uv[1] * 2000)), []).append((*q, *uv))
    # Ore, rocks and the lumps on the knees of the hoist are turned as in the finished mine in every stage; their middles count.
    stones = middles(s, lambda i: d["stone"][i] and d["group"][i] != "crumbs")
    crumb, unseen = here[o] & (mine.names[o] == "crumb"), 0
    count, turned, off = 0, 0, []
    for prim in doc["meshes"][0]["primitives"]:
        at = prim["attributes"]
        for q, uv in zip(z_up(get(at["POSITION"])), get(at["TEXCOORD_0"])):
            a, b = round(uv[0] * 2000), round((1 - uv[1]) * 2000)
            near = [r for i in (-1, 0, 1) for j in (-1, 0, 1) for r in grid.get((a + i, b + j), ())]
            gap = min((np.linalg.norm(np.array(r[:3]) - q) for r in near), default=9)
            count += 1
            if gap > (.003 if s == 3 else .012):  # the concept script lays fallen pieces some mm elsewhere in each run
                if s < 3 and np.linalg.norm(stones - q, axis=1).min() < .40:
                    turned += 1
                elif np.linalg.norm(co[crumb] - q, axis=1).min(initial=9) < .012:
                    unseen += 1  # the crumb is there; this side of it counts as hidden here
                else:
                    off.append(f"{mine.names[o[np.linalg.norm(co - q, axis=1).argmin()]]} {gap:.3f}")
    check(f"{name}: every corner of the approved model is in its place, with its place on the picture", len(off) < .001 * count and all(q.startswith("crumb ") for q in off), f"{len(off)} of {count} off, {turned} of loose stones that lie turned another way, {unseen} on hidden sides of crumbs {sorted(set(off))[:5]}")
    have = np.array([co[o == n].mean(0) for n in np.where(here)[0] if mine.names[n] in ("ore", "rocks")])
    want = middles(s, lambda i: d["group"][i] in ("ore", "rocks"))
    check(f"{name}: ore and rocks lie where the stage has them", len(have) == len(want) and max(np.linalg.norm(want - q, axis=1).min() for q in have) < .003, len(have))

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
# These change under rubble, crust, water, walls or cap, or grow from nothing.
HIDDEN = {"filling", "core", "crust", "molten", "metal", "ore-fill", "vat-fill", "vat-dark", "line", "embers"}
in_rubble = lambda c: abs(c[0]) < 2.4 and abs(c[1]) < 2.0
edges = np.unique(np.r_[mine.start, mine.end[mine.end < 1], mine.gap[mine.gap < 1]])
for t in edges:
    co = mine.at(t if (mine.start == t).any() or (mine.gap[:, 1] == t).any() else t - 1e-9)
    turning = (mine.start == t) | (mine.end == t) | (mine.gap == t).any(1)
    use = turning[o] & (co[:, 2] > .06)
    for n in np.unique(o[use]):
        if np.ptp(co[o == n], axis=0).max() > .05 and str(mine.names[n]) not in HIDDEN and not (mine.names[n] == "crumb" and in_rubble(mine.parts[n].pivot)):
            pop.add((str(mine.names[n]), round(float(t), 3)))
check("nothing appears or goes in sight, but what others cover", not pop, sorted(pop)[:8])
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
    # What changes shape: the finished shape and its weighted differences.
    worst, who = 0, None
    for j, k in enumerate(mine.skins):
        node = joints + 2 + j
        prim = doc["meshes"][doc["nodes"][node]["mesh"]]["primitives"][0]
        base_y, to_y = get(prim["attributes"]["POSITION"]), [get(t["POSITION"]) for t in prim["targets"]]
        for p in np.linspace(max(k.part.start, .01) + .004, min(k.part.end, 1) - .004, 9):
            now = {what: (t, out) for n, what, t, out in tracks if n == node}
            t, out = now["weights"]
            w = [np.interp(p, t, q) for q in out.reshape(len(t), -1).T]
            if "scale" in now:
                assert np.interp(p, now["scale"][0], now["scale"][1][:, 0]) > .99, (k.part.name, p)
            rest = {"translation": (0, 0, 0), "rotation": (0, 0, 0, 1), **doc["nodes"][node]}
            c, q = (np.array([np.interp(p, now[what][0], v) for v in now[what][1].T]) if what in now else np.array(rest[what]) for what in ("translation", "rotation"))
            got = z_up((c + cb.q_turn((q / np.linalg.norm(q))[None][:, [3, 0, 1, 2]], base_y + sum(a * b for a, b in zip(w, to_y)))))
            want = mine.at(p)[k.rows]
            gap = max(np.linalg.norm(want - q, axis=1).min() for q in got[::3])
            worst, who = max((worst, who), (gap, (k.part.name, round(float(p), 3))), key=lambda q: q[0])
    check("rubble, core and vat of the model for the game change shape as in the film", worst < .03, (round(float(worst), 3), who))
raise SystemExit(len(bad))
