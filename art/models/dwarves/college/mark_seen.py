"""Bring places.pickle onto the approved models and write which faces of each piece they show (T498). Plain Python, a few seconds.

    python3 mark_seen.py <places.pickle> <dir with college-{light,stage-1,stage-2}.glb>

Run it once on every new pickle. Slabs, logs and ropes come out up to 4 cm different from run to run (their noise), so
every corner is moved to that of the approved model with the same place on the picture. The faces hidden there are marked (`seen`), for the day triangles have to be saved; going_up.py does not use the mark. It also checks that
the places on the picture are those of the approved models: make_light.py takes them from uv.npy here.
"""
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "armory"))
from align_places import triangles

path = Path(sys.argv[1])
data = pickle.loads(path.read_bytes())
for stage, name in ((3, "light"), (1, "stage-1"), (2, "stage-2")):
    co, uv = triangles(Path(sys.argv[2]) / f"college-{name}.glb")
    low, high = co.min(1), co.max(1)
    points, spots = co.reshape(-1, 3), uv.reshape(-1, 2)
    same = count = moved = 0
    for p in data["stages"][stage]:
        near = np.flatnonzero((abs(points - (p["co"].min(0) + p["co"].max(0)) / 2) < np.ptp(p["co"], axis=0) / 2 + .08).all(1))
        to, first = {}, 0
        for f in p["faces"]:
            for v, place in zip(f, p["uv"][first:first + len(f)]):
                some = near[np.linalg.norm(spots[near] - place, axis=1) < 2e-4]
                far = np.linalg.norm(points[some] - p["co"][v], axis=1)
                if len(some) and far.min() < (.25 if "'tube'" in str(p["chart"]) or p["mat"] in ("log", "rail", "mast") else .08):  # a log may also be rolled
                    to.setdefault(v, []).append((far.min(), points[some[far.argmin()]]))
            first += len(f)
        for v, some in to.items():
            far, point = min(some, key=lambda q: q[0])
            moved += far > .002
            p["co"][v] = point
        near = np.flatnonzero((low > p["co"].min(0) - .01).all(1) & (high < p["co"].max(0) + .01).all(1))
        p["seen"], first = np.zeros(len(p["faces"]), bool), 0
        for n, f in enumerate(p["faces"]):
            d = np.linalg.norm(co[near][:, :, None] - p["co"][list(f)], axis=3)
            some = np.flatnonzero((d.min(2) < .008).all(1)) if len(near) else []
            p["seen"][n] = len(some) > 0
            if len(some):
                count += 1
                far = np.linalg.norm(uv[near[some]] - p["uv"][first:first + len(f)][d[some].argmin(2)], axis=2).max(1)
                same += far.min() < 1e-3
            first += len(f)
    print(name, "faces seen", count, "of", sum(len(p["faces"]) for p in data["stages"][stage]), "| with the same place", round(same / count, 4), "| corners moved", moved)
    assert same / count > .97
path.write_bytes(pickle.dumps(data))
