"""Checks of the light Gold Mine and its stages (T347): python3 verify.py <out dir of make_mine.py>"""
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
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
    parts = {}
    for p in doc["meshes"][0]["primitives"]:
        at = p["attributes"]
        co = get(at["POSITION"])
        tri = get(p["indices"]).reshape(-1, 3).astype(int)
        parts[doc["materials"][p["material"]]["name"]] = np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1), get(at["TEXCOORD_0"]), (lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1))(get(at["NORMAL"])), tri, "COLOR_0" in at
    return doc, parts


models = {k: load(OUT / f"gold-mine-{k}.glb") for k in ("light", "stage-1", "stage-2")}
points = {}
for k, (doc, parts) in models.items():
    n = sum(len(p[3]) for p in parts.values())
    check(f"{k}: within {LIMITS['triangles']} triangles", n <= LIMITS["triangles"], n)
    check(f"{k}: materials mine and team", sorted(parts) == ["mine", "team"] and len(parts) <= LIMITS["materials"], len(doc["images"]))
    check(f"{k}: one picture set", len(doc["images"]) == 3)
    check(f"{k}: shade in the vertex colour", all(p[4] for p in parts.values()))
    co = np.concatenate([p[0] for p in parts.values()])
    size = co.max(0) - co.min(0)
    check(f"{k}: inside its five cells, on the ground", max(size[:2]) <= 10.6 and -.2 < co[:, 2].min() <= .02, (size.round(2), co[:, 2].min().round(3)))
    uv = np.concatenate([p[1] for p in parts.values()])
    check(f"{k}: places on the picture", np.isfinite(uv).all() and uv.min() >= -1e-4 and uv.max() <= 1.0001)
    c, uv0, no, tri, _ = parts["mine"]
    g = np.cross(c[tri[:, 1]] - c[tri[:, 0]], c[tri[:, 2]] - c[tri[:, 0]])
    side = (g * no[tri].mean(1)).sum(1)
    check(f"{k}: faces look the way of their normals", (side > -1e-9).mean() > .999, f"{(side > 0).mean():.4f}")
    points[k] = {tuple(np.round(np.r_[a, b], 3)) for a, b in zip(c, uv0)}
    tower = (abs(c[:, :2]).max(1) < 2.3) & (c[:, 2] > .67) & (c[:, 2] < 4.1)
    points[k + " tower"] = {tuple(np.round(np.r_[a, b], 3)) for a, b in zip(c[tower], uv0[tower])}
    # Stone feet: under 0.67 m, round the four corners.
    corner = abs(abs(c[:, :2]) - 2.02 * 1.03).max(1) < .5
    points[k + " feet"] = {tuple(np.round(np.r_[a, b], 3)) for a, b in zip(c[corner & (c[:, 2] < .67)], uv0[corner & (c[:, 2] < .67)])}
colour = {k: next(m for m in d["materials"] if m["name"] == "team")["pbrMetallicRoughness"].get("baseColorFactor") for k, (d, _) in models.items()}
check("the owner's colour is blue when finished, the same grey in both stages", colour["light"][2] > 3 * colour["light"][0] and colour["stage-1"] == colour["stage-2"] and max(colour["stage-1"][:3]) - min(colour["stage-1"][:3]) < .03, colour)
whole = np.array(sorted(points["light tower"]))
moved = [p for p in points["stage-2 tower"] - points["light tower"]]
near = sum(np.abs(whole - p).max(1).min() < .03 for p in moved)
check("stage-2: a piece of the tower is in its place or clearly moved, never a little off", near == 0 and len(points["stage-2 tower"]) - len(moved) > 1200, f"{len(points['stage-2 tower']) - len(moved)} points in place, {len(moved)} moved, {near} a little off")
for k in ("stage-1", "stage-2"):
    feet = points["light feet"]
    check(f"{k}: stone feet where the finished mine has them", len(feet & points[k + " feet"]) / len(feet) > .8, f"{len(feet & points[k + ' feet']) / len(feet):.2f}")
raise SystemExit(len(bad))
