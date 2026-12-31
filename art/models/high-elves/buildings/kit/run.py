"""The shared steps of the Humans' buildings (T607) with the materials and pieces of the High Elves (T704), as the Orcs do it (T667).

    blender -b --factory-startup --python-exit-code 1 -P run.py -- <work, show, film or export> <its own arguments>

A design may set: `at` on a piece, the hour it comes, with `way`, where from; `b.rounds`, scaffold round a tower (x, y, radius, height); `b.scaffolds`, scaffold round a box;
`b.while_working`, pieces of the work alone (piece, from, to); `b.climb` / `b.climb_rounds`, scaffold of a higher level (the second one with the height it starts from);
`b.crane` (at, hook); `b.moments`, the two stages."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import textures  # noqa: E402,F401
import kit  # noqa: E402
import designs  # noqa: E402,F401

HUMANS = HERE.parents[2] / "humans/buildings"
sys.path.insert(1, str(HUMANS))
import work  # noqa: E402

_now, _pieces, _scaffold, _crane_for, _stock = [], work.Plan.pieces, work.scaffold, work.crane_for, work.stock
_plan = work.Plan.__init__


def plan(self, b):
    _now[:] = [b]
    _plan(self, b)


def pieces(self, p):
    if getattr(p, "at", None) is None:
        return _pieces(self, p)
    return [(p, p.at, getattr(p, "way", (0, 0, .6)), .03 if hasattr(p, "way") else .018)]


def rounds(areas, plan, when, leave):
    """Scaffold round towers: rings of planks on poles, a rail, a ladder."""
    b_, b, hours, LIFT = _now[0], kit.Building("scaffold"), [], 2.4
    for area in areas:
        x, y, r, h, *z0 = area
        z0, decks = z0[0] if z0 else 0, None
        decks, n = max(1, round((h - z0) / LIFT)), max(8, round(r * 2.6))
        for k in range(decks):
            z = z0 + LIFT * (k + 1)
            t0 = max(.09, plan.wall(z - 1.6) - .03) if when is None else when[0] + (when[1] - when[0]) * k / decks
            t1 = leave[1] - (leave[1] - leave[0]) * k / decks
            first = len(b.pieces)
            for j in range(n):
                a, c = (j + .5) * math.tau / n, (j + 1.5) * math.tau / n
                away = abs((a + math.pi / 2 + math.pi) % math.tau - math.pi)
                door = not z0 and z < getattr(b_, "way_in", 0) and away < .62     # the way to the door stays free
                p, q = (kit.vec(math.cos(v), math.sin(v), 0) for v in (a, c))
                o = kit.vec(x, y, 0)
                if not door:
                    b.beam("timber", o + p * (r + 1.05) + kit.UP * (z - (1.0 if z0 and k == 0 else LIFT)), o + p * (r + 1.05) + kit.UP * (z + (1.0 if k == decks - 1 else 0)), .15)
                if z0 and k == 0:                               # it hangs on the wall below: struts
                    b.beam("timber", o + p * (r + .02) + kit.UP * (z - 1.6), o + p * (r + 1.0) + kit.UP * (z - .2), .13)
                if door or not z0 and z < getattr(b_, "way_in", 0) and abs((c + math.pi / 2 + math.pi) % math.tau - math.pi) < .62:
                    continue
                b.beam("timber", o + p * (r + .10) + kit.UP * (z - .17), o + p * (r + 1.2) + kit.UP * (z - .17), .11)
                for off in (.30, .62, .94):
                    b.beam("fresh", o + p * (r + off) + kit.UP * (z - .08 + .012 * (j % 2)), o + q * (r + off) + kit.UP * (z - .08 + .012 * (j % 2)), .30, .055, across=(p + q))
                b.beam("timber", o + p * (r + 1.05) + kit.UP * (z + .75 if k == decks - 1 else z - .75), o + q * (r + 1.05) + kit.UP * (z + .75 if k == decks - 1 else z - .75), .08)
            a = 2.2 + k * .5
            f, s = kit.vec(math.cos(a), math.sin(a), 0), kit.vec(-math.sin(a), math.cos(a), 0)
            foot, head = kit.vec(x, y, z - LIFT) + f * (r + 1.65), kit.vec(x, y, z + .3) + f * (r + 1.22)
            if not (z0 and k == 0):
                for e in (-.24, .24):
                    b.beam("fresh", foot + s * e, head + s * e, .08)
                for i in range(1, 8):
                    m = foot + (head - foot) * i / 8
                    b.beam("fresh", m - s * .24, m + s * .24, .06)
            new = b.pieces[first:]
            hours += [(p, t0 + .03 * e / len(new), t1 + .02 * (1 - e / len(new))) for e, p in enumerate(new)]
    return hours


def scaffold(areas, plan, when=None, leave=(.86, .93)):
    b = _now[0]
    r = getattr(b, "climb_rounds", ()) if when else getattr(b, "rounds", ())
    if when and not getattr(b, "climb", None) and r:
        areas = []
    return (_scaffold(areas, plan, when, leave) if areas else []) + (rounds(r, plan, when, leave) if r else [])


def crane_for(b, plan, high=None):
    own = getattr(b, "crane", None)
    return work.Crane(own["at"], own["hook"], own.get("head") or max(plan.top, 5.0) + 3.6, own.get("walls") or plan.height) if own else _crane_for(b, plan, high)


def stock(at, wall):
    return _stock(at, "marble") + list(getattr(_now[0], "while_working", ()))


work.Plan.__init__, work.Plan.pieces, work.scaffold, work.crane_for, work.stock = plan, pieces, scaffold, crane_for, stock
_seen = work.seen


def seen(faces, tree):
    """What a camera meets first stays, however little of it shows."""
    import numpy as np
    from mathutils import Vector
    keep = _seen(faces, tree)
    top = max(float(f.co[:, 2].max()) for f in faces)
    for turn in range(0, 360, 30):
        for tilt in (5, 38, 60):
            a, e = math.radians(turn + 7), math.radians(tilt)
            look = np.array((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), -math.sin(e)))
            x = np.array((-math.sin(a), math.cos(a), 0))
            y, way = np.cross(x, look), Vector(look)
            for u in np.arange(-10, 10, .13):
                for v in np.arange(-top * .62 - 3, top * .62 + 3, .13):
                    i = tree.ray_cast(Vector((0, 0, top / 2) + x * u + y * v - look * 45), way)[2]
                    if i is not None and i < len(keep):
                        keep[i] = True
    return keep


work.seen = seen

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
