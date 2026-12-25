"""Every piece of the Dwarf Armory and its building site, detailed and light (T387).

`load()` runs the solid of the approved views (art/concepts/dwarves/armory/stages/stages.py) once, takes it
down to each stage as that script does, and makes a light twin of every shape from the points of the detailed
one. Works as the Tower (../tower-dwarf/pieces.py), whose timber, ropes and heaps are used here too.
A Piece has a group (wall, works, crane, stock, racks) and a chart, its place on the picture. The surfaces of
the building are drawn rolled out, in metres (`flat`), so a wall cut at any height finds the place of the
finished one. Metres, front -Y, up +Z, ground 0.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tower_pieces", HERE.parent / "tower-dwarf/pieces.py")
tower_pieces = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tower_pieces)
Piece, radial, size, ROOT = tower_pieces.Piece, tower_pieces.radial, tower_pieces.size, tower_pieces.ROOT
CONCEPT = ROOT / "art/concepts/dwarves/armory"
# The relief of the clay is deeper than a normal picture can shade: measured on the approved front.
CLAYS = {"wall": (.53, .52, .51), "smooth": (.52, .51, .52), "foot": (.52, .51, .50), "panel": (.56, .55, .54), "sand": (.81, .81, .81)}
UPWARD = lambda c: Vector((0, 0, 1))  # noqa: E731

# Columns and rows of the detailed grid that the light twin keeps. A row counts in the profile of `turned`.
WALL_ROWS = [round((z - 2.05) / 6.85 * 520) for z in (2.05, 3.1, 4.2, 5.0, 5.8, 6.6, 7.4, 8.15, 8.9)]
WALL_COLS = sorted({*range(0, 769, 12), *(384 + k for k in (-29, -28, -15, 15, 28, 29))})
SKIRT_COLS = sorted({0, 2, 1534, 1536, 768 - 58, 768 + 58, *(96 * k + d for k in range(1, 16) for d in (-2, 2))})
TURNED = {"joint": (48, [0, 1, 2]), "rim": (72, [1, 3, 5, 7]), "low": (28, [0, 12, 26, 42, 60, 62]), "high": (24, [0, 30, 60]), "ring": (24, [1, 2, 3, 4]),
          "turret": (20, [0, 9, 22, 40, 58, 74, 90]), "buttress": (16, [0, 14, 28, 40, 46, 52])}
DOMES = {80: (72, 11), 40: (24, 6)}  # by the rows of the detailed one: columns, rows


def alive(o):
    try:
        return bool(o.name)
    except ReferenceError:
        return False


class Grid:
    """The points of a turned mesh: rows of the profile times seg + 1 columns."""

    def __init__(self, o, profile, seg, m, soft=False):
        self.n, self.seg, self.m, self.back, self.soft = seg + 1, seg, m, m.inverted(), soft
        self.co = [v.co.copy() for v in o.data.vertices]
        self.rows = len(profile)
        self.run = [0.0]
        for a, b in zip(profile, profile[1:]):
            self.run.append(self.run[-1] + math.dist(a, b))
        self.wide = max(r for r, _ in profile)

    def angle(self, i):
        return 2 * math.pi * i / self.seg - math.pi

    def raw(self, j, i):
        return self.co[j * self.n + i]

    def at(self, j, i, k=1.0):
        """Point of the light skin; `soft`: the mean of the layers around, as the picture draws them."""
        q = self.back @ self.raw(j, i)
        r = math.hypot(q.x, q.y)
        if self.soft:
            near = [self.back @ self.raw(min(self.rows - 1, max(0, j + dj)), (i + di) % self.seg) for dj in range(-15, 16, 3) for di in (-4, 0, 4)]
            slope = (math.hypot(near[-2].x, near[-2].y) - math.hypot(near[1].x, near[1].y)) if j in (0, self.rows - 1) else 0
            r = sum(math.hypot(v.x, v.y) for v in near) / len(near) + (-.25 if j else .25) * abs(slope)
        a = self.angle(i)
        return self.m @ Vector((math.sin(a) * r * k, -math.cos(a) * r * k, q.z))

    def height(self, i, z):
        """Row (with a fraction) where column i reaches the height z."""
        for j in range(1, self.rows):
            a, b = self.raw(j - 1, i).z, self.raw(j, i).z
            if b >= z:
                return j - 1 + (min(1, max(0, (z - a) / (b - a))) if b > a else 1)
        return self.rows - 1

    def between(self, x, i, k=1.0):
        j = min(self.rows - 2, int(x))
        f = x - j
        return self.at(j, i, k).lerp(self.at(j + 1, i, k), f), self.run[j] * (1 - f) + self.run[j + 1] * f


class Maker(tower_pieces.Maker):
    def __init__(self, A):
        self.A, self.C, self.S, self.Y, self.T = A, A["C"], A["S"], A["Y"], A["T"]
        self.site, self.depth, self.made, self.out, self.count, self.stage = vars(self.S), 0, [], [], {}, 3
        real = self.Y.mesh

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth and name == "fresh":
                self.fresh(o, mat)
            return o
        self.Y.mesh = self.T.mesh = mesh
        for name in ("turned", "window", "brick", "plate", "rod", "skull"):
            self.wrap(vars(self.Y), name)
        self.wrap(vars(self.C), "ramp")
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        A["bar"], A["pole"] = self.S.bar, self.S.pole  # stages.py keeps names of its own for these two
        self.wrap(A, "cut")

    def add(self, chart, mat, verts, faces, *a, **k):
        """Leave out what has shrunk to nothing: the tip of a turret, rows above a cut."""
        verts, good = [Vector(v) for v in verts], []
        for f in faces:
            g = [i for n, i in enumerate(f) if (verts[i] - verts[f[n - 1]]).length > 1e-4]
            if len(g) > 2:
                good.append(tuple(g))
        return super().add(chart, mat, verts, good, *a, **k) if good else None

    def variant(self):
        """Neighbours of a kind differ, opposite ones share their place on the picture."""
        return int(self.T.PART.split("-")[-1]) % 2 if self.T.PART[-1].isdigit() else 0

    # ------------------------------------------------------------ the building
    def twin_turned(self, name, profile, mat, m, seg, **_):
        o, part = self.made[0], self.T.PART
        if name == "dome":
            return self.dome(o, profile, mat, m, seg)
        if name == "wall":
            cols, rows, chart = WALL_COLS, WALL_ROWS, name
        elif name == "skirt":
            cols, rows, chart = SKIRT_COLS, [0, 16, 32, 48, 50], name
        else:
            count, rows = TURNED[name]
            count = 20 if name == "ring" and part.startswith("turret") else count
            cols = [round(i * seg / count) for i in range(count + 1)]
            chart = name if name in ("rim", "joint") else (name, part.split("-")[0], self.variant())
        grid = Grid(o, profile, seg, m, name == "wall")
        k = 1.0 if name == "skirt" else .5 * (1 + 1 / math.cos(math.pi / min(len(cols) - 1, 64)))
        p = self.sheet(chart, mat, grid, cols, [[(float(j), None) for j in rows] for _ in cols], k)
        p.grid, p.cols, p.rows, p.k, p.name = grid, cols, rows, k, name
        if name == "buttress":  # stages.py puts its outer edge on the ground
            for v in p.verts[:len(rows) * len(cols):len(rows)]:
                v.z = 0

    def sheet(self, chart, mat, grid, cols, spots, k, high=None):
        """Columns of rows on the turned surface, drawn rolled out."""
        verts, flat, m = [], [], len(spots[0])
        for i, col in zip(cols, spots):
            for j, _ in col:
                v, run = grid.between(j, i, k)
                v.z = max(v.z, 0)
                verts.append(v)
                flat.append((grid.angle(i) * grid.wide, run))
        faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(cols) - 1) for j in range(m - 1)]
        axis = grid.m
        return self.add(chart, mat, verts, faces, high, flat, away=lambda c: axis.to_3x3() @ (lambda q: Vector((q.x, q.y, 0)))(grid.back @ c))

    def dome(self, o, profile, mat, m, seg):
        fine = len(profile) - 3
        count, n = DOMES[fine]
        grid, k = Grid(o, profile, seg, m), .5 * (1 + 1 / math.cos(math.pi / count))
        rows = [1, 2] + [2 + round(fine * i / n) for i in range(1, n)]
        far = lambda j: (grid.run[-1] - grid.run[j]) / grid.wide  # noqa: E731
        verts, flat = [grid.raw(grid.rows - 1, 0)], [(0, 0)]
        for j in rows:
            for q in range(count):
                i = round(q * seg / count)
                a = grid.angle(i)
                verts.append(grid.at(j, i, k))
                flat.append((far(j) * math.sin(a), -far(j) * math.cos(a)))
        at = lambda j, i: 1 + j * count + i % count  # noqa: E731
        faces = [(0, at(len(rows) - 1, i), at(len(rows) - 1, i + 1)) for i in range(count)]
        faces += [(at(j, i), at(j, i + 1), at(j + 1, i + 1), at(j + 1, i)) for j in range(len(rows) - 1) for i in range(count)]
        centre = m @ Vector((0, 0, 0))
        chart = "dome" if fine == 80 else ("ball", self.variant() if self.T.PART.startswith(("pillar", "turret")) else 0)
        self.add(chart, mat, verts, faces, flat=flat, away=lambda c: c - centre)

    def twin_window(self, p, out, **_):
        frame, slot = self.made
        co = [v.co.copy() for v in frame.data.vertices]
        n, rows = 12, (0, 3, 8)
        verts = [co[round(i * 64 / n) * 9 + j] for j in rows for i in range(n)]
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]
        away = out.normalized()
        for o in (frame, slot):
            o["out"] = away
        self.add(self.sample("frame", n=4), "copper", verts, faces, [frame], away=lambda c: away)
        co = [v.co.copy() for v in slot.data.vertices]
        self.add(self.sample("slot", n=1), "black", [co[1 + round(i * 64 / n) % 64] for i in range(n)], [tuple(range(n))], [slot], away=lambda c: away)

    def twin_brick(self, mat, size, m, **_):
        w, d, h = size
        if mat == "post":  # crossing bars of the racks lie in one plane: a hair apart, no flicker
            k = 1 - .012 * (len(self.out) % 6)
            w, d = w * k, d * k
        if mat == "bluestone":  # its two outer edges are cut off
            c = .035
            plan = [(-w / 2, d / 2), (w / 2, d / 2), (w / 2, c - d / 2), (w / 2 - c, -d / 2), (c - w / 2, -d / 2), (-w / 2, c - d / 2)]
        else:
            plan = [(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)]
        n = len(plan)
        verts = [m @ Vector((x, y, z)) for z in (-h / 2, h / 2) for x, y in plan]
        faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        self.add(self.sample("brick", mat, *tower_pieces.size(w, d, h), n=8 if mat == "bluestone" else 3), mat, verts, faces)

    def twin_plate(self, mat, outline, thick, m, **_):
        n = len(outline)
        verts = [m @ Vector((x, y, z)) for y in (-thick / 2, thick / 2) for x, z in outline]
        faces = [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        if n == 12:  # the open arch of stage 2: outline out and back
            faces += [q for i in range(5) for q in ((i, i + 1, 10 - i, 11 - i), (n + i, n + 11 - i, n + 10 - i, n + i + 1))]
        else:
            faces += [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        self.add(self.sample("plate", mat, n, round(thick, 2)), mat, verts, faces, smooth=False)

    def twin_rod(self, mat, a, b, r0, **_):
        a, b = Vector(a), Vector(b)
        self.tube(self.sample("rod", mat, *size(r0, r0, (b - a).length)), mat, [(a, r0), (b, r0)], 5)

    def twin_skull(self, x):
        co = [v.co.copy() for v in self.made[0].data.vertices]
        rows, n = (2, 7, 11, 14, 18, 23), 10
        verts = [co[j * 40 + i * 4] for j in rows for i in range(n)]
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
        self.add(self.sample("skull", n=2), "bone", verts, [*faces, tuple(range(n - 1, -1, -1)), tuple((len(rows) - 1) * n + i for i in range(n))], self.made[:4])
        m = self.Y.basis(self.Y.door_at(x, 1.42, .10), self.Y.X, self.Y.HIGH)  # upper teeth and jaw: one box
        verts = [m @ Vector(((-1) ** (i in (0, 3)) * w, y, z)) for z, w in ((-.32, .078), (-.13, .10)) for i, y in enumerate((-.138, -.138, .03, .03))]
        self.add(self.sample("jaw", n=2), "bone", verts, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(3, 2, 1, 0), (4, 5, 6, 7)], self.made[4:], smooth=False)

    def twin_ramp(self):
        o = self.made[0]
        co, rows, cols = [v.co.copy() for v in o.data.vertices], (0, 20, 30, 50, 60, 80, 90, 110, 120), (0, 13, 27, 40)
        n = len(cols)
        run = [0.0]
        for a, b in zip(rows, rows[1:]):
            run.append(run[-1] + (co[a * 41 + 20] - co[b * 41 + 20]).length)
        verts, flat = [co[i * 41 + j] for i in rows for j in cols], [(co[j].x, -r) for r in run for j in cols]
        self.add("ramp", "sand", verts, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(rows) - 1) for j in range(n - 1)], [o], flat, away=UPWARD)
        for s, line in ((-1, [co[i * 41] for i in rows]), (1, [co[i * 41 + 40] for i in rows]), (0, [co[120 * 41 + j] for j in cols])):
            m = len(line)
            down = [Vector((v.x, v.y, 0)) for v in line]
            along = [(v.x if s == 0 else v.y) for v in line]
            self.add(f"ramp-side{s}", "sand", line + down, [(i, m + i, m + i + 1, i + 1) for i in range(m - 1)], [o], [(q, v.z) for q, v in zip(along + along, line + down)],
                     away=lambda c, s=s: Vector((s, 0 if s else -1, 0)))

    # ------------------------------------------------------------ walls under work
    def twin_cut(self, o, seg, top, inner, floor, gap):
        """`o` is gone; its twin knows the grid. Same points and places up to the cut."""
        new, p = self.made[-1], self.source
        grid, rows, stage = p.grid, p.rows, self.stage
        cols = set(p.cols)
        if inner:  # both columns where the height changes at once
            tops = [top(i % seg) for i in range(seg + 1)]
            cols |= {j for i in range(seg) if abs(tops[i + 1] - tops[i]) > .08 for j in (i, i + 1)}
        cols = sorted(cols)
        low = lambda i: (gap(i % seg) if gap else None) or 0  # noqa: E731
        high = [new]
        spots = []
        for i in cols:
            end, start = grid.height(i, top(i % seg) - .012), grid.height(i, low(i)) if low(i) else 0
            col = [(min(end, max(start, float(j))), None) for j in rows]
            col[-1] = (end, None)
            spots.append(col)
        # The outside belongs to the finished picture: detail and place come from there.
        outer = self.sheet(p.chart, p.mat, grid, cols, spots, p.k, high)
        outer.like = p
        if p.name == "buttress":
            for v in outer.verts[:len(rows) * len(cols):len(rows)]:
                v.z = 0
        edge = [grid.between(c[-1][0], i, p.k)[0] for c, i in zip(spots, cols)]
        name = f"{p.name}-{stage}"
        if not inner:
            n = len(cols) - 1
            centre = sum(edge[:n], Vector()) / n
            back = grid.back.to_3x3()
            flat = [(back @ (v - centre))[:2] for v in [centre, *edge[:n]]]
            self.add(f"{name}-top", p.mat, [centre, *edge[:n]], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], high, flat, away=UPWARD)
            return
        bumpy = lambda v: v + Vector((0, 0, .05 * noise.noise(v * 4.5) + .03 * noise.noise(v * 12)))  # noqa: E731
        rings, inside, under = [], [], []
        for i, e in zip(cols, edge):
            a, t = grid.angle(i), top(i % seg)
            end = self.T.around(a, inner(t) + .035, t)  # inside the edge, or the bake looks past it
            mid = Vector((*e.lerp(end, .5)[:2], t))
            rings.append([e, bumpy(mid), bumpy(end)])
            base = low(i) or floor
            deep = [t, t + (base - t) * .5, base] if t - base > 2 else [t, base]
            deep = deep if len(deep) == 3 else [t, (t + base) / 2, base]
            col = [(self.T.around(a, inner(z), z), (a * 3, z)) for z in deep]
            col[0] = (rings[-1][-1], col[0][1])
            inside.append(col)
            under.append([(col[-1][0], (a * 3, 0)), (grid.between(grid.height(i, low(i) or 0), i, p.k)[0], (a * 3, .6))])
        steps = [n for n in range(len(cols) - 1) if cols[n + 1] - cols[n] == 1 and abs(rings[n][0].z - rings[n + 1][0].z) > .07]
        for n, i in enumerate(steps):  # the upright end of a layer, drawn from the side
            verts = [*rings[i], *rings[i + 1]]
            up = rings[i][0].z < rings[i + 1][0].z
            side = self.T.around(grid.angle(cols[i]) + (-math.pi / 2 if up else math.pi / 2), 1, 0)
            self.add(f"{name}-step-{n}", p.mat, verts, [(j, 3 + j, 4 + j, 1 + j) for j in range(2)], high, [(math.hypot(v.x, v.y), v.z) for v in verts], away=lambda c, side=side: side)
        for n, (i, j) in enumerate(zip([0, *(s + 1 for s in steps)], [*(s + 1 for s in steps), len(cols)])):
            if j - i > 1:
                verts = [v for r in rings[i:j] for v in r]
                self.add(f"{name}-top-{n}", p.mat, verts, [(q * 3 + r, q * 3 + 3 + r, q * 3 + 4 + r, q * 3 + 1 + r) for q in range(j - i - 1) for r in range(2)], high, [(v.x, v.y) for v in verts], away=UPWARD)
        m = 3
        q = self.add(f"{name}-inside", p.mat, [c[0] for col in inside for c in col], [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(cols) - 1) for j in range(m - 1)],
                     high, [c[1] for col in inside for c in col], away=lambda c: -radial(c))
        q.scale = .55
        if gap:
            pick = [n for n, i in enumerate(cols) if abs(i - seg / 2) < 30]
            verts, flat = [c[0] for n in pick for c in under[n]], [c[1] for n in pick for c in under[n]]
            self.add(f"{name}-arch", p.mat, verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pick) - 1)], high, flat, away=lambda c: Vector((0, 0, -1)))

    # ------------------------------------------------------------ the site
    def fresh(self, o, mat):
        """Clay under the rammer: a disc in a mould, or a strip between two shutters."""
        co = [v.co.copy() for v in o.data.vertices]
        if len(co) == 385:
            n = 12
            verts = [co[0]] + [co[1 + 7 * 48 + 4 * i] for i in range(n)]
            self.add(self.sample("fresh disc", n=1), mat, verts, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [o], away=UPWARD)
        else:
            verts = [co[i * 9 + j] for i in range(0, 25, 6) for j in (0, 4, 8)]
            self.add(self.sample("fresh"), mat, verts, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(4) for j in range(2)], [o], away=UPWARD)

    def twin_disc(self, mat, z, r, rough):
        n = 24
        verts = [self.T.around(2 * math.pi * i / n, r * 1.01, z) for i in range(n)]
        self.add(f"floor-{self.stage}", mat, verts, [tuple(range(n))], flat=[(v.x, v.y) for v in verts], away=UPWARD).scale = .7

    def twin_ring(self, at, axis, r, thick, mat, n, m):
        if r < .6:
            return super().twin_ring(at, axis, r, thick, mat, n, m)
        at, axis = Vector(at), Vector(axis)
        self.tube(self.sample("hoop", mat, "large", n=1), mat, [(at - axis * thick, r + thick), (at + axis * thick, r + thick)], 20, (False, False))

    def twin_heap(self, at, radius, height, mat):
        super().twin_heap(at, radius, height, mat)
        self.out[-1].chart = ("heap", round(radius, 1))


def concept(stage=3, media=""):
    """The names of stages/stages.py without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(min(stage, 2)), "none", "none", str(media), "1"]
    path = CONCEPT / "stages/stages.py"
    code = path.read_text().rstrip()
    assert code.endswith("\nmain()")
    names = {"__name__": "stages", "__file__": str(path)}
    exec(compile(code[:-len("main()")], "stages.py", "exec"), names)
    names["STAGE"] = names["S"].STAGE = stage
    sys.argv = argv
    return names


def look_out(o):
    """Some shapes of the solid are wound inwards. A picture does not show it, a baked relief does."""
    away = Vector(o["out"]) if "out" in o else Vector((0, 0, 1)) if o.name.split(".")[0] in ("fresh", "floor", "heap") else None
    middle = Vector()
    if away is None:
        total = sum(p.area for p in o.data.polygons) or 1
        for p in o.data.polygons:
            middle += p.center * p.area / total
    if sum(p.normal.dot(away or p.center - middle) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()


def put_away(scene):
    for o in list(scene.objects):
        for c in list(o.users_collection):
            c.objects.unlink(o)


def load():
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    A = concept()
    T, scene = A["T"], bpy.context.scene
    for name, tint in CLAYS.items():
        A["Y"].over(T.M[name], "MULTIPLY", tint)
    # A black metal gives back no light at all: the slot of a window stays black without a second material.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    m = Maker(A)
    A["C"].build()
    whole = list(scene.objects)
    for o in whole:
        if o["part"].startswith("buttress"):
            for v in o.data.vertices[:129]:
                v.co.z = 0.0
    finished = m.out
    for p in finished:
        for v in p.verts:
            v.z = max(v.z, 0)
    stages, hidden = {3: finished}, list(whole)
    cut = A["cut"]
    for stage in (1, 2):
        A["STAGE"] = A["S"].STAGE = m.stage = stage
        m.out = []
        put_away(scene)
        copies = {}
        for o in whole:
            c = copies[o] = o.copy()
            if o["part"] == "skirt":  # stages.py opens a doorway in it
                c.data = o.data.copy()
            scene.collection.objects.link(c)
        owner = {c.name: next((p for p in finished if o in p.high), None) for o, c in copies.items()}

        def cut_known(o, *a, **k):
            m.source = owner[o.name]
            return cut(o, *a, **k)
        A["cut"] = cut_known
        random.seed(376)
        door = A["unfinished"]()
        T.PART = "works"
        A[f"works_{stage}"]()
        A["crane"]()
        A["stock"](door)
        for p in finished:
            c = copies[p.high[0]]
            if not alive(c):
                continue
            faces = p.faces
            if p.chart == "skirt" and stage == 2:
                faces = [f for f in faces if any(abs(math.atan2(p.verts[i].x, -p.verts[i].y)) > .242 for i in f)]
            q = Piece(p.chart, p.mat, p.verts, faces, p.high, p.flat, p.smooth)
            q.part, q.matrix_world = c["part"], c.matrix_world.copy()
            m.out.append(q)
        for p in list(m.out):
            p.high = [o for o in p.high if alive(o)]
            if not p.high:
                m.out.remove(p)
            elif p.high[0] not in whole:
                p.part, p.matrix_world = p.high[0]["part"], p.high[0].matrix_world.copy()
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
            p.group = p.part if p.part in ("works", "crane", "stock") else "racks" if p.part.startswith("rack") else "wall"
    return stages, T.M
