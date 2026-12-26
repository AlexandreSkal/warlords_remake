"""Checks of the light Dwarf Workshop and its stages (T443): python3 verify.py <out dir of make_light.py>"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
LIMITS = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]
KIND = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
bad, D = [], np.array((-.5, .5))  # middle of the drum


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


NODES = {"light": ["racks", "wall"], "stage-1": ["crane", "stock", "wall", "works"], "stage-2": ["crane", "stock", "wall", "works"]}
models = {k: load(OUT / f"workshop-{k}.glb") for k in NODES}
for k, (doc, nodes) in models.items():
    every = [p for ps in nodes.values() for p in ps]
    n = sum(len(p[3]) for p in every)
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: objects", sorted(nodes) == NODES[k], {a: sum(len(p[3]) for p in b) for a, b in nodes.items()})
    check(f"{k}: materials workshop and team, one picture set", {m["name"] for m in doc["materials"]} == ({"workshop"} if k == "stage-1" else {"workshop", "team"}) and len(doc["images"]) == 3 and LIMITS["materials"] >= 2)
    check(f"{k}: shade and tangents", all(p[5] and p[6] for p in every))
    co = np.concatenate([p[0] for p in nodes["wall"]])
    check(f"{k}: the building stands on the ground, on the plot of the approved sides", abs(co[:, 2].min()) < .02 and (abs(co[:, :2] - (.0, .4)) < (5, 5)).all(), (co.min(0).round(2), co.max(0).round(2)))
    uv = np.concatenate([p[1] for p in every])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    side = np.concatenate([(np.cross(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]]) * no[t].mean(1)).sum(1) for c, _, no, t, *_ in every])
    check(f"{k}: faces look the way of their normals", (side > -1e-9).mean() > .999, f"{(side > 0).mean():.4f}")
    # The drum must look outwards where nothing stands before it.
    tri = np.concatenate([p[0][p[3]] for p in nodes["wall"]])
    c, no = tri.mean(1) - (*D, 0), np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) / 2
    r = np.hypot(c[:, 0], c[:, 1])
    out = (c[:, 0] * no[:, 0] + c[:, 1] * no[:, 1]) / r.clip(1e-6)
    a = np.degrees(np.arctan2(c[:, 0], -c[:, 1]))
    skin = (r > 2.8) & (r < 3.1) & ((abs(a) < 15) | (abs(a) > 170)) & (c[:, 2] > 1.1) & (c[:, 2] < 3.9)
    check(f"{k}: the drum looks outwards", skin.sum() > 10 and out[skin].clip(0).sum() > .97 * abs(out[skin]).sum(), f"{out[skin].clip(0).sum() / abs(out[skin]).sum():.3f} of {skin.sum()}")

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


def cut_open(a):
    """Corners that only the work shows: inside and top of the drum, the window edge, what the porch and door frame cover, and the inside of the chimneys."""
    r, turn = np.hypot(*(a[:2] - D)), np.degrees(np.arctan2(a[0] - D[0], D[1] - a[1]))
    return r < 2.8 or abs(turn + 45) < 28 and r < 3.12 and 1.5 < a[2] < 3.2 or abs(turn - 45) < 29 and r < 3.42 or any(np.hypot(*(a[:2] - D - 3.5 * np.array((np.sin(t), -np.cos(t))))) < .77 for t in np.radians((225, 118)))


for k, height in (("stage-1", 1.45), ("stage-2", 4.10)):
    gaps = np.array([off(a, b) for p in models[k][1]["wall"] for a, b in zip(p[0], p[1]) if .02 < a[2] < height and not cut_open(a)])
    near, same = (gaps[:, 0] < .015).mean(), (gaps[:, 1] < .002).mean()
    check(f"{k}: drum, rolls, ramp and chimneys under {height} m lie on the finished ones", near > .97, f"{near:.3f} of {len(gaps)}")
    check(f"{k}: and show the same place of the picture", same > .95, f"{same:.3f}")
raise SystemExit(len(bad))
