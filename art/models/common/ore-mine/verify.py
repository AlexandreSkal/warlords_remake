"""Checks of the light Ore Mine and its stages (T360): python3 verify.py <out dir of make_mine.py> [level-2|level-3]"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
LEVEL = next((n for n in (2, 3) if f"level-{n}" in sys.argv), 1)
FILE = f"ore-mine-level-{LEVEL}-" if LEVEL > 1 else "ore-mine-"
PLACE = (12.0, 12.0) if LEVEL > 1 else (9.8, 11.4)  # metres: 6 cells for levels 2 and 3
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
LIMITS = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]
KIND = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
K = .82  # the scale of character.py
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
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
    up = lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)
    parts = {}
    for p in doc["meshes"][0]["primitives"]:
        at = p["attributes"]
        parts[doc["materials"][p["material"]]["name"]] = up(get(at["POSITION"])), get(at["TEXCOORD_0"]), up(get(at["NORMAL"])), get(p["indices"]).reshape(-1, 3).astype(int), {"COLOR_0", "TANGENT"} <= set(at)
    return doc, parts


models = {k: load(OUT / f"{FILE}{k}.glb") for k in ("light", "stage-1", "stage-2")}
for k, (doc, parts) in models.items():
    n = sum(len(p[3]) for p in parts.values())
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: materials mine and team", sorted(parts) == ["mine", "team"] and len(parts) <= LIMITS["materials"])
    check(f"{k}: one picture set (colour, surface, normal, glow)", len(doc["images"]) == 4, len(doc["images"]))
    check(f"{k}: shade and tangents on the points", all(p[4] for p in parts.values()))
    co = np.concatenate([p[0] for p in parts.values()])
    solid = co if LEVEL > 1 or k != "light" else co[co[:, 1] > -4.6]  # only the end of the track lies outside, as approved (T335)
    size = solid.max(0) - solid.min(0)
    check(f"{k}: in the place of the approved views, on the ground", size[0] < PLACE[0] and size[1] < PLACE[1] and -.1 < co[:, 2].min() <= .02, (size.round(2), co[:, 2].min().round(3)))
    uv = np.concatenate([p[1] for p in parts.values()])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    c, _, no, tri, _ = parts["mine"]
    g = np.cross(c[tri[:, 1]] - c[tri[:, 0]], c[tri[:, 2]] - c[tri[:, 0]])
    side = (g * no[tri].mean(1)).sum(1)
    check(f"{k}: faces look the way of their normals", (side > -1e-9).mean() > .999, f"{(side > 0).mean():.4f}")
colour = {k: next(m for m in d["materials"] if m["name"] == "team")["pbrMetallicRoughness"].get("baseColorFactor") for k, (d, _) in models.items()}
check("the owner's colour is blue when finished, the same grey in both stages", colour["light"][2] > 3 * colour["light"][0] and colour["stage-1"] == colour["stage-2"] and max(colour["stage-1"][:3]) - min(colour["stage-1"][:3]) < .03, colour)
# The same place on the picture is the same corner of the same piece: it stands where it stood or clearly elsewhere.
spots = {}
for a, b in zip(*models["light"][1]["mine"][:2]):
    spots.setdefault(tuple(np.round(b, 5)), []).append(a)
for k, least in (("stage-1", 300), ("stage-2", 700)):
    a, b = models[k][1]["mine"][:2]
    wall = (abs(a[:, 0]) < 3.6 * K) & (abs(a[:, 1]) < 2.95 * K) & (a[:, 2] > .02) & ~((a[:, 1] > 2) & (abs(a[:, 0]) > .5) & (abs(a[:, 0]) < 1.3))  # not the front legs of the hoist
    gap = np.array([min(np.linalg.norm(p - q) for q in spots[tuple(np.round(t, 5))]) for p, t in zip(a[wall], b[wall]) if tuple(np.round(t, 5)) in spots])
    still, off = (gap < .001).sum(), ((gap >= .001) & (gap < .03)).sum()
    check(f"{k}: a piece of the walls is in its place or clearly moved, never a little off", off == 0 and still > least, f"{still} corners in place, {len(gap) - still - off} moved, {off} a little off")
    low = lambda m: {tuple(np.round(np.r_[p, t], 3)) for p, t in zip(*m[1]["mine"][:2]) if p[2] < .36 and abs(p[0]) < 3.7 * K and abs(p[1]) < 3.05 * K and max(abs(p[0]) / 3.6, abs(p[1]) / 3.0) > .9 * K}
    foot = low(models["light"])
    share = len(foot & low(models[k])) / len(foot)
    check(f"{k}: the lowest course stands where the finished mine has it", share > .6, f"{share:.2f}")
raise SystemExit(len(bad))
