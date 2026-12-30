"""Is a face of the light model seen from behind, where it is not drawn or shows its picture mirrored?

    blender -b --factory-startup --python-exit-code 1 -P check_backs.py -- <light.npz | going-up.npz@<progress>> …

Rays from above and from the sides at every place of a grid: the first face each one meets has to look towards it."""
import math
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def at_moment(file):
    """The triangles of the work at a moment: its openings must be closed while it stands half built too."""
    import json
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "humans/buildings"))
    import work
    file, p = file.split("@")
    d = dict(np.load(file))
    co, there, _ = work.position(d, work.saved_crane(json.loads(Path(file.replace("-going-up.npz", ".json")).read_text())), float(p))
    first = np.concatenate([[0], np.cumsum(d["size"])[:-1]])
    return co[np.array([(a, a + i, a + i + 1) for a, n, k in zip(first, d["size"], there) if k for i in range(1, n - 1)])].astype(float)


bad = 0
for file in sys.argv[sys.argv.index("--") + 1:]:
    t = at_moment(file) if "@" in file else np.load(file)["t"][..., :3].astype(float)
    tree = BVHTree.FromPolygons([tuple(v) for v in t.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(t) * 3, 3)])
    normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
    key = [tuple(sorted(map(tuple, q))) for q in t.round(4)]              # a frayed strand has a face on each side, at the same place
    ways = {}
    for i, q in enumerate(key):
        ways.setdefault(q, []).append(i)
    both = {i for same in ways.values() for i in same if any(normal[i] @ normal[j] < -.9 for j in same)}
    hits, rays = {}, 0
    for turn in range(0, 360, 45):
        for tilt in (4, 38, 60):
            a, e = math.radians(turn + 7), math.radians(tilt)
            look = np.array((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), -math.sin(e)))
            x = np.array((-math.sin(a), math.cos(a), 0))
            y = np.cross(x, look)
            for u in np.arange(-16, 16, .16):
                for v in np.arange(-16, 16, .16):
                    start = np.array((0, 0, 5.0)) + x * u + y * v - look * 40
                    spot, _, i, _ = tree.ray_cast(Vector(start), Vector(look))
                    if i is None:
                        continue
                    rays += 1
                    if normal[i] @ look > .02 and i not in both and not any(normal[j] @ normal[i] < -.99 for _, _, j, _ in tree.find_nearest_range(spot, 1e-4)):   # cut otherwise, the same strand
                        hits[i] = hits.get(i, 0) + 1
    n = sum(hits.values())
    bad += n > rays * .0005
    print("BACKS", file.rsplit("/", 1)[-1], n, "of", rays, "rays meet the back of a face")
    for i, k in sorted(hits.items(), key=lambda q: -q[1])[:12]:
        print("  ", k, "at", *t[i].mean(0).round(2), "normal", *normal[i].round(1))
sys.exit(1 if bad else 0)
