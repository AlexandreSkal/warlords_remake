"""Give the pieces the places on the picture that the approved models use (T394). Plain Python, a few seconds.

    python3 align_places.py <places.pickle> <dir with armory-{light,stage-1,stage-2}.glb>

`make_light.py ... places` packs the picture again, and Blender does not pack it the same way twice. The
triangles of the approved models say where each face is. Rewrites the pickle.
"""
import json
import pickle
import struct
import sys
from pathlib import Path

import numpy as np

KIND = {5126: "f4", 5125: "u4", 5123: "u2"}


def triangles(path):
    """Corners (n, 3, xyz) and places (n, 3, uv) of a model, z up."""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = doc["accessors"][i]
        v, w = doc["bufferViews"][a["bufferView"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
    co, uv = [], []
    for mesh in doc["meshes"]:
        for p in mesh["primitives"]:
            t = get(p["indices"]).reshape(-1, 3).astype(int)
            q, s = get(p["attributes"]["POSITION"]).astype(float), get(p["attributes"]["TEXCOORD_0"]).astype(float)
            co.append(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)[t])
            uv.append(np.stack([s[:, 0], 1 - s[:, 1]], 1)[t])
    return np.concatenate(co), np.concatenate(uv)


def similar(a, b):
    """The best turn, size and shift from places a to places b, without the few pairs that belong to a neighbour."""
    a, b = np.array(a) @ (1, 1j), np.array(b) @ (1, 1j)
    rng, best = np.random.default_rng(1), np.zeros(len(a), bool)
    for _ in range(200):
        i, j = rng.integers(len(a), size=2)
        if abs(a[i] - a[j]) > .003:
            m = (b[i] - b[j]) / (a[i] - a[j])
            good = abs(a * m + b[i] - a[i] * m - b) < 5e-4
            best = good if good.sum() > best.sum() else best
    m, c = np.linalg.lstsq(np.c_[a[best], np.ones(best.sum())], b[best], rcond=None)[0]
    return np.array(((m.real, m.imag), (-m.imag, m.real), (c.real, c.imag))), best.mean(), abs(a[best] * m + c - b[best]).max()


def main(path, models):
    """models: the approved model of each stage in the pickle (T413: other buildings use this too)."""
    data = pickle.loads(path.read_bytes())
    seen, drawn = {}, {}  # places by chart: of each corner of each face; pairs old and new of the surfaces drawn in metres
    for stage, model in models.items():
        co, uv = triangles(model)
        low, high = co.min(1), co.max(1)
        for p in data["stages"][stage]:
            q = p["co"]
            near = np.flatnonzero((low > q.min(0) - .012).all(1) & (high < q.max(0) + .012).all(1))
            if not len(near):
                continue
            d = np.linalg.norm(co[near][:, :, None] - q, axis=3)
            to, good = d.argmin(2), (d.min(2) < .012).all(1)
            faces = {}
            for n, f in enumerate(p["faces"]):
                for v in f:
                    faces.setdefault(v, set()).add(n)
            for t, v in zip(near[good], to[good]):
                for n in faces.get(v[0], set()) & faces.get(v[1], set()) & faces.get(v[2], set()) if len(set(v)) == 3 else ():
                    for i in range(3):
                        if p["spot"] is None:
                            seen.setdefault((p["chart"], n), {}).setdefault(int(p["faces"][n].index(v[i])), uv[t][i])
                        else:
                            old, new = drawn.setdefault(p["chart"], ([], []))
                            old.append(p["spot"][v[i]])
                            new.append(uv[t][i])
    fits = {}
    for chart, (old, new) in drawn.items():
        fits[chart], share, far = similar(old, new)
        assert share > .6 and far < 6e-4, (chart, share, far)
    put = lambda q, m: np.c_[q, np.ones(len(q))] @ m  # noqa: E731
    hidden = total = 0
    lost = sorted({p["chart"] for pieces in data["stages"].values() for p in pieces if p["spot"] is not None and p["chart"] not in fits}, key=str)
    for chart in lost:  # hidden in every approved model: one point of the most alike surface
        near = max(drawn, key=lambda c: sum(a == b for a, b in zip(str(c), str(chart))))
        fits[chart] = np.array(((0, 0), (0, 0), np.mean(drawn[near][1], 0)))
        print("borrows", chart, "from", near)
    for pieces in data["stages"].values():
        for p in pieces:
            if p["spot"] is not None:
                p["uv"], p["spot"] = put(p["uv"], fits[p["chart"]]), put(p["spot"], fits[p["chart"]])
                continue
            whole = {n: [seen[p["chart"], n][i] for i in range(len(f))] for n, f in enumerate(p["faces"]) if len(seen.get((p["chart"], n), ())) == len(f)}
            assert whole, p["chart"]
            total += len(p["faces"])
            for n, f in enumerate(p["faces"]):
                if n not in whole:  # no approved model shows this side: it borrows the spot of another one, the most alike
                    hidden += 1
                    other = min(whole, key=lambda k: (abs(len(p["faces"][k]) - len(f)), abs(k - n)))
                    whole[n] = np.resize(np.array(whole[other]), (len(f), 2))
            p["uv"] = np.concatenate([np.array(whole[n]) for n in range(len(p["faces"]))])
    data["sheets"] = {k: np.c_[s, (0, 0, 1)] @ fits[k] for k, s in data["sheets"].items()}
    path.write_bytes(pickle.dumps(data))
    print(f"{len(fits)} drawn surfaces and {total} faces placed; {hidden} faces that nobody sees borrow a spot")


if __name__ == "__main__":
    main(Path(sys.argv[1]), {stage: Path(sys.argv[2]) / f"armory-{name}.glb" for stage, name in ((3, "light"), (1, "stage-1"), (2, "stage-2"))})
