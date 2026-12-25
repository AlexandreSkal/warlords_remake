"""Checks of the light Dwarf Tower and its stages (T361): python3 verify.py <out dir of make_light.py>"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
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


NODES = {"light": ["wall"], "stage-1": ["crane", "stock", "wall", "works"], "stage-2": ["crane", "stock", "wall", "works"]}
models = {k: load(OUT / f"tower-dwarf-{k}.glb") for k in NODES}
corners = {}
for k, (doc, nodes) in models.items():
    every = [p for ps in nodes.values() for p in ps]
    n = sum(len(p[3]) for p in every)
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: objects", sorted(nodes) == NODES[k], {a: sum(len(p[3]) for p in b) for a, b in nodes.items()})
    check(f"{k}: materials tower and team, one picture set", {m["name"] for m in doc["materials"]} == {"tower", "team"} and len(doc["images"]) == 3 and LIMITS["materials"] >= 2)
    check(f"{k}: shade and tangents", all(p[5] and p[6] for p in every))
    co = np.concatenate([p[0] for p in nodes["wall"]])
    check(f"{k}: the tower stands on the ground inside its 6 x 6 m", abs(co[:, :2]).max() < 3 and -.2 < co[:, 2].min() <= .02, (co.min(0).round(2), co.max(0).round(2)))
    uv = np.concatenate([p[1] for p in every])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    side = np.concatenate([(np.cross(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]]) * no[t].mean(1)).sum(1) for c, _, no, t, *_ in every])
    check(f"{k}: faces look the way of their normals", (side > -1e-9).mean() > .999, f"{(side > 0).mean():.4f}")
    # Seen from outside, the round walls must look outwards.
    c, _, no, t = [np.concatenate(q) if i != 3 else None for i, q in enumerate(zip(*[p[:4] for p in nodes["wall"]]))]
    r = np.hypot(c[:, 0], c[:, 1])
    out = (c[:, 0] * no[:, 0] + c[:, 1] * no[:, 1]) / np.maximum(r, 1e-6)
    skin = (r > 1.98) & (r < 2.14) & (c[:, 2] < .7)
    check(f"{k}: the wall looks outwards", (out[skin] > .5).mean() > .95, f"{(out[skin] > .5).mean():.3f}")
    corners[k] = {(*np.round(a, 3), *np.round(b, 4)) for p in nodes["wall"] for a, b in zip(p[0], p[1])}

spots = {q[:3] for q in corners["light"]}
for k, height in (("stage-1", -.10), ("stage-2", 4.40)):
    low = {q for q in corners[k] if q[2] < height and np.hypot(q[0], q[1]) > 1.86 - .03 * q[2]}
    same, there = len(low & corners["light"]) / len(low), len({q[:3] for q in low} & spots) / len({q[:3] for q in low})
    check(f"{k}: the wall under {max(height, 0)} m is the finished one, same points and same place on the picture", same > .94, f"{same:.3f}, points {there:.3f} of {len(low)}")
raise SystemExit(len(bad))
