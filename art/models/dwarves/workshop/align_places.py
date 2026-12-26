"""Give the pieces the places on the picture that the approved models use (T449). Plain Python, a few seconds.

    python3 align_places.py <places.pickle> <dir with workshop-{light,stage-1,stage-2}.glb>

The Armory's (../armory/align_places.py), which says why. Run it once on every new pickle. It also writes in `seen` which
faces of a piece the approved model has: the others are hidden there, and going_up.py leaves some of them out.
"""
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "armory"))
from align_places import main, triangles

path = Path(sys.argv[1])
models = {stage: Path(sys.argv[2]) / f"workshop-{name}.glb" for stage, name in ((3, "light"), (1, "stage-1"), (2, "stage-2"))}
main(path, models)
data = pickle.loads(path.read_bytes())
for stage, model in models.items():
    co, _ = triangles(model)
    low, high = co.min(1), co.max(1)
    for p in data["stages"][stage]:
        q = p["co"]
        near = co[(low > q.min(0) - .01).all(1) & (high < q.max(0) + .01).all(1)]
        p["seen"] = np.array([len(near) > 0 and bool((np.linalg.norm(near[:, :, None] - q[list(f)], axis=3).min(2) < .008).all(1).any()) for f in p["faces"]])
path.write_bytes(pickle.dumps(data))
