"""Every piece of the Dwarf Trading Post and its building site, detailed and light (T480).

`load()` runs the solid of the approved views (art/concepts/dwarves/trading-post/stages/stages.py) once, takes it down
to each stage as that script does, and makes a light twin of every shape. Works as the Armory (../armory/pieces.py),
whose timber, ropes, heaps and skull are used here. New here: flat walls that any stage cuts from one surface, and
roofs of shingles as one smooth sheet.
A Piece has a group (wall, yard, works, crane, stock) and a chart, its place on the picture. The solid is made in the
units of character.py and is FIT times as large in the end, and so are the twins. Metres, front -Y, up +Z, ground 0.
"""
import bisect
import importlib.util
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


armory = module("armory_pieces", HERE.parent / "armory/pieces.py")
Piece, ROOT, UPWARD, alive, put_away, Grid = armory.Piece, armory.ROOT, armory.UPWARD, armory.alive, armory.put_away, armory.Grid
UP = Vector((0, 0, 1))
CONCEPT = ROOT / "art/concepts/dwarves/trading-post"
TEAM = ("paint", "flag")  # blue as approved: the game dyes it
# A baked picture of these comes out lighter than the approved sides: measured on their front.
CLAYS = {"house": (.76, .74, .72), "pillar": (.53, .52, .50), "gable": (.64, .63, .62), "shingle": (.92, .90, .86), "old shingle": (.88, .86, .84)}
SILL, SPRING, TOP = 1.26, 1.35, 3.62  # rows of a wall: sill and side of the windows, its hidden upper edge
HIGH = 2.4  # above it stage 2 has a picture of its own: without eaves there are no dark streaks yet
ROWS = (0, .35, SILL, SPRING, HIGH, TOP)
STEPS = (-1, -.92, -.7, -.38, 0, .38, .7, .92, 1)  # columns that draw an arch
# name of a turned shape: columns, rows of its profile, soft
TURNED = {"pillar": (14, [0, 40, 100, 165, 219], True), "foot": (16, [0, 14, 28, 40, 42], False), "wall": (16, [0, 40, 80], False), "cask": (12, [0, 10, 24, 42, 58, 72, 82, 90], False),
          "jar": (10, [0, 12, 24, 31, 42], False), "post": (8, [0, 12, 30, 33], False), "hub": (8, [0, 1, 3], False), "top": (16, [0, 1, 4], False)}


def corners(p):
    """The faces of a piece as it stands: a mirrored one is wound the other way."""
    return [tuple(reversed(f)) for f in p.faces] if p.matrix_world.determinant() < 0 else p.faces


def points(o):
    return [v.co.copy() for v in o.data.vertices]


def look_out(o):
    kind = o.name.split(".")[0]
    if kind in ("roof", "outer-roof", "dome"):  # all shingles are wound the same way; guessing it for each fails for some
        middle = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) - UP * (0 if kind == "dome" else 50)
        if sum(p.normal.dot(p.center - middle) * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
    elif kind == "edge":  # both faces of a gable board
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(o.data)
        b.free()
    elif kind == "reveal":  # its edge looks into the opening
        middle = sum((p.center * p.area for p in o.data.polygons), Vector()) / sum(p.area for p in o.data.polygons)
        if sum(p.normal.dot(middle - p.center) * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
    else:
        armory.look_out(o)


class Surface:
    """The light outside of a wall: every stage takes its corners from here."""

    def __init__(self, co, nx, nz, length, xs):
        self.co, self.nx, self.nz, self.length, self.xs = co, nx, nz, length, sorted(xs)
        self.p = [[self.mean(round(x / length * nx), round(z / TOP * nz)) for z in ROWS] for x in self.xs]

    def mean(self, i, j):
        a, b = min(5, i, self.nx - i), min(8, j, self.nz - j)
        some = [self.co[(j + v) * (self.nx + 1) + i + u] for u in range(-a, a + 1) for v in range(-b, b + 1, 2 if b % 2 == 0 else 1)]
        return sum(some, Vector()) / len(some)

    def at(self, x, z):
        c = min(len(self.xs) - 2, max(0, bisect.bisect_right(self.xs, x) - 1))
        r = min(len(ROWS) - 2, max(0, bisect.bisect_right(ROWS, z) - 1))
        u, v = (x - self.xs[c]) / (self.xs[c + 1] - self.xs[c]), (z - ROWS[r]) / (ROWS[r + 1] - ROWS[r])
        return self.p[c][r].lerp(self.p[c + 1][r], u).lerp(self.p[c][r + 1].lerp(self.p[c + 1][r + 1], u), v)


class Maker(armory.Maker):
    MESHES = {"edge": "edge", "flag": "flag", "cloth": "cloth", "floor": "floor", "fresh": "layer"}

    def __init__(self, ST):
        self.ST, self.A, self.C, self.S, self.Y, self.T = ST, ST.A, ST.C, ST.S, ST.Y, ST.T
        self.site, self.depth, self.made, self.out, self.count, self.stage = vars(self.S), 0, [], [], {}, 3
        self.tall, self.closed, self.walls, self.waiting, self.group = [], {}, [], [], []
        real, cut = self.Y.mesh, self.C.cut

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth and name in self.MESHES:
                getattr(self, self.MESHES[name])(o, mat)
            return o

        def closed(o, gone):  # remember a wall without its openings
            self.closed[o.name] = points(o)
            cut(o, gone)
        self.Y.mesh = self.T.mesh = mesh
        self.C.cut = closed
        for name in ("turned", "brick", "plate", "rivets", "skull"):
            self.wrap(vars(self.Y), name)
        for name in ("clay_wall", "tube", "shingles", "sweep", "cushion"):
            self.wrap(vars(self.C), name)
        self.wrap(vars(self.C.F), "round_bar")
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        for m in (self.A, ST):  # they keep names of their own for these two
            m.bar, m.pole = self.S.bar, self.S.pole
        wall = self.C.clay_wall

        def known(*a, **k):
            if a[0] != "wall":
                return wall(*a, **k)
            before = random.getstate()
            self.walls.append((self.T.PART, before, a, k))
            if not self.T.PART.startswith("gable"):
                return wall(*a, **k)
            # The finished gable ends behind its arch, lower than in stage 2: its picture needs the taller one.
            self.depth = 1
            o = wall(*a, **k)
            after, self.depth = random.getstate(), 0
            random.setstate(before)
            tall = wall(*a[:5], lambda x: TOP, *a[6:], **k)
            random.setstate(after)
            for c in list(tall.users_collection):
                c.objects.unlink(tall)
            self.tall.append(tall)
            return o
        self.C.clay_wall = known

    @staticmethod
    def quads(cols, rows, gone=()):
        return [(c * rows + r, (c + 1) * rows + r, (c + 1) * rows + r + 1, c * rows + r + 1) for c in range(cols - 1) for r in range(rows - 1) if (c, r) not in gone]

    # ------------------------------------------------------------ walls
    def openings(self, part, stage):
        """[(middle, half, height of its top at x, first row)] of the holes, in metres along the wall."""
        kind, side = part.rsplit("-", 1)
        out = []
        if kind == "yard-wall" and stage > 1:
            a = self.C.WINDOWS[side] - 1.90
            out.append((a, .66, lambda x: 1.35 + math.sqrt(max(0, .66 ** 2 - (x - a) ** 2)), 2))
            if side == "right" and stage == 2:
                d, (w, spring, rise) = self.C.DOOR - 1.90, self.ST.ARCH
                out.append((d, w, lambda x: max(SPRING, spring + rise * math.sqrt(max(0, 1 - ((x - d) / w) ** 2))), 0))
        return out

    def pattern(self, xs, holes, low):
        """Heights of each column, and the faces that are no wall. low(x): top of the wall there."""
        cols, gone = [], set()
        for x in xs:
            z = list(ROWS)
            for mid, half, top, _ in holes:
                if abs(x - mid) < half + 1e-4:
                    z[3] = top(x)
            cols.append([min(v, low(x)) for v in z[:-1]] + [low(x)])
        for c, (a, b) in enumerate(zip(xs, xs[1:])):
            for mid, half, _, first in holes:
                if abs((a + b) / 2 - mid) < half:
                    gone |= {(c, r) for r in range(first, 3)}
        return cols, gone

    def twin_clay_wall(self, name, mat, at, out, length, top, step, **_):
        o, part = self.made[0], self.T.PART
        o["out"] = out
        co, nx, nz = self.closed.get(o.name) or points(o), max(2, round(length / step)), 110
        if name == "arch":
            pick, rows = [round(nx * i / 10) for i in range(11)], (0, 55, 110)
            verts = [co[j * (nx + 1) + i] for i in pick for j in rows]
            p = self.add(("arch", part), mat, verts, self.quads(11, 3), flat=[(length * i / nx, top(length * i / nx) * j / nz) for i in pick for j in rows], away=lambda c: out)
            p.scale = .8
            return
        holes = self.openings(part, 3)
        xs = {length * i / 8 for i in range(9)}
        for mid, half, *_ in holes:
            xs = {x for x in xs if abs(x - mid) > half + .15} | {mid + half * k for k in STEPS}
        surface = Surface(co, nx, nz, length, xs)
        cols, gone = self.pattern(surface.xs, holes, lambda x: TOP)
        verts = [surface.at(x, z) for x, zs in zip(surface.xs, cols) for z in zs]
        p = self.add(("wall", part), mat, verts, self.quads(len(cols), len(ROWS), gone), flat=[(x, z) for x, zs in zip(surface.xs, cols) for z in zs], away=lambda c: out)
        p.surface = surface

    def under_work(self, part, state, a, k):
        """open_wall() of stages.py, and its twin: the finished surface up to the worn top, that top and the inside."""
        self.T.PART = part
        random.setstate(state)
        self.depth, self.made = 1, []
        o = self.ST.open_wall(*a, **k)
        self.depth = 0
        kind, side = part.rsplit("-", 1)
        name, mat, at, out, length = a[:5]
        inside, reveals = next(q for q in self.made if q.name.startswith("inside")), [q for q in self.made if q.name.startswith("reveal")]
        o["out"], inside["out"] = out, UP * .3 - out
        inside.data.materials[0] = self.calm
        source = next(p for p in self.finished if p.chart == ("wall", part))
        surface, nx = source.surface, max(2, round(length / .030))
        n, wall, back = nx + 1, self.closed.get(o.name) or points(o), self.closed.get(inside.name) or points(inside)
        edge = [v.z for v in wall[-n:]]
        holes = self.openings(part, self.stage)
        xs = set(surface.xs)
        for mid, half, *_ in holes[1:]:
            xs = {x for x in xs if abs(x - mid) > half + .1} | {mid + half * q for q in STEPS}
        steps = [i for i in range(nx) if abs(edge[i + 1] - edge[i]) > .08]
        for i in steps:
            xs = {x for x in xs if abs(x / length * nx - i) > 3} | {length * i / nx, length * (i + 1) / nx}
        xs = sorted(xs)
        index = [min(nx, max(0, round(x / length * nx))) for x in xs]
        high = dict(zip(xs, (edge[i] for i in index)))
        cols, gone = self.pattern(xs, holes, high.get)
        co, flat = [surface.at(x, z) for x, zs in zip(xs, cols) for z in zs], [(x, z) for x, zs in zip(xs, cols) for z in zs]
        upper = {(c, 4) for c in range(len(xs))} if self.stage == 2 else set()
        p = self.add(("wall", part), mat, co, self.quads(len(xs), len(ROWS), gone | upper), [o], flat, away=lambda c: out)
        if upper:
            two = [k * len(ROWS) + r for k in range(len(xs)) for r in (4, 5)]
            self.add(("upper wall", part), mat, [co[i] for i in two], self.quads(len(xs), 2), [o], [flat[i] for i in two], away=lambda c: out).scale = .8
        p.part = part
        run = [0.0]
        for x, y in zip(xs, xs[1:]):
            run.append(run[-1] + math.hypot(y - x, high[y] - high[x]))
        verts, flat = [], []
        for x, i, r in zip(xs, index, run):
            verts += [surface.at(x, high[x]), back[5 * n + i], back[11 * n + i]]
            flat += [(r, 0), (r, .27), (r, .54)]
        self.add((f"top-{self.stage}", part), mat, verts, self.quads(len(xs), 3), [inside], flat, away=UPWARD)
        verts, flat = [], []
        for x, i, zs in zip(xs, index, cols):
            for z in zs:
                j = (1 - z / edge[i]) * 60 + 11
                q = min(70, int(j))
                verts.append(back[q * n + i].lerp(back[(q + 1) * n + i], j - q))
                flat.append((-x, z))
        self.add((f"inside-{self.stage}", part), mat, verts, self.quads(len(xs), len(ROWS), gone), [inside], flat, away=lambda c: -out).scale = .5
        for q in reveals:
            self.reveal(q, mat)

    def reveal(self, o, mat):
        """The worn edge of an opening, from the outside of the wall to its inside."""
        co, m = points(o), 16
        n = len(co) // m
        closed, count = n == 75, 18
        pick = sorted({round(i * (n if closed else n - 1) / count) for i in range(count if closed else count + 1)})
        rows = (0, 2, 4, 12, 15)
        verts, middle = [co[i * m + j] for i in pick for j in rows], sum(co, Vector()) / len(co)
        faces = self.quads(len(pick), len(rows))
        if closed:
            w, k = len(rows), len(pick) - 1
            faces += [(k * w + j, j, j + 1, k * w + j + 1) for j in range(w - 1)]
        self.add(("reveal", self.T.PART, n), mat, verts, faces, [o], away=lambda c: middle - c)

    # ------------------------------------------------------------ roofs
    def twin_sweep(self, name, mat, side, outline, end):
        C, self.under = self.C, self.made[0]
        ns = [C.OVER * i / 4 for i in range(-4, 5)]
        verts = [C.wing(side, a, n, C.slope(n) - .15) for n in ns for a in (n, end)]
        self.add(("boards", side), mat, verts, self.quads(9, 2), away=lambda c: -UP).scale = .35
        for s in (-1, 1):
            n = s * C.OVER
            verts = [C.wing(side, a, n, C.slope(n) - d) for a in (n, end) for d in (0, .15)]
            self.add(("board edge", side, s), mat, verts, [(0, 2, 3, 1)], away=lambda c, s=s: C.INNER[side] * s).scale = .5

    def twin_shingles(self, name, mat, pieces):
        """One smooth sheet: the round ends are on the picture. A step for each row would draw a straight line there."""
        o, C = self.made[0], self.C
        h = .088
        verts, flat, cols = [], [], 0
        if name == "dome":
            c = C.wing("left", 3.8, 2.4) + 3.75 * UP
            r, seg, s = 1.12, 20, .10
            k = .5 * (1 + 1 / math.cos(math.pi / seg))
            verts, flat = [c + UP * (r + .085)], [(0, 0)]
            rows = [s]
            for long in (.13, .16, .20, .24, .27, .30, .32, .33, .33):
                rows.append(rows[-1] + long)
            for t in rows:
                for i in range(seg):
                    a = math.tau * i / seg
                    d = self.T.around(a, math.sin(t / r), math.cos(t / r))
                    verts.append(c + Vector((d.x * k, d.y * k, d.z)) * (r + .85 * h))
                    flat.append((t * math.sin(a), -t * math.cos(a)))
            ring = lambda j, i: 1 + j * seg + i % seg  # noqa: E731
            faces = [(0, ring(0, i), ring(0, i + 1)) for i in range(seg)] + [(ring(j, i), ring(j + 1, i), ring(j + 1, i + 1), ring(j, i + 1)) for j in range(len(rows) - 1) for i in range(seg)]
            self.dome_piece = self.add("dome", mat, verts, faces, [o, *self.waiting], flat, away=lambda q: q - c)
            self.dome_piece.scale = .8
            return
        side, s, rows, count = self.T.PART.rsplit("-", 1)[1], -1 if name == "outer-roof" else 1, 14, 8
        o["out"] = UP
        end, long = C.LONG[side] + .45, (C.RUN[-1] + .03) / 14
        for i in range(count + 1):
            for row in range(rows + 1):
                n, z, up = C.on_roof(long * row)
                n, z = s * (n + up.x * h), z + up.y * h
                a = n + (end - n) * i / count
                verts.append(C.wing(side, a, n, z))
                flat.append((a * s, -row * long))
        p = self.add(("roof", name, side), mat, verts, self.quads(count + 1, rows + 1), [o, self.under], flat, away=UPWARD)
        p.scale = .75 if s < 0 else .95

    def edge(self, o, mat):
        """The dark board along the arch of a gable."""
        co, k, pick = points(o), 162, range(0, 81, 10)
        verts = [co[q * k + j] for i in pick for q, j in ((0, i), (1, i), (1, k - 1 - i), (0, k - 1 - i))]
        n = len(pick)
        faces = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)] + [(0, 1, 2, 3), tuple(4 * n - 4 + j for j in (3, 2, 1, 0))]
        self.add(("edge", self.T.PART), mat, verts, faces, [o]).scale = .7

    # ------------------------------------------------------------ round things
    def twin_turned(self, name, profile, mat, m, seg, **_):
        o = self.made[0]
        if name in ("ball", "cap"):  # under the shingles, and the last one on top of them
            (self.waiting if name == "ball" else self.dome_piece.high).append(o)
            return
        count, rows, soft = TURNED[name]
        g = Grid(o, profile, seg, m, soft)
        if name == "pillar":
            g.rows = 220  # its flat top is a piece of its own
        part = self.T.PART
        key = part.replace("-left", "").replace("-right", "") if name == "pillar" else self.sample(name, n=2)[1] if name in ("cask", "jar", "post", "hub") else f"{part}-{self.stage}"
        cols = [round(i * seg / count) for i in range(count + 1)]
        p = self.sheet((name, key), mat, g, cols, [[(float(j), None) for j in rows] for _ in cols], .5 * (1 + 1 / math.cos(math.pi / count)))
        if name == "top":  # nearly level: seen from above
            p.flat = [(v.x, v.y) for v in p.verts]
            p.faces = armory.tower_pieces.outward(p.verts, p.faces, UPWARD)
        if name == "pillar":
            r = [p.verts[i * len(rows) + len(rows) - 1] for i in range(count)]
            top = max(v.z for v in r)
            self.add(("pillar top", key), mat, [Vector((v.x, v.y, top + .02)) for v in r], [tuple(range(count))], [o], away=UPWARD)
            for i in range(count + 1):  # up to that top
                p.verts[i * len(rows) + len(rows) - 1].z = top + .02

    def path(self, chart, mat, pts, radii, seg, caps=True, closed=False, high=None):
        """A tube along points; seg 0: only a ridge, for thin rope wound round something."""
        n, x, verts = len(pts), None, []
        middle = sum(pts, Vector()) / n
        for i, p in enumerate(pts):
            a, b = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(0, i - 1)], pts[min(n - 1, i + 1)])
            d = (b - a).normalized()
            if not seg:
                out = p - middle
                out = (out - d * out.dot(d)).normalized()
                w = d.cross(out)
                verts += [p + w * radii[i] * 1.1, p + out * radii[i] * 1.25, p - w * radii[i] * 1.1]
                continue
            x = (x - d * x.dot(d)).normalized() if x else d.orthogonal().normalized()
            y, k = d.cross(x), .5 * (1 + 1 / math.cos(math.pi / seg))
            verts += [p + (x * math.cos(math.tau * q / seg) + y * math.sin(math.tau * q / seg)) * radii[i] * k for q in range(seg)]
        w, runs = seg or 3, n if closed else n - 1
        faces = [(i * w + q, i * w + (q + 1) % w, (i + 1) % n * w + (q + 1) % w, (i + 1) % n * w + q) for i in range(runs) for q in range(seg or 2)]
        if caps and not closed:
            faces += [tuple(range(w)), tuple((n - 1) * w + q for q in range(w))]
        return self.add(chart, mat, verts, faces, high, away=(lambda c: c - middle) if not seg else None)

    def twin_tube(self, mat, pts, radii, seg, rings):
        long, r = (pts[-1] - pts[0]).length, max(radii)
        if mat == "ivory":
            rows, sides = 10, 10
        elif len(pts) == 51:  # the crooked pole in the valley
            rows, sides = 10, 7
        else:
            rows, sides = 4 if mat == "rail" else 3 if long > 4 else 2, 8 if r > .12 else 6 if r > .065 else 5 if r > .035 else 4
        pick = [round(i * (len(pts) - 1) / (rows - 1)) for i in range(rows)]
        if len(pts) == 51:  # it starts with a sharp bend
            pick[1:1] = [1, 2]
        chart = (mat, self.T.PART) if rows > 4 or long > 4 else self.sample("tube", mat, sides, *armory.size(r, r, long), n=2)
        self.path(chart, mat, [pts[i] for i in pick], [radii[i] for i in pick], sides).scale = .6 if mat == "log" else 1

    def twin_round_bar(self, mat, pts, r, closed, **_):
        n = 8
        pick = [pts[round(i * len(pts) / n) % len(pts)] for i in range(n)]
        self.path(self.sample("wound", mat, n=2), mat, pick, [r] * n, 3 if mat == "iron" else 0, closed=closed)

    def twin_cushion(self, mat, **_):
        co, rows, cols = points(self.made[0]), (3, 10, 22, 28), (3, 12, 19, 28, 35, 44, 51, 60)
        n = len(cols)
        verts = [co[j * 64 + i] for j in rows for i in cols]
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(3 * n + i for i in range(n)), tuple(reversed(range(n)))]
        self.add(self.sample("cushion", n=4), mat, verts, faces)

    # ------------------------------------------------------------ cloth, floor
    def sheet_of(self, o, chart, mat, wide, rows, cols, out, both=False):
        co = points(o)
        o["out"] = out
        verts = [co[j * wide + i] for i in cols for j in rows]
        run = [(co[i], co[j * wide]) for i in cols for j in rows]
        flat = [((a - co[0]).length, -(b - co[0]).length) for a, b in run]
        faces = self.quads(len(cols), len(rows))
        self.add(chart, mat, verts, faces, [o], flat, away=lambda c: out)
        if both:
            self.add(chart, mat, [v - out * .02 for v in verts], faces, [o], flat, away=lambda c: -out)

    def flag(self, o, mat):
        self.sheet_of(o, "flag", mat, 111, (0, 45, 90, 120), range(0, 111, 5), Vector((0, -1, 0)), True)

    def cloth(self, o, mat):
        pick = (0, 15, 30, 39, 45, 51, 60, 75, 90)
        self.sheet_of(o, "cloth", mat, 91, pick, pick, UP, True)
        n = len(pick)
        for p in self.out[-2:]:  # split towards its four corners, where the ridges run
            p.faces = [t for a, b, c, d in p.faces for t in (((a, b, c), (a, c, d)) if ((a // n + b // n) % 100 < n - 1) == (min(a % n, b % n, c % n, d % n) < n // 2) else ((a, b, d), (b, c, d)))]

    def floor(self, o, mat):
        self.sheet_of(o, ("floor", len([p for p in self.out if p.mat == mat]) % 2), mat, 91, (0, 15, 30), (0, 30, 60, 90), UP)
        self.out[-1].scale = .5

    def layer(self, o, mat):  # clay under the rammer
        self.sheet_of(o, self.sample("fresh"), mat, 11, (0, 10, 20, 30, 40), (0, 5, 10), UP)

    # ------------------------------------------------------------ boards and blocks
    def twin_plate(self, mat, outline, thick, m, **_):
        o = self.made[0]
        if mat == "leaf":  # ten planks: one board
            self.group = [q for q in self.group if q[0] == self.T.PART]
            if self.group:
                self.group[0][1].high.append(o)
                return
            top = lambda x: min(2.90, 3.02 * max(0.0, 1 - (abs(x) + .24) / 1.62) ** (.85 / 2.1))  # noqa: E731  as door()
            xs = [1.283 * k for k in (-1, -.85, -.62, -.36, -.14, .14, .36, .62, .85, 1)]
            outline, thick = [(x, top(x)) for x in xs] + [(1.283, 0), (-1.283, 0)], .126
            m = Matrix.Translation(-(m.to_3x3() @ Vector((0, .008, 0)))) @ m
        elif mat == "cart":  # four planks: one wheel
            key = f"wheel {tuple(round(v, 2) for v in m.translation)}"
            known = [q for q in self.group if q[0] == key]
            if known:
                known[0][1].high.append(o)
                return
            outline, thick = [(.53 * math.cos(math.tau * (i + .5) / 14), .53 * math.sin(math.tau * (i + .5) / 14)) for i in range(14)], .106
        elif len(outline) > 20:
            outline = [*outline[:-2:5], *outline[-2:]]
        n = len(outline)
        verts = [m @ Vector((x, y, z)) for y in (-thick / 2, thick / 2) for x, z in outline]
        faces = [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        chart = ("door",) if mat == "leaf" else self.sample("wheel", n=1) if mat == "cart" else self.sample("plate", mat, n, n=1 if mat == "black" else 8)
        p = self.add(chart, mat, verts, faces, [o], smooth=False)
        if mat == "leaf":
            self.group = [(self.T.PART, p)]
        elif mat == "cart":
            self.group.append((key, p))
        elif mat == "black":
            p.scale = .2

    def twin_rivets(self, **_):
        self.out[-1].high += self.made  # only on the picture

    def twin_brick(self, mat, size, m, narrow=1.0, **_):
        w, d, h = size
        verts = [m @ Vector((x * w * (1 - (narrow - 1) * z), y * d, z * h)) for z in (-.5, .5) for x, y in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
        faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(0, 1, 2, 3), (7, 6, 5, 4)]
        chart = (mat, self.T.PART, self.sample(mat, self.T.PART, n=99)[2]) if mat == "paint" and self.stage == 3 else self.sample("brick", mat, *armory.size(w, d, h), round(narrow, 2), n={"cream": 8, "rail": 4}.get(mat, 3))
        self.add(chart, mat, verts, faces)

    def twin_bar(self, mat, a, b, w, t, across, rough, tone):
        if mat != "shingle":
            return super().twin_bar(mat, a, b, w, t, across, rough, tone)
        i = self.count["stack"] = self.count.get("stack", -1) + 1  # seven in a stack: one block
        if i % 7:
            self.out[-1].high += self.made
            return
        lift = Vector((0, 0, .055 * 3))
        super().twin_bar(mat, Vector(a) + lift, Vector(b) + lift, w + .055 * 6, t, across, rough, tone)
        self.out[-1].chart = ("stack", i // 7 % 3)


def concept(stage=3, media=""):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(stage), "none", "none", str(media), "1"]
    ST = module("trading_post_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    return ST


def shade(mat, distance, dark):
    """What lies deep between others is darker: a flat picture has no shadows of its own."""
    N, L = mat.node_tree.nodes, mat.node_tree.links
    to = next(n for n in N if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    ao, ramp, mix = N.new("ShaderNodeAmbientOcclusion"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeMixRGB")
    ao.inputs["Distance"].default_value, ao.samples = distance, 16
    for i, v in enumerate((.42, .90, dark, 1.0)):
        ramp.inputs[i + 1].default_value = v
    mix.blend_type, mix.inputs[0].default_value = "MULTIPLY", 1
    L.new(ao.outputs["AO"], ramp.inputs[0])
    L.new(to.links[0].from_socket, mix.inputs[1])
    L.new(ramp.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], to)


WHOLE = []  # every detailed object of the finished building


def to_metres(verts, fit):
    """As the end of build(): nothing below the ground, and in metres."""
    return [Vector((v.x, v.y, max(v.z, 0))) * fit for v in verts]


def load(site=True):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    ST = concept()
    C, T, scene = ST.C, ST.T, bpy.context.scene
    m = Maker(ST)
    C.build()
    own = T.M["pillar"].copy()  # the foot of the turret has no deep pattern
    ST.Y.over(own, "MULTIPLY", (.83, .82, .81))
    for o in scene.objects:
        if o.name.startswith("foot"):
            o.data.materials[0] = own
    for name, tint in CLAYS.items():
        if site or "shingle" not in name:  # the high detail model has its shingles
            ST.Y.over(T.M[name], "MULTIPLY", tint)
    if site:
        deep = bpy.data.materials.new("deep")  # seen between shingles and where the last one of a row is left out
        deep.use_nodes = True
        shader = next(n for n in deep.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value, shader.inputs["Roughness"].default_value = (.105, .055, .024, 1), .8
        for o in scene.objects:
            if o.name.startswith(("ball", "boards")):
                o.data.materials[0] = deep
        # Inside the walls there are few pixels a metre: fine relief would turn into spots there.
        m.calm = T.M["house"].copy()
        ST.Y.over(m.calm, "MULTIPLY", (.86, .86, .86))
        shader = next(n for n in m.calm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        m.calm.node_tree.links.remove(shader.inputs["Normal"].links[0])
        for name in ("shingle", "old shingle"):
            shade(T.M[name], .16, .12)
    # A black metal gives back no light at all: the dark of windows and chimneys needs no material of its own.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    whole = [o for o in scene.objects if o.type == "MESH"]
    WHOLE[:] = whole
    finished = m.finished = m.out
    hang = C.wing("right", C.DOOR, C.WALL + .17, 1.70) + C.RIGHT["right"] * -.10
    larger = Matrix.Translation(hang) @ Matrix.Scale(1.25, 4) @ Matrix.Translation(-hang)
    for p in finished:
        if p.part == "skull":  # door() makes it larger afterwards
            p.verts = [larger @ v for v in p.verts]
        p.verts = to_metres(p.verts, C.FIT)
    stages, hidden, walls = {3: finished}, [*whole, *m.tall], list(m.walls)
    under_work = lambda o: o["part"].startswith(("yard-wall", "outer-wall", "gable"))  # noqa: E731
    for stage in (1, 2) if site else ():
        ST.STAGE = ST.A.STAGE = ST.S.STAGE = m.stage = stage
        m.out = []
        put_away(scene)
        copies = {}
        for o in whole:
            if not under_work(o):
                c = copies[o] = o.copy()
                scene.collection.objects.link(c)
        before = set(scene.objects)
        for wall in walls:
            m.under_work(*wall)
        for o in scene.objects:
            if o not in before:
                o.data.vertices.foreach_set("co", [x for v in to_metres(points(o), C.FIT) for x in v])
        for p in m.out:
            p.verts = to_metres(p.verts, C.FIT)
        random.seed(470)
        waits = ST.unfinished()
        ST.placed(Matrix.Scale(C.FIT, 4), ST.new_parts)
        T.PART = "works"
        ST.placed(Matrix.Scale(C.FIT, 4), ST.works_1 if stage == 1 else ST.works_2)
        ST.placed(ST.CRANE, ST.S.crane)
        ST.stock(waits)
        for p in list(m.out):
            if alive(p.high[0]):
                p.part, p.matrix_world = p.high[0]["part"], p.high[0].matrix_world.copy()
            else:
                m.out.remove(p)
        for p in finished:
            c = copies.get(p.high[0])
            if c is None or not alive(c):
                continue
            q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
            q.part, q.matrix_world = c["part"], c.matrix_world.copy()
            m.out.append(q)
        hidden += [o for o in scene.objects if o not in copies.values()]
        for c in copies.values():
            if alive(c):
                bpy.data.objects.remove(c)
        stages[stage] = m.out
    put_away(scene)
    for o in hidden:
        scene.collection.objects.link(o)
        look_out(o)
    for pieces in stages.values():
        for p in pieces:
            p.group = p.part if p.part in ("works", "crane", "stock") else "yard" if p.part in (*ST.WARES, "slabs-laid") else "wall"
    return stages, T.M
