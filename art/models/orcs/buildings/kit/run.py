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
    return [(p, p.at, (0, 0, 1.0 if p.phase == "wall" else .5), .018)]


work.Plan.pieces = pieces

if __name__ == "__main__":
    i = sys.argv.index("--") + 1
    what = sys.argv.pop(i)
    if what == "work":
        work.main()
    elif what == "show":
        import show
        show.main()
    else:
        import runpy
        runpy.run_path(str(HUMANS / f"{what}.py"), run_name="__main__")
