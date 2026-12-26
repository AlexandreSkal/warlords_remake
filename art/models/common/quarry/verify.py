"""Checks of the light Quarry and its stages (T363): python3 verify.py <out dir of make_mine.py> [level-2|level-3]"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
LEVEL = next((f"level-{n}-" for n in (2, 3) if f"level-{n}" in sys.argv), "")
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
LIMITS = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]
KIND = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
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
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * WIDE[a["type"]], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, WIDE[a["type"]])
    up = lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)
    parts = {}
    for p in doc["meshes"][0]["primitives"]:
        at = p["attributes"]
        parts[doc["materials"][p["material"]]["name"]] = up(get(at["POSITION"])), get(at["TEXCOORD_0"]), up(get(at["NORMAL"])), get(p["indices"]).reshape(-1, 3).astype(int), "COLOR_0" in at
    return doc, parts


models = {k: load(OUT / f"quarry-{LEVEL}{k}.glb") for k in ("light", "stage-1", "stage-2")}
base = {}
for k, (doc, parts) in models.items():
    n = sum(len(p[3]) for p in parts.values())
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: materials mine and team", sorted(parts) == ["mine", "team"] and len(parts) <= LIMITS["materials"])
    check(f"{k}: one picture set", len(doc["images"]) == 3)
    check(f"{k}: shade in the vertex colour", all(p[4] for p in parts.values()))
    co = np.concatenate([p[0] for p in parts.values()])
    size = co.max(0) - co.min(0)
    check(f"{k}: inside the ground of a mine, on the ground", max(size[:2]) <= (12 if LEVEL else 10.4) and -.01 <= co[:, 2].min() <= .02, (size.round(2), co[:, 2].min().round(3)))
    uv = np.concatenate([p[1] for p in parts.values()])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    for name, (c, _, no, tri, _) in parts.items():
        g = np.cross(c[tri[:, 1]] - c[tri[:, 0]], c[tri[:, 2]] - c[tri[:, 0]])
        good = ((g * no[tri].mean(1)).sum(1) > -1e-9).mean()
        check(f"{k}: faces of {name} look the way of their normals", good > .99, f"{good:.4f}")
colour = {k: next(m for m in d["materials"] if m["name"] == "team")["pbrMetallicRoughness"].get("baseColorFactor") for k, (d, _) in models.items()}
check("the owner's colour is blue when finished, the same grey in both stages", colour["light"][2] > 3 * colour["light"][0] and colour["stage-1"] == colour["stage-2"] and max(colour["stage-1"][:3]) - min(colour["stage-1"][:3]) < .03, colour)
# The same place on the picture is the same corner of the same piece. Boulders, skirt and the rock of the hill that
# did not change may not move in any stage; the rest is clearly moved.
spots = {}
for a, b in zip(*models["light"][1]["mine"][:2]):
    spots.setdefault(tuple(np.round(b, 5)), []).append(a)
for k in ("stage-1", "stage-2"):
    both = [(a, spots[tuple(np.round(b, 5))]) for a, b in zip(*models[k][1]["mine"][:2]) if tuple(np.round(b, 5)) in spots]
    here, gap = np.array([a for a, _ in both]), np.array([min(np.linalg.norm(a - q) for q in some) for a, some in both])
    off = ((gap >= .001) & (gap < .02)).sum()
    check(f"{k}: a piece is in its place or clearly moved, never a little off", off < .005 * len(gap), f"{(gap < .001).sum()} corners in place, {(gap >= .02).sum()} moved, {off} a little off")
    back = here[:, 1] > 1.8  # behind the cut nothing was moved
    check(f"{k}: hill, boulders and stones behind stand where the finished quarry has them", (gap[back] < .001).mean() > .95 and back.sum() > 2500, f"{(gap[back] < .001).mean():.3f} of {back.sum()}")
raise SystemExit(len(bad))
