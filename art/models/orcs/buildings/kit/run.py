"""The shared steps of the Humans' buildings (T607) with the materials and pieces of the Orcs (T667).

    blender -b --factory-startup --python-exit-code 1 -P run.py -- <work, show, film or export> <its own arguments>

work <building> <level> <out>; show <light or going-up npz> <pictures> <out> [views]; the others as their files in
`art/models/humans/buildings/` say. The hour of a piece that has one (`at`) comes from its design."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import textures  # noqa: E402,F401
import kit  # noqa: E402,F401
import designs  # noqa: E402,F401

HUMANS = HERE.parents[2] / "humans/buildings"
sys.path.insert(1, str(HUMANS))
import work  # noqa: E402

_pieces = work.Plan.pieces


def pieces(self, p):
    if getattr(p, "at", None) is None:
        return _pieces(self, p)
    if getattr(p, "rise", 0):                 # earth that is heaped up from below
        return [(p, p.at, (0, 0, -p.rise), .03)]
    return [(p, p.at, (0, 0, 1.0 if p.phase == "wall" else .5), .018)]


work.Plan.pieces = pieces
import site_orcs  # noqa: E402

_plan = work.Plan.__init__


def plan(self, b):
    _plan(self, b)
    self.leave = getattr(b, "leave", None)    # hours when the scaffold goes, for a building with pieces in its place
    self.decks = getattr(b, "decks", None)    # hours when its decks go up, one after the other
    site_orcs.GOODS = getattr(b, "goods", "hides")


work.Plan.__init__ = plan
work.scaffold, work.crane_pieces, work.stock = site_orcs.scaffold, site_orcs.crane_pieces, site_orcs.stock

_seen = work.seen


def seen(faces, tree):
    """Also the faces that only look out in a corner from under the hide above them: more places are tried on each."""
    import numpy as np
    from mathutils import Vector
    keep, mix = _seen(faces, tree), np.random.default_rng(1).dirichlet((.7, .7, .7, .7, .7, .7, .7, .7), 60)
    up = Vector((0, 0, 1))
    for i, f in enumerate(faces):
        n = f.normal()
        keep[i] = keep[i] or getattr(f, "stay", False)
        if not keep[i] and n[2] > .2 and len(f.co) <= 8:
            w = mix[:, :len(f.co)]
            spots = w / w.sum(1, keepdims=True) @ f.co + n * .008
            keep[i] = any(tree.ray_cast(Vector(q), r)[0] is None for q in spots for r in (up, Vector(n)))
    return keep


work.seen = seen
_shade = work.shade


def shade(faces, tree, reach=1.8):
    return [t * getattr(f, "tint", 1.0) for t, f in zip(_shade(faces, tree, reach), faces)]


work.shade = shade

if __name__ == "__main__":
    i = sys.argv.index("--") + 1
    what = sys.argv.pop(i)
    if what == "work":
        work.main()
    elif what == "ruin":
        import ruin
        ruin.main()
    elif what == "show":
        import show
        show.main()
    else:
        import runpy
        runpy.run_path(str(HUMANS / f"{what}.py"), run_name="__main__")
