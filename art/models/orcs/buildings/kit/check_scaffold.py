"""Does the scaffold of an Orc building go through the posts, walls or roof that stand at the same time? Do poles come up through the hides?

    blender -b --factory-startup --python-exit-code 1 -P check_scaffold.py -- <building> [level …]"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run  # noqa: E402,F401  the pieces and hours of the Orcs in work.py
import designs  # noqa: E402
import work  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402


def tree(pieces):
    """Of pieces: their faces, and the piece of each face."""
    co, faces, of = [], [], []
    for i, p in enumerate(pieces):
        for f in p.faces:
            faces.append(range(len(co), len(co) + len(f.co)))
            co += [tuple(v) for v in f.co]
            of.append(i)
    return BVHTree.FromPolygons(co, faces), of


bad = 0
which, *levels = sys.argv[sys.argv.index("--") + 1:]
for level in map(int, levels or (1, 2, 3, 4, 5)):
    b = designs.make(which, level)
    plan = work.Plan(b)
    works = work.scaffold(b.scaffolds if level == 1 else b.climb, plan, *(() if level == 1 else ((.03, .10), (.92, .97))))
    site, gone = [p for p, _, _ in works], [e for _, _, e in works]
    # boulders and the earth may touch the feet of its poles
    for name, pieces in ((level, b.pieces), (level - 1, designs.make(which, level - 1).pieces if level > 1 else [])):
        hard = [p for p in pieces if p.mat not in ("stone", "mound", "earth")]
        if level == 1 and getattr(b, "leave", None):        # what comes when the scaffold is gone
            hard = [p for p in hard if (getattr(p, "at", None) or 0) < b.leave[1] + .02]
        if not hard:
            continue
        (a, of_a), (c, of_c) = tree(site), tree(hard)
        comes = [min(q[1] for q in plan.pieces(p)) if level == 1 else -1 for p in hard]     # what comes when the scaffold is gone cannot touch it
        hits = sorted({(site[of_a[i]].mat, hard[of_c[j]].mat, hard[of_c[j]].phase, *hard[of_c[j]].middle().round(1), *site[of_a[i]].middle().round(1)) for i, j in a.overlap(c) if comes[of_c[j]] < gone[of_a[i]]})
        bad += len(hits)
        print("SCAFFOLD of level", level, "against the pieces of level", name, len(hits), "touch")
        for h in hits[:14]:
            print("  ", *map(str, h))
    hides, _ = tree([p for p in b.pieces if p.mat == "hide" and p.phase == "roof"])
    out = 0
    for p in b.pieces:
        q = np.concatenate([f.co for f in p.faces])
        if p.mat not in ("log", "pole", "darklog", "wornlog") or p.phase not in ("wall", "frame") or np.ptp(q[:, 2]) > 4 and np.ptp(q[:, :2], 0).max() < 1.6:
            continue                                        # posts may stand out
        for f in p.faces:
            for v in (a + (b - a) * t for a, b in zip(f.co, np.roll(f.co, -1, 0)) for t in np.arange(0, 1, .1)):
                down = hides.ray_cast(Vector(v + (0, 0, .001)), Vector((0, 0, -1)), 1.2)[0]
                up = hides.ray_cast(Vector(v), Vector((0, 0, 1)))[0]
                out += down is not None and up is None
    bad += out
    print("ROOF of level", level, out, "places of poles lie above the hides")
sys.exit(1 if bad else 0)
