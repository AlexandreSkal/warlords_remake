"""Give the pieces the places on the picture that the approved models use (T442). Plain Python, half a minute.

    python3 align_places.py <places.pickle> <dir with foundry-{light,stage-1,stage-2}.glb>

The Armory's (../armory/align_places.py), which says why. The solid of the crag comes out a hair different at every run,
so the pressed top of the crag in stage 1 is set back to the heights of the approved one and placed here face by face.
The rock that closes the crag towards the drum in stage 2 is hidden in the approved model: it borrows places of stage 1.
"""
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "armory"))
from align_places import main, triangles

path, models = Path(sys.argv[1]), Path(sys.argv[2])
data = pickle.loads(path.read_bytes())
own = lambda p: p["chart"][0] in ("crag-1", "crag side")  # noqa: E731
apart = {s: [p for p in data["stages"][s] if own(p)] for s in (1, 2)}
for s in apart:
    data["stages"][s] = [p for p in data["stages"][s] if not own(p)]
data["sheets"] = {k: v for k, v in data["sheets"].items() if k[0] not in ("crag-1", "crag side")}
path.write_bytes(pickle.dumps(data))
main(path, {stage: models / f"foundry-{name}.glb" for stage, name in ((3, "light"), (1, "stage-1"), (2, "stage-2"))})
data = pickle.loads(path.read_bytes())

co, uv = triangles(models / "foundry-stage-1.glb")
real, away = np.unique(co.reshape(-1, 3).round(5), axis=0), []
for p in apart[1]:
    for v in p["co"]:
        near = np.flatnonzero((np.hypot(real[:, 0] - v[0], real[:, 1] - v[1]) < .004) & (abs(real[:, 2] - v[2]) < .2))
        if v[2] > 1.9 + 1e-3 and len(near):
            z = real[near[abs(real[near, 2] - v[2]).argmin()], 2]
            away.append(abs(z - v[2]))
            v[2] = z
print(f"{len(away)} points of the pressed crag set back, by {max(away):.3f} m at most")
lost, known = [], []
for p in apart[1]:
    p["spot"], rows = None, []
    for f in p["faces"]:
        q = p["co"][list(f)]
        near = np.flatnonzero((co.min(1) > q.min(0) - .004).all(1) & (co.max(1) < q.max(0) + .004).all(1))
        d = np.linalg.norm(co[near][:, :, None] - q, axis=3)
        good = (d.min(2) < .004).all(1)
        row = np.full((len(f), 2), np.nan)
        for t, to in zip(near[good], d.argmin(2)[good]):
            row[to] = uv[t]
        rows.append(row)
        if np.isnan(row).any():
            lost.append((row, q.mean(0)))
        else:
            known.append((row, q.mean(0)))
    p["rows"] = rows
mids = np.array([m for _, m in known])
for row, m in lost:  # nobody sees it in the approved model: the places of the closest face
    row[:] = np.resize(known[np.linalg.norm(mids - m, axis=1).argmin()][0], row.shape)
print(len(known), "faces of it placed,", len(lost), "borrow")
for p in apart[1]:
    p["uv"] = np.concatenate(p.pop("rows"))
for p in apart[2]:
    p["uv"] = np.resize(known[-1][0], p["uv"].shape)
for s in apart:
    data["stages"][s] += apart[s]
path.write_bytes(pickle.dumps(data))
