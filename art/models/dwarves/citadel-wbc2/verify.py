"""Checks of the light Citadel (T401): python3 verify.py <out dir of make_light.py> [level, 1 when left out]

Level 1 with its stages; from level 2 on also against the level below: what stays has the same corners.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT, LEVEL = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 1
FILE = lambda n: OUT / ("citadel-light.glb" if n == 1 else f"citadel-level-{n}-light.glb")  # noqa: E731
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
LIMITS = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]
KIND = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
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


SITE = ["crane", "props", "stock", "wall", "works"]
NODES = {"light": ["props", "wall"], **({"stage-1": SITE, "stage-2": SITE} if LEVEL == 1 else {})}
models = {k: load(FILE(LEVEL) if k == "light" else OUT / f"citadel-{k}.glb") for k in NODES}
for k, (doc, nodes) in models.items():
    every = [p for ps in nodes.values() for p in ps]
    n = sum(len(p[3]) for p in every)
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: objects", sorted(nodes) == NODES[k], {a: sum(len(p[3]) for p in b) for a, b in nodes.items()})
    check(f"{k}: materials citadel and team, one picture set", {m["name"] for m in doc["materials"]} == ({"citadel"} if k == "stage-1" else {"citadel", "team"}) and len(doc["images"]) == 3 and LIMITS["materials"] >= 2)
    check(f"{k}: shade and tangents", all(p[5] and p[6] for p in every))
    co = np.concatenate([p[0] for p in nodes["wall"]])
    check(f"{k}: the building stands on the ground inside its 16 x 16 m", abs(co[:, :2]).max() <= 8.0 and abs(co[:, 2].min()) < .02, (co.min(0).round(2), co.max(0).round(2)))
    uv = np.concatenate([p[1] for p in every])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    side = np.concatenate([(np.cross(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]]) * no[t].mean(1)).sum(1) for c, _, no, t, *_ in every])
    check(f"{k}: faces look the way of their normals", (side > -1e-9).mean() > .999, f"{(side > 0).mean():.4f}")
    # Low on the main body and the wings, faces near the outline must look away from the middle of their own wall.
    tri = np.concatenate([p[0][p[3]] for p in nodes["wall"]])
    c, no = tri.mean(1), np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) / 2
    out = (c[:, 0] * no[:, 0] + (c[:, 1] - 2) * no[:, 1]) / np.maximum(np.hypot(c[:, 0], c[:, 1] - 2), 1e-6)
    skin = (np.hypot(c[:, 0], c[:, 1] - 2) > 5.15 - .28 * c[:, 2]) & (c[:, 2] < 1) & (abs(c[:, 0]) < 2.8) & (c[:, 1] > 2)
    check(f"{k}: the wall looks outwards", skin.sum() > 10 and out[skin].clip(0).sum() > .97 * abs(out[skin]).sum(), f"{out[skin].clip(0).sum() / abs(out[skin]).sum():.3f} of {skin.sum()}")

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


def mine(a):
    """Outside of the main body or a wing, clear of the gate tower, whose doorway is open in the stages."""
    body = np.hypot(a[0], a[1] - 2) > 5.35 - .28 * a[2]
    wing = np.hypot(abs(a[0]) - 5.18, a[1] - 2.55) > 2.55 - .294 * a[2]
    return body and wing and not (abs(a[0]) < 1.5 and a[1] < 0)  # where they meet, the finished building hides them


for k, height in (("stage-1", 1.0), ("stage-2", 3.6)) if LEVEL == 1 else ():
    low = np.concatenate([p[0] for p in models[k][1]["wall"] if len(p[0])])
    low = low[low[:, 2] < .6]  # the red line along the ground: nothing of it may lie before the gate
    far = max(np.linalg.norm(F[F[:, 2] < .6][:, :2] - q[:2], axis=1).min() for q in low if mine(q) or q[1] < -4)
    check(f"{k}: nothing at the ground lies apart from the finished building", far < .6, f"{far:.2f} m")
    gaps = np.array([off(a, b) for p in models[k][1]["wall"] for a, b in zip(p[0], p[1]) if .25 < a[2] < height and mine(a)])
    check(f"{k}: the wall under {height} m lies on the finished one", len(gaps) > 60 and (gaps[:, 0] < .015).mean() > .97, f"{(gaps[:, 0] < .015).mean():.3f} of {len(gaps)}, at the same place of the picture {(gaps[:, 1] < .002).mean():.3f}")
    check(f"{k}: and shows the same picture", (gaps[:, 1] < .002).mean() > .95)

if LEVEL > 1:  # nothing jumps: what the level keeps has the corners it had
    below = np.unique(np.concatenate([p[0] for p in load(FILE(LEVEL - 1))[1]["wall"]]).round(4), axis=0)
    now = np.unique(F.round(4), axis=0)
    near = lambda v: np.linalg.norm(now - v, axis=1).min() < .012  # 12 mm: under a pixel in the game; most are within 1 mm  # noqa: E731
    r = np.hypot(below[:, 0], below[:, 1] - 2)
    wings = np.hypot(abs(below[:, 0]) - 5.18, below[:, 1] - 2.55) < 2.95
    gate, back = (np.hypot(below[:, 0], below[:, 1] - y) < 1.45 for y in (-2.48, 6.48))
    path = r > 5.75
    parts = {"main body": (r < 5.75) & ~wings & ~gate & ~back}
    if LEVEL == 3:  # its bridges start higher: the doorways and what stood before them are new
        turn = np.degrees(np.arctan2(abs(below[:, 0]), 2 - below[:, 1]))
        parts["main body"] &= ~((abs(turn - 38) < 20) | (abs(turn - 140) < 20)) | (below[:, 2] < 1) | (below[:, 2] > 2.8)
    if LEVEL != 3:  # level 3 makes wings and gate tower new
        parts |= {"wings": wings & (r > 5.0 - .28 * below[:, 2]) if LEVEL != 4 else np.zeros(len(r), bool), "gate": gate & (below[:, 1] < -2.48)}
    if LEVEL > 3:
        parts["corner towers"] = path & ~wings & ~gate & ~back
    for name, who in parts.items():
        if who.any():
            who &= ~((r < 3.3) & (below[:, 2] > 6.7)) & ~(gate & (below[:, 2] < 0))
            same = np.mean([near(v) for v in below[who]])
            check(f"level {LEVEL} keeps the corners of level {LEVEL - 1}: {name}", same > .9, f"{same:.3f} of {who.sum()}")
raise SystemExit(len(bad))
