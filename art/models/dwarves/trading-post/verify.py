"""Checks of the light Dwarf Trading Post and its stages (T480): python3 verify.py <out dir of make_light.py>"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
LIMITS = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]
KIND = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
bad, FIT, H = [], .9, .5 ** .5
KNEE = np.array((-.6, 5.7))  # numbers of character.py: the corner of the L, the wings, half the width of the walls
LONG, WALL, DOOR, WINDOWS = {"left": 9.8, "right": 11.7}, 1.95, 4.75, {"left": 7.15, "right": 7.75}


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


def wing(q):
    """{side: (metres along the ridge from the corner, metres from it towards the yard)} in the units of character.py."""
    x, y = (q[..., :2] / FIT - KNEE).T
    return {"left": ((-x - y) * H, (x - y) * H), "right": ((x - y) * H, (-x - y) * H)}


NODES = {"light": ["wall", "yard"], "stage-1": ["crane", "stock", "wall", "works", "yard"], "stage-2": ["crane", "stock", "wall", "works", "yard"]}
models = {k: load(OUT / f"trading-post-{k}.glb") for k in NODES}
for k, (doc, nodes) in models.items():
    every = [p for ps in nodes.values() for p in ps]
    n = sum(len(p[3]) for p in every)
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: objects", sorted(nodes) == NODES[k], {a: sum(len(p[3]) for p in b) for a, b in nodes.items()})
    check(f"{k}: materials trading-post and team, one picture set", {m["name"] for m in doc["materials"]} == ({"trading-post"} if k == "stage-1" else {"trading-post", "team"}) and len(doc["images"]) == 3 and LIMITS["materials"] >= 2)
    check(f"{k}: shade and tangents", all(p[5] and p[6] for p in every))
    co = np.concatenate([p[0] for p in nodes["wall"]])
    check(f"{k}: the building stands on the ground, on the plot of the approved sides", abs(co[:, 2].min()) < .02 and (abs(co[:, :2]) < (9.4, 8.6)).all(), (co.min(0).round(2), co.max(0).round(2)))
    uv = np.concatenate([p[1] for p in every])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    side = np.concatenate([(np.cross(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]]) * no[t].mean(1)).sum(1) for c, _, no, t, *_ in every])
    check(f"{k}: faces look the way of their normals", (side > -1e-9).mean() > .999, f"{(side > 0).mean():.4f}")
    # The long outer walls must look outwards.
    tri = np.concatenate([p[0][p[3]] for p in nodes["wall"]])
    c, no = tri.mean(1), np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) / 2
    for side, out in (("left", (-H, H)), ("right", (H, H))):
        along, across = wing(c)[side]
        look = no[:, :2] @ out
        skin = (abs(across + WALL + .05) < .12) & (along > 0) & (along < LONG[side] - 1) & (c[:, 2] < 3) & (abs(look) > .7 * np.linalg.norm(no, axis=1))
        check(f"{k}: the outer wall of the {side} wing looks outwards", skin.sum() > 5 and look[skin].clip(0).sum() > .97 * abs(look[skin]).sum(), f"{look[skin].clip(0).sum() / abs(look[skin]).sum():.3f} of {skin.sum()}")

# What stands in a stage is the finished building cut: below the lowest cut and outside the hollow.
finished = [p for p in models["light"][1]["wall"]]
F, FUV, T = np.concatenate([p[0] for p in finished]), np.concatenate([p[1] for p in finished]), []
n = 0
for p in finished:
    T.append(p[3] + n)
    n += len(p[0])
T = np.concatenate(T)
A, B, C = F[T[:, 0]], F[T[:, 1]], F[T[:, 2]]
N = np.cross(B - A, C - A)
N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


def off(q, uv):
    """How far a corner is from the finished surface, and from its place on the picture there."""
    d = ((q - A) * N).sum(1)
    near = np.flatnonzero(abs(d) < .02)
    foot = q - d[near, None] * N[near]
    v0, v1, v2 = B[near] - A[near], C[near] - A[near], foot - A[near]
    a, b, c = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    e, f = (v2 * v0).sum(1), (v2 * v1).sum(1)
    k = np.maximum(a * c - b * b, 1e-12)
    v, w = (c * e - b * f) / k, (a * f - b * e) / k
    ok = (v > -.02) & (w > -.02) & (v + w < 1.02)
    if not ok.any():
        return 9, 9
    t, v, w = T[near[ok]], v[ok, None], w[ok, None]
    return abs(d[near[ok]]).min(), np.linalg.norm(FUV[t[:, 0]] * (1 - v - w) + FUV[t[:, 1]] * v + FUV[t[:, 2]] * w - uv, axis=1).min()


def cut_open(q):
    """Corners that only the work shows: inside and top of the walls, and the edges of door and windows."""
    for side, (a, n) in wing(q).items():
        if -WALL + .03 < n < WALL - .03 and -WALL + .03 < a < LONG[side] - .09:
            return True
        z = q[2] / FIT
        if 1.3 < n < 2.2 and (abs(a - WINDOWS[side]) < .85 and 1.1 < z < 2.2 or side == "right" and abs(a - DOOR) < 1.3 and z < 2.6):
            return True
    return False


for k, height in (("stage-1", .70), ("stage-2", 2.15)):
    gaps = np.array([(*off(a, b), *a) for p in models[k][1]["wall"] for a, b in zip(p[0], p[1]) if .02 < a[2] < height and not cut_open(a)])
    near, same = (gaps[:, 0] < .015).mean(), (gaps[:, 1] < .002).mean()
    check(f"{k}: walls, pillars and turret under {height} m lie on the finished ones", near > .97, f"{near:.3f} of {len(gaps)}")
    check(f"{k}: and show the same place of the picture", same > .95, f"{same:.3f}")
    if "-v" in sys.argv:
        print(gaps[(gaps[:, 0] >= .015) | (gaps[:, 1] >= .002)].round(3)[:40])
raise SystemExit(len(bad))
