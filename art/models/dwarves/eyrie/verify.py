"""Checks of the light Dwarf Eyrie (T451): python3 verify.py <out dir of make_light.py> [level, 1 when left out]

Level 1 with its stages; from level 2 on also against the level below: what stays has the same corners.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT, LEVEL = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 1
FILE = lambda n: OUT / ("eyrie-light.glb" if n == 1 else f"eyrie-level-{n}-light.glb")  # noqa: E731
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
LIMITS = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]
KIND = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
RAISE = 1.6  # how much higher the first nest stands from level 2 on
bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info)
    ok or bad.append(name)


def load(path):
    """{node: [(points, places, normals, triangles, material, has shade)]}, z up, front -Y."""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
    up = lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)
    return doc, {node["name"]: [(up(get(p["attributes"]["POSITION"])), get(p["attributes"]["TEXCOORD_0"]), up(get(p["attributes"]["NORMAL"])), get(p["indices"]).reshape(-1, 3).astype(int),
                                 doc["materials"][p["material"]]["name"], "COLOR_0" in p["attributes"], "TANGENT" in p["attributes"]) for p in doc["meshes"][node["mesh"]]["primitives"]] for node in doc["nodes"]}


def holes(tri, step=.06):
    """Looks from above and from the game camera, four sides: (how many hit the building, points where the first face hit is a back)."""
    seen, out = 0, []
    for tilt, turn in [(90, 0)] + [(55, 45 + 90 * i) for i in range(4)]:
        e, a = np.radians(tilt), np.radians(turn)
        to = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])  # to the camera
        x = np.array([-np.sin(a), np.cos(a), 0])
        q = tri @ np.stack([x, np.cross(to, x), to], 1)
        lo, size = q[..., :2].min((0, 1)), np.ceil(np.ptp(q[..., :2].reshape(-1, 2), 0) / step).astype(int) + 1
        depth, front = np.full(size, -np.inf), np.ones(size, bool)
        for t in q:
            i0, i1 = np.ceil((t[:, :2].min(0) - lo) / step).astype(int), np.floor((t[:, :2].max(0) - lo) / step).astype(int) + 1
            (ax, ay), (bx, by) = t[1, :2] - t[0, :2], t[2, :2] - t[0, :2]
            d = ax * by - ay * bx
            if (i1 <= i0).any() or abs(d) < 1e-9:
                continue
            X, Y = np.meshgrid(*(lo[k] + step * np.arange(i0[k], i1[k]) - t[0, k] for k in (0, 1)), indexing="ij")
            u, v = (X * by - Y * bx) / d, (ax * Y - ay * X) / d
            z = np.where((u >= 0) & (v >= 0) & (u + v <= 1), t[0, 2] + u * (t[1, 2] - t[0, 2]) + v * (t[2, 2] - t[0, 2]), -np.inf)
            part = np.s_[i0[0]:i1[0], i0[1]:i1[1]]
            near = z > depth[part]
            depth[part] = np.where(near, z, depth[part])
            front[part] = np.where(near, d > 0, front[part])
        seen += np.isfinite(depth).sum()
        i, j = np.nonzero(~front)
        out.append(np.stack([lo[0] + step * i, lo[1] + step * j, depth[i, j]], 1) @ np.stack([x, np.cross(to, x), to]))
    return seen, np.concatenate(out)


SITE = ["crane", "stock", "wall", "works"]
NODES = {"light": ["wall"], **({"stage-1": SITE, "stage-2": SITE} if LEVEL == 1 else {})}
models = {k: load(FILE(LEVEL) if k == "light" else OUT / f"eyrie-{k}.glb") for k in NODES}
for k, (doc, nodes) in models.items():
    every = [p for ps in nodes.values() for p in ps]
    n = sum(len(p[3]) for p in every)
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: objects", sorted(nodes) == NODES[k], {a: sum(len(p[3]) for p in b) for a, b in nodes.items()})
    check(f"{k}: materials eyrie and team, one picture set", {m["name"] for m in doc["materials"]} == {"eyrie", "team"} and len(doc["images"]) == 3 and LIMITS["materials"] >= 2)
    check(f"{k}: shade and tangents", all(p[5] and p[6] for p in every))
    co = np.concatenate([p[0] for p in nodes["wall"]])
    low = co[co[:, 2] < 2]
    check(f"{k}: stands on the ground, on the plot of the approved sides", abs(co[:, 2].min()) < .02 and abs(low[:, 0]).max() < 5.2 and low[:, 1].min() > -3.6 and low[:, 1].max() < 3.8, (co.min(0).round(2), co.max(0).round(2)))
    uv = np.concatenate([p[1] for p in every])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    side = np.concatenate([(np.cross(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]]) * no[t].mean(1)).sum(1) for c, _, no, t, *_ in every])
    check(f"{k}: faces look the way of their normals", (side > -1e-9).mean() > .995, f"{(side > 0).mean():.4f}")
    seen, back = holes(np.concatenate([p[0][p[3]] for p in every]))
    check(f"{k}: no hole from above or from the game camera", len(back) < .001 * seen, f"{len(back)} of {seen} looks end on the back of a face {back[:3].round(2).tolist()}")
    team = np.concatenate([p[0] for p in nodes["wall"] if p[4] == "team"])
    check(f"{k}: only the stripes of the stones take the team colour", .55 < team[:, 2].min() and team[:, 2].max() < 1.35, (team.min(0).round(2), team.max(0).round(2)))


def corners(nodes):
    """Each corner with its place on the picture."""
    return np.unique(np.concatenate([np.c_[p[0], p[1]] for p in nodes["wall"]]).round(4), axis=0)


def missing(a, b, far=.0015):
    """Rows of a that b does not have."""
    out = [np.abs(b - v).max(1).min() > far for v in a]
    return a[np.array(out)]


F = corners(models["light"][1])
for k in ("stage-1", "stage-2") if LEVEL == 1 else ():  # nothing is cut: the foundation is the whole crag
    S = corners(models[k][1])
    low = F[F[:, 2] < 5.0]
    gone, faces = missing(low[:, :3], S[:, :3]), missing(low, S)
    check(f"{k}: the corners of the finished rock and stones are there", len(gone) < .002 * len(low), f"{len(gone)} of {len(low)} apart")
    check(f"{k}: at the same place of the picture", len(faces) < .015 * len(low), f"{len(faces)} belong to faces that timber or stock hides")
    new = missing(S[S[:, 2] < 5.0], F)
    check(f"{k}: and nothing else below the nest", len(new) < .03 * len(S), f"{len(new)} more, which the finished building hides")

if LEVEL > 1:  # nothing jumps when the level changes
    below, now = (np.unique(q[:, :3], axis=0) for q in (corners(load(FILE(LEVEL - 1))[1]), F))
    r = np.hypot(below[:, 0], below[:, 1] - .6)
    stones = (below[:, 2] < 1.9) & ((abs(below[:, 0]) > 3.85) | (below[:, 1] < -2.25) & (abs(below[:, 0]) > 1.6) & (abs(below[:, 0]) < 2.6)) & (r > 2.9)
    if LEVEL == 2:
        gone = missing(below[stones], now)
        check("level 2 keeps the four stones", len(gone) < .12 * stones.sum(), f"{len(gone)} of {stones.sum()} apart (loose chips and boulders are new)")
        nest = below[below[:, 2] > 6.35] + (0, 0, RAISE)
        gone = missing(nest, now, .03)
        check("level 2 keeps nest and eggs, 1.6 m higher", len(gone) < .02 * len(nest), f"{len(gone)} of {len(nest)} apart")
    else:
        gone = missing(below, now)
        covered = (gone[:, 1] > .7) & (gone[:, 2] > 2.0) | (gone[:, 0] > -.6) & (gone[:, 2] > 3.4)
        for x, z in ((-.55, 6.75), (-1.42, 5.95)):  # tufts of roots, which grow anew at level 3, as approved
            covered |= (abs(gone[:, 0] - x) < .55) & (gone[:, 2] < z + .15) & (gone[:, 2] > z - 1.1)
        check("level 3 keeps crag, stones and first nest", (~covered).sum() < .01 * len(below), f"{len(gone)} of {len(below)} gone, {(~covered).sum()} of them not behind the hood, the ledge or the second nest")
raise SystemExit(len(bad))
