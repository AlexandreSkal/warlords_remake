"""Every piece of the Dwarf Workshop and its building site, detailed and light (T443).

`load()` runs the solid of the approved views (art/concepts/dwarves/workshop/stages/stages.py) once, takes it down to
each stage as that script does, and makes a light twin of every shape. Works as the Armory (../armory/pieces.py),
whose walls, timber, ropes and heaps are used here; `clip` is the Citadel's. New here: a wall with openings, the two
shells of the dome, chimneys in lengths, and shavings that are only a picture on the floor.
A Piece has a group (wall, racks, works, crane, stock) and a chart, its place on the picture. Whatever is cut (drum,
chimneys) keeps the place of the finished one. Metres, front -Y, up +Z, ground 0.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


citadel = module("citadel_pieces", HERE.parent / "citadel-wbc2/pieces.py")
armory = citadel.armory
Piece, ROOT, UPWARD, alive, put_away = armory.Piece, armory.ROOT, armory.UPWARD, armory.alive, armory.put_away
outward = armory.tower_pieces.outward
CONCEPT = ROOT / "art/concepts/dwarves/workshop"
TEAM = ("paint",)  # blue as approved: the game dyes it
# The relief is deeper than a normal picture can shade: measured on the approved front.
CLAYS = {"drum": (.595, .587, .578), "ramp": (.91, .90, .90), "cream": (.93, .93, .93)}
CURLS = {3: 45, 1: 300, 2: 130}  # shavings with a body of their own, the others are only on the picture
LOW, SILL, SPRING = 1.04, 1.65, 2.40  # rows of the drum that the openings need: foot of the door, sill, side of the window
# name of a turned shape: columns, rows of its profile
TURNED = {"pipe": (30, [0, 11, 22, 33, 44, 52, 60, 70, 80, 90, 100]), "mouth": (16, [0, 1, 3, 4, 6, 8]), "band": (30, [0, 1, 2, 12, 13, 14]), "step": (60, [0, 13, 24, 27, 30])}


def corners(p):
    """The faces of a piece as it stands: a mirrored one is wound the other way."""
    return [tuple(reversed(f)) for f in p.faces] if p.matrix_world.determinant() < 0 else p.faces


def look_out(o):
    kind = o.name.split(".")[0]
    if kind == "inside":  # seen from the middle of the drum
        o.data.flip_normals()
    elif kind == "reveal":  # its edge looks into the opening
        middle = sum((p.center * p.area for p in o.data.polygons), Vector()) / sum(p.area for p in o.data.polygons)
        if sum(p.normal.dot(middle - p.center) * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
    else:
        armory.look_out(o)


class Grid(armory.Grid):
    """`near`: (rows, columns) around a point whose mean radius it takes, for a chipped edge."""
    near = None

    def at(self, j, i, k=1.0):
        if not self.near:
            return super().at(j, i, k)
        q = self.back @ self.raw(j, i)
        some = [self.back @ self.raw(min(self.rows - 1, max(0, j + a)), (i + b) % self.seg) for a in range(-self.near[0], self.near[0] + 1) for b in range(-self.near[1], self.near[1] + 1, 2)]
        r, a = sum(math.hypot(v.x, v.y) for v in some) / len(some), self.angle(i)
        return self.m @ Vector((math.sin(a) * r * k, -math.cos(a) * r * k, q.z))


class Maker(armory.Maker):
    MESHES = {"fresh": "fresh", "front-shell": "shell", "back-shell": "shell", "heap": "shavings", "curls": "curls", "ramp": "slab", "reveal": "reveal"}

    def __init__(self, ST):
        self.ST, self.A, self.C, self.S, self.Y, self.T = ST, ST.A, ST.C, ST.S, ST.Y, ST.T
        self.site, self.depth, self.made, self.out, self.count, self.stage = vars(self.S), 0, [], [], {}, 3
        self.home, self.closed = Vector(self.C.HOME), {}
        real = self.Y.mesh

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth and name in self.MESHES:
                getattr(self, self.MESHES[name])(o, mat)
            return o
        self.Y.mesh = self.T.mesh = mesh
        for name in ("turned", "brick", "plate", "rivets", "rod", "skull"):
            self.wrap(vars(self.Y), name)
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        for m in (self.A, ST):  # they keep names of their own for these two
            m.bar, m.pole = self.S.bar, self.S.pole
        self.wrap(vars(self.A), "cut")
        opened, length = self.C.open_window, ST.length

        def open_window(o, r):  # stages.py cuts the whole drum: keep one without its window
            self.closed[o] = o.data.copy()
            opened(o, r)

        def lengths(group, low, high, part):
            made = []
            for source in group:
                new = length([source], low, high, part)
                for o in new:
                    self.length(source, o, low, high)
                made += new
            return made
        self.C.open_window, ST.length = open_window, lengths

    # ------------------------------------------------------------ the drum
    def columns(self, seg, count, door=False):
        """Even columns, but at an opening those that draw it. {column: height of the top of the opening} for window and door."""
        a, spring, rise = self.ST.ARCH
        steps, out = (-1, -.97, -.88, -.7, -.4, 0, .4, .7, .88, .97, 1), []
        for deg, half, z, up in ((self.C.WINDOW, 1.2 / 2.92, 2.40, .65), (self.C.DOOR, math.asin(a / 2.92), spring, rise)):
            mid = (deg + 180) / 360 * seg
            out.append({round(mid + half * c / math.tau * seg): z + up * math.sqrt(1 - c * c) for c in steps})
        window, door = out
        cols = [round(i * seg / count) for i in range(count + 1)]
        inside = lambda i: any(min(w) - 2 < i < max(w) + 2 for w in out)  # noqa: E731
        return sorted({*(i for i in cols if not inside(i)), *window, *door}), window, door

    def with_openings(self, seg, count, rows, z0, z1, n, door):
        """Columns and spots of a wall from z0 to z1 with n rows of points, and the faces that are no wall."""
        cols, window, arch = self.columns(seg, count)
        at = lambda z: (min(max(z, z0), z1) - z0) / (z1 - z0) * n  # noqa: E731
        spots = [[(at({**window, **arch}.get(i, SPRING) if z == SPRING else z), None) for z in rows] for i in cols]
        m, gone = len(rows) - 1, set()
        for c, (i, j) in enumerate(zip(cols, cols[1:])):
            for r, low in enumerate(rows[:-1]):
                if low == SILL and i in window and j in window or door and low in (LOW, SILL) and i in arch and j in arch:
                    gone.add(c * m + r)
        return cols, spots, gone

    @staticmethod
    def without(p, gone, turn=False):
        p.faces = [f[::-1] if turn else f for n, f in enumerate(p.faces) if n not in gone]
        return p

    def twin_turned(self, name, profile, mat, m, seg, **_):
        o, part = self.made[0], self.T.PART
        g = Grid(o, profile, seg, m, name == "wall")
        k = lambda n: .5 * (1 + 1 / math.cos(math.pi / n))  # noqa: E731
        if name in ("hole", "floor"):
            n = 12 if name == "hole" else 32
            way = m.to_3x3() @ Vector((0, 0, 1))
            p = self.add(name, mat, [g.at(0, round(i * seg / n)) for i in range(n)], [tuple(range(n))], away=lambda c: way)
            p.scale = .4
        elif name == "wall":
            rows = (.5, LOW, SILL, SPRING, 3.45, 3.95, 4.4)
            cols, spots, gone = self.with_openings(seg, 60, rows, .5, 4.4, 330, False)
            p = self.source = self.without(self.sheet("wall", mat, g, cols, spots, k(60)), gone)
            p.grid, p.cols, p.rows, p.k = g, cols, [(z - .5) / 3.9 * 330 for z in rows], k(60)
        elif name == "inside":
            cols, spots, gone = self.with_openings(seg, 24, (.9, LOW, SILL, SPRING, 4.4), .9, 4.4, 160, False)
            p = self.without(self.sheet("inside", mat, g, cols, spots, 1), gone, True)
            p.scale = .6
        elif name == "roll":
            rows = [5, 11, 17, 23, 28, 33, 39, 45, 51] if part == "upper-rim" else [15, 21, 27, 33, 39, 45]
            p = self.even((name, part), mat, g, seg, 60, rows, k(60))
            if part == "upper-rim":  # its inside shows while the drum has no dome
                p.name = name
                p = self.even((name, "in"), mat, g, seg, 30, [51, 54, 56], k(60))
                p.faces, p.scale = outward(p.verts, p.faces, lambda c: Vector((0, 0, 1))), .7
        else:
            count, rows = TURNED[name]
            if name == "step":
                g.near = (1, 8)
            p = self.even((name, part), mat, g, seg, count, rows, k(count))
        p.name = name

    def even(self, chart, mat, g, seg, count, rows, k):
        cols = [round(i * seg / count) for i in range(count + 1)]
        return self.sheet(chart, mat, g, cols, [[(float(j), None) for j in rows] for _ in cols], k)

    def twin_cut(self, o, seg, top, inner, floor, gap):
        """stages.py cuts it round the origin and then sets it in place: so does its twin."""
        p, first, real, new = self.source, len(self.out), self.source.grid, self.made[-1]
        g = Grid.__new__(Grid)
        g.__dict__.update(real.__dict__)
        g.co, g.m, g.back = [v - self.home for v in real.co], Matrix(), Matrix()
        if self.stage == 1:
            p.grid = g
            super().twin_cut(o, seg, top, inner, floor, gap)
            p.grid = real
        else:  # whole, both openings through it; the upper rim lies on the cut
            cols, spots, gone = self.with_openings(seg, 60, (.5, LOW, SILL, SPRING, 3.45, 3.95, 4.4), .5, 4.4, 330, True)
            self.without(self.sheet("wall", p.mat, g, cols, spots, p.k, [new]), gone)
            cols, window, arch = self.columns(seg, 24)
            rows, verts, flat, gone = (LOW, SILL, SPRING, 3.45, 4.42), [], [], set()
            for i in cols:
                for z in rows:
                    z = {**window, **arch}.get(i, SPRING) if z == SPRING else z
                    verts.append(self.T.around(g.angle(i), inner(z), z))
                    flat.append((g.angle(i) * 2.55, z))
            m = len(rows)
            pairs = [(c, r) for c in range(len(cols) - 1) for r in range(m - 1)]
            for n, (c, r) in enumerate(pairs):
                i, j = cols[c], cols[c + 1]
                if r == 1 and i in window and j in window or r < 2 and i in arch and j in arch:
                    gone.add(n)
            q = self.add("hollow", p.mat, verts, [(c * m + r, (c + 1) * m + r, (c + 1) * m + r + 1, c * m + r + 1) for c, r in pairs], [new], flat, away=lambda c: Vector((-c.x, -c.y, 0)))
            self.without(q, gone).scale = .6
        for q in self.out[first:]:
            q.verts = [v + self.home for v in q.verts]

    def reveal(self, o, mat):
        """The worn edge of an opening, from the outside of the wall to its inside."""
        co, m = [v.co.copy() for v in o.data.vertices], 16
        n = len(co) // m
        closed = n > 101  # the window: 30 + 12 + 61 + 11 points; the door is open below
        pick = sorted({round(i * (n if closed else n - 1) / 20) for i in range(20 if closed else 21)})
        rows = (0, 2, 4, 12, 15)
        verts, w, middle = [co[i * m + j] for i in pick for j in rows], len(rows), sum(co, Vector()) / len(co)
        faces = [(a * w + j, (a + 1) % len(pick) * w + j, (a + 1) % len(pick) * w + j + 1, a * w + j + 1) for a in range(len(pick) - (not closed)) for j in range(w - 1)]
        self.add(("reveal", n), mat, verts, faces, [o], away=lambda c: middle - c)

    # ------------------------------------------------------------ iron
    def shell(self, o, mat):
        """One half of the dome: outside, dark inside, and the edge along the slit and the smoke hole."""
        C, co, rows = self.C, [v.co.copy() for v in o.data.vertices], 91
        s, name = (1, "front") if o.name.startswith("front") else (-1, "back")
        ahead, side, up = C.axes(C.WINDOW)[1], C.axes(C.DOOR)[1] * s, Vector((0, 0, 1))
        corner = math.acos(math.sqrt((C.HOLE ** 2 - C.SLIT ** 2) / (C.DOME ** 2 - C.SLIT ** 2)))
        angles = sorted([-.06 + (math.pi + .12) * i / 420 for i in range(421)] + [corner, math.pi - corner])
        near = lambda t: min(range(len(angles)), key=lambda i: abs(angles[i] - t))  # noqa: E731
        low, top = [-.06 + (corner + .06) * i / 10 for i in range(11)], [corner + (math.pi - 2 * corner) * i / 8 for i in range(1, 8)]
        cols = sorted({near(t) for t in [*low, *top, *(math.pi - t for t in low)]})
        n, centre = len(angles) * rows, self.home + up * C.RIM

        def layer(js, base, grow):
            verts, flat = [], []
            for i in cols:
                for j in js:
                    d = co[base + i * rows + j] - centre
                    far = math.acos(max(-1, min(1, d.normalized().dot(side)))) * C.DOME
                    x, z = d.dot(ahead), d.dot(up)
                    h = math.hypot(x, z) or 1
                    verts.append(centre + d * grow)
                    flat.append((far * x / h, far * z / h))
            m = len(js)
            return verts, [(a * m + b, (a + 1) * m + b, (a + 1) * m + b + 1, a * m + b + 1) for a in range(len(cols) - 1) for b in range(m - 1)], flat
        verts, faces, flat = layer((0, 13, 26, 39, 52, 65, 78, 90), 0, 1.004)
        self.add(("shell", name), mat, verts, faces, [o], flat, away=lambda c: c - centre)
        verts, faces, flat = layer((0, 30, 60, 90), n, .996)
        self.add(("shell in", name), "black", verts, faces, [o], flat, away=lambda c: centre - c).scale = .25
        verts = [centre + (co[b + i * rows] - centre) * g for i in cols for b, g in ((0, 1.004), (n, .996))]
        self.add(("shell edge", name), mat, verts, [(2 * a, 2 * a + 1, 2 * a + 3, 2 * a + 2) for a in range(len(cols) - 1)], [o], away=lambda c: -side)

    def twin_rivets(self, spots, r, mat, **_):
        """Low cones, round by their picture, one piece for each row; the small ones of the racks only on their picture."""
        if r < .06:
            self.out[-1].high += self.made
            return
        for n in range(0, len(spots), 10):
            verts, faces, out = [], [], spots[n:n + 10]
            for at, way in out:
                m, b = self.Y.axis(Vector(at), Vector(at) + Vector(way)), len(verts)
                verts += [m @ Vector((0, 0, r * .66))] + [m @ self.T.around(math.tau * i / 7, r * 1.02, -.01) for i in range(7)]
                faces += [(b, b + 1 + i, b + 1 + (i + 1) % 7) for i in range(7)]
            p = self.add(("rivets", n // 10 % 3), mat, verts, faces, away=lambda c, out=out: min(out, key=lambda q: (q[0] - c).length)[1])
            p.name, p.z = "rivets", out[0][0].z

    def length(self, source, o, low, high):
        """A chimney between two heights: the finished one cut, same points and places; new are its lip and its inside."""
        for p in [p for p in self.finished if p.high[0] is self.original[source]]:
            if p.name == "rivets" and not low < p.z < high:
                continue
            q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
            if p.name == "pipe":
                citadel.Maker.clip(self, q, lambda v: v.z - low)
                if high < 8:
                    citadel.Maker.clip(self, q, lambda v: high - v.z)
            q.host = o
            self.out.append(q)
            if p.name == "pipe" and high < 8:
                n, axis = 30, sum(p.verts[:330:11], Vector()) / 30
                k = .5 * (1 + 1 / math.cos(math.pi / n))
                ring = lambda r, z: [Vector((axis.x, axis.y, z)) + self.T.around(math.tau * i / n - math.pi, r * k, 0) for i in range(n)]  # noqa: E731
                verts = [*ring(.80, high), *ring(.742, high), *ring(.742, high - .7), *ring(.742, low + .05)]
                faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]
                lip = Vector((axis.x, axis.y, 0))
                q = self.add(("pipe in", round(high - low, 1)), p.mat, verts, faces, [o], away=lambda c: lip - Vector((c.x, c.y, 0)))
                q.scale = .4

    # ------------------------------------------------------------ openings, ramp, racks
    def shavings(self, o, mat):
        """The heap behind the window; its curls are only on the picture, so it stands a little over them."""
        co = [v.co.copy() for v in o.data.vertices]
        low, middle = min(v.z for v in co), sum(co, Vector()) / len(co)
        right, out = self.C.axes(self.C.WINDOW)
        base = self.home + out * 1.72
        n, verts = 14, [Vector((base.x, base.y, low + 1.24))]
        for h in (.42, .78, 1.0):
            for i in range(n):
                a = math.tau * i / n
                verts.append(base + right * 1.31 * h * math.cos(a) + out * .69 * h * math.sin(a) + Vector((0, 0, low + 1.26 * math.sqrt(1 - h * h))))
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(2) for i in range(n)]
        self.heap_piece = self.add("shavings", mat, verts, faces, [o], away=lambda c: c - middle + Vector((0, 0, .5)))

    def curls(self, o, mat):
        self.heap_piece.high.append(o)
        self.bodies(o, CURLS[3])

    def bodies(self, o, count):
        """A few of the curls as short closed tubes, the topmost of `o`."""
        co, size = [v.co.copy() for v in o.data.vertices], 54
        curls = [co[k:k + size] for k in range(0, len(co), size)]
        if self.stage == 3:
            curls.sort(key=lambda c: -max(v.z for v in c))
        for c in curls[:count]:
            d, middle = (c[1] - c[0]).normalized(), sum(c, Vector()) / size
            along = [(v - middle).dot(d) for v in c]
            r = sum(((v - middle) - d * (v - middle).dot(d)).length for v in c) / size * 1.1
            self.tube(self.sample("curl", n=8), "shaving", [(middle + d * min(along), r), (middle + d * max(along), r)], 4)
            self.out[-1].high, self.out[-1].scale = [o], 1.5

    def scattered(self, floor, curls):
        """Shavings all over the floor: drawn on it, seen from above them."""
        n = 32
        verts = [self.home + self.T.around(math.tau * i / n, 2.6, self.ST.FLOOR + .02) for i in range(n)]
        p = self.add("floor shavings", "shaving", verts, [tuple(range(n))], [floor, *curls], [(v.x, v.y) for v in verts], away=UPWARD)
        p.part, p.host, p.lift, p.name = "floor", floor, [Vector((0, 0, .20))] * n, "floor"
        first = len(self.out)
        for o in curls:
            self.bodies(o, CURLS[self.stage] // len(curls))
        for q in self.out[first:]:
            q.part = "floor"

    def slab(self, o, mat):
        """The ramp: every step has its tread and its worn drop."""
        w, rows, cols = 45, [k * 36 + d for k in range(5) for d in (0, 21)] + [180], (0, 2, 13, 22, 31, 42, 44)
        co, n = [v.co.copy() for v in o.data.vertices], len(cols)
        right, out = self.C.axes(self.C.DOOR)
        run = [0.0]
        for a, b in zip(rows, rows[1:]):
            run.append(run[-1] + (co[a * w + 22] - co[b * w + 22]).length)
        verts, flat = [co[i * w + j] for i in rows for j in cols], [(co[j].dot(right), -r) for r in run for j in cols]
        self.add("ramp", mat, verts, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(rows) - 1) for j in range(n - 1)], [o], flat, away=UPWARD)
        for name, line, way in (("left", [co[i * w] for i in rows], -right), ("right", [co[i * w + 44] for i in rows], right), ("end", [co[180 * w + j] for j in cols], out)):
            m, along = len(line), right if name == "end" else out
            verts = line + [Vector((v.x, v.y, 0)) for v in line]
            self.add(("ramp", name), mat, verts, [(i, m + i, m + i + 1, i + 1) for i in range(m - 1)], [o], [(v.dot(along), v.z) for v in verts], away=lambda c, way=way: way)

    def twin_plate(self, mat, outline, thick, m, **_):
        if mat == "head":  # tip, barbs and socket
            outline = [outline[i] for i in (0, 3, 6, 7, 10)]
        elif len(outline) > 20:
            outline = [outline[0], *outline[1:-1:4], outline[-1]]
        super().twin_plate(mat, outline, thick, m)
        if mat != "head":  # hidden behind frame and planks
            self.out[-1].scale = .3

    def twin_brick(self, mat, size, m, narrow=1.0, **_):
        w, d, h = size
        if mat in ("rack", "leaf"):  # a hair apart, no flicker
            k = 1 - .008 * (len(self.out) % 5)
            w, d = w * k, d * k
        verts = [m @ Vector((x * w * (1 - (narrow - 1) * z), y * d, z * h)) for z in (-.5, .5) for x, y in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
        if mat == "ramp":  # the threshold ends where the ramp begins, at its worn height
            for i, up in ((2, 0), (3, 0), (6, -.03), (7, -.03)):
                verts[i] += m.to_3x3() @ Vector((0, .05, up))
        faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(0, 1, 2, 3), (7, 6, 5, 4)]
        self.add(self.sample("brick", mat, *armory.tower_pieces.size(w, d, h), round(narrow, 2), n={"cream": 8, "leaf": 10}.get(mat, 3)), mat, verts, faces)


def concept(stage=3, media=""):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(stage), "none", "none", str(media), "1"]
    ST = module("workshop_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    return ST


WHOLE = []  # every detailed object of the finished building
CLOSED = {}  # the turned walls before their window was cut


def group(part):
    return part if part in ("works", "crane", "stock") else "racks" if part.startswith("rack") else "wall"


def load(site=True):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    ST = concept()
    T, scene = ST.T, bpy.context.scene
    m = Maker(ST)
    ST.C.build()
    for name, tint in CLAYS.items():
        ST.Y.over(T.M[name], "MULTIPLY", tint)
    # A black metal gives back no light at all: the dark of the chimneys needs no material of its own.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    whole = [o for o in scene.objects if o.type == "MESH"]
    for o in whole:  # a ribbon seen from behind would shade the picture black: give it two sides
        if site and o.name.startswith("curls"):
            k = o.modifiers.new("two sides", "SOLIDIFY")
            k.thickness, k.offset = .006, 0
    WHOLE[:] = whole
    CLOSED.update(m.closed)
    finished = m.finished = m.out
    for p in finished:
        p.name = getattr(p, "name", "")
        for v in p.verts:
            v.z = max(v.z, 0)
    stages, hidden = {3: finished}, list(whole)
    for stage in (1, 2) if site else ():
        ST.STAGE = ST.A.STAGE = ST.S.STAGE = m.stage = stage
        m.out = []
        put_away(scene)
        copies = {}
        for o in whole:
            c = copies[o] = o.copy()
            if o["part"] == "drum":  # stages.py cuts the whole wall
                c.data = m.closed[o].copy()
            scene.collection.objects.link(c)
        m.original = {c: o for o, c in copies.items()}
        random.seed(429)
        waits = ST.unfinished()
        floor = next(c for o, c in copies.items() if o.name.startswith("floor"))
        m.scattered(floor, [o for o in scene.objects if o["part"] == "floor"])
        T.PART = "works"
        (ST.works_1 if stage == 1 else ST.works_2)()
        ST.placed(ST.CRANE, ST.S.crane)
        ST.stock(waits)
        for p in list(m.out):
            host = getattr(p, "host", p.high[0])
            if alive(host):
                p.part, p.matrix_world = host["part"], host.matrix_world.copy()
            else:
                m.out.remove(p)
        for p in finished:
            c = copies[p.high[0]]
            if p.name == "floor" or p.part == "drum" or not alive(c):
                continue
            q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
            q.part, q.matrix_world = c["part"], c.matrix_world.copy()
            m.out.append(q)
        hidden += [o for o in scene.objects if o is floor or o not in copies.values()]
        for c in copies.values():
            if alive(c) and c is not floor:
                bpy.data.objects.remove(c)
        stages[stage] = m.out
    put_away(scene)
    seen = set()
    for o in hidden:
        scene.collection.objects.link(o)
        if o.data not in seen:  # the floor is there twice
            look_out(o)
        seen.add(o.data)
    for pieces in stages.values():
        for p in pieces:
            p.group = group(p.part)
    return stages, T.M
