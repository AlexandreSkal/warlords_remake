"""Every piece of the Dwarf Brewery and its building site, detailed and light (T478).

`load()` runs the solid of the approved views (art/concepts/dwarves/brewery/stages/stages.py) once, takes it down to
each stage as that script does, and makes a light twin of every shape. Works as the Workshop (../workshop/pieces.py) and
the Armory (../armory/pieces.py), whose timber, ropes and heaps are used here. New here: roofs whose shingles share some pictures,
clay walls with openings that are cut at any height, and wide round surfaces drawn as fans in a few sheets.
A Piece has a group (wall, props, works, crane, stock) and a chart, its place on the picture. A wall under work keeps
the place of the finished one. character.py builds in units of its own: twins are made in those and then FIT times as
large, in metres. Front -Y, up +Z, ground 0.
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


armory = module("armory_pieces", HERE.parent / "armory/pieces.py")
Piece, ROOT, UPWARD, alive, put_away = armory.Piece, armory.ROOT, armory.UPWARD, armory.alive, armory.put_away
CONCEPT = ROOT / "art/concepts/dwarves/brewery"
TEAM = ("arch",)  # blue as approved: the game dyes it
CLAYS = {"ochre": (.61, .60, .60), "golden": (1.20, 1.18, 1.14)}  # tint of the materials whose relief is deeper than a normal picture can shade
UP = Vector((0, 0, 1))
SECTORS, TILES = 3, 48  # sheets of the hall wall and its inside: one would be 34 m long on the picture; shingles of a roof with a picture
STEP = .11  # a wall whose top changes more than this from one column to the next has an upright end there
# Turned shapes: columns, rows of the profile.
TURNED = {"bed": (36, [0, 1, 2]), "hollow": (24, [0, 1, 2]), "core": (18, [0, 1]), "collar": (10, [1, 2, 3]), "head": (8, [0, 3, 6, 8, 10]),
          "bolt": (6, [2, 3, 5, 7]), "post": (6, [1, 3, 4, 6]), "knob": (6, [8, 16, 24, 32, 40]), "ball": (8, [4, 12, 20, 28, 40])}
SKIP = ("belt", "cap", "roof", "soffit", "rose", "lid", "hoop")  # under others, or drawn on them


def corners(p):
    """The faces of a piece as it stands: a mirrored one is wound the other way."""
    return [tuple(reversed(f)) for f in p.faces] if p.matrix_world.determinant() < 0 else p.faces


def look_out(o):
    kind, polys = o.name.split(".")[0], o.data.polygons
    total = sum(p.area for p in polys) or 1
    middle = sum((p.center * p.area for p in polys), Vector()) / total
    if kind == "reveal":  # its edge looks into the opening
        side = sum(p.normal.dot(middle - p.center) * p.area for p in polys)
    elif kind == "hollow" or sum(abs(p.normal.z) * p.area for p in polys) > .98 * total:
        side = sum(p.normal.z * p.area for p in polys)
    else:
        return armory.look_out(o)
    if side < 0:
        o.data.flip_normals()


class Skin:
    """A clay wall: its grid of points, the columns and rows its twin keeps, and its openings."""

    def __init__(self, part, grid, cols, rows, holes, sectors, slope):
        self.part, self.g, self.cols, self.rows, self.holes, self.sectors = part, grid, cols, rows, holes, sectors
        self.slope = slope  # how much narrower it gets for each metre up its side: 0 is a pipe
        self.k = .5 * (1 + 1 / math.cos(math.pi / len(cols)))

    def flat(self, a, run):
        """The drawing: rolled out like a cone, metres."""
        if not self.slope:
            return a * self.g.wide, run
        far = self.g.wide / self.slope - run
        return far * math.sin(a * self.slope), -far * math.cos(a * self.slope)

    def ends(self):
        return [round(i * self.g.seg / self.sectors) for i in range(self.sectors + 1)]


class Maker(armory.Maker):
    def __init__(self, ST):
        self.ST, self.A, self.C, self.S, self.Y, self.T, self.P = ST, ST.A, ST.C, ST.S, ST.Y, ST.T, ST.P
        self.site, self.depth, self.made, self.out, self.count, self.stage = vars(self.S), 0, [], [], {}, 3
        self.walls, self.skins, self.tiles, self.cask, self.leaves, self.stack = {}, {}, {}, None, [], []
        real = self.Y.mesh

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth:
                if name == "fresh":
                    self.fresh(o, mat)
                elif name in ("sill", "reveal"):
                    getattr(self, name)(o, mat)
                elif name.split(".")[0] == "wall":  # Blender numbers the copies
                    self.raised(o, [Vector(v) for v in verts], mat)
            return o
        self.Y.mesh = self.T.mesh = mesh
        for name in ("turned", "window", "brick", "plate", "rod"):
            self.wrap(vars(self.Y), name)
        self.wrap(vars(self.C.F), "round_bar")
        self.wrap(vars(self.P), "cushion")
        self.wrap(vars(self.P), "shingles")
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        for m in (self.A, ST):  # they keep names of their own for these two
            m.bar, m.pole = self.S.bar, self.S.pole
        cut = self.C.cut_where

        def cut_where(o, gone):  # stages.py builds the whole wall again: keep it as it was
            self.walls[o] = o.data.copy(), o["part"], gone
            cut(o, gone)
        self.C.cut_where = cut_where

    # ------------------------------------------------------------ clay walls
    def skin(self, o, profile, seg, m):
        C, part = self.C, self.T.PART
        g = armory.Grid(o, profile, seg, m, True)
        at = lambda deg: (deg + 180) / 360 * seg  # noqa: E731
        if part == "turret-wall":
            return Skin(part, g, [round(i * seg / 16) for i in range(17)], [0, 1.4, 2.7, 4.12], [], 1, 0)
        almond = lambda c: math.sqrt(1 - min(1, abs(c)) ** (1 / .85))  # noqa: E731
        holes, near = [], set()
        if part == "hall-wall":
            count, rows, sectors, slope = 60, [0, .5, .98, 1.55, 2.12, 2.6, 3.02, 3.46], SECTORS, .45
            for deg, z in C.WINDOWS:
                lean = math.atan(C.slant(z))
                half = .2376 / C.radius(z) / math.tau * seg
                holes.append({round(at(deg) + c * half): {2: z - .64 * math.cos(lean) * almond(c), 3: z, 4: z + .64 * math.cos(lean) * almond(c)} for c in (-1, -.6, 0, .6, 1)})
            half, door = .262 / math.tau * seg, {}
            for c in (-1, -.94, -.78, -.42, 0, .42, .78, .94, 1):
                z = (C.SPRING + (C.RISE + .12) * math.sqrt(1 - c * c)) * math.cos(C.LEAN)
                door[round(at(C.DOOR) + c * half)] = {4: z, 5: max(2.6, z + .04), 6: max(3.02, z + .08), "door": True}
            holes.append(door)
        else:
            count, rows, sectors, slope = 36, [0, 1.3, 2.3, 3.1, 3.8, 4.75, 5.2], 1, 0
            for deg, z, h, w, j in ((-12, 4.42, .84, .40, 4), (28, 3.45, .86, .40, 3)):
                half = w * .36 / 1.67 / math.tau * seg
                holes.append({round(at(deg) + c * half): {j: z - .4 * h * almond(c), j + 1: z + .4 * h * almond(c)} for c in (-1, -.55, 0, .55, 1)})
        for h in [h for h in holes if "door" not in next(iter(h.values()))]:  # keeps the shade of the frame near it
            mid, far = (min(h) + max(h)) / 2, max(h) - min(h)
            near |= {round(mid - far * .85), round(mid + far * .85)}
        cols = {round(i * seg / count) for i in range(count + 1)} | {round(i * seg / sectors) for i in range(sectors + 1)}
        cols = {i for i in cols if not any(2 * min(h) - max(h) < i < 2 * max(h) - min(h) for h in holes if "door" not in next(iter(h.values()))) and not any(min(h) - 4 < i < max(h) + 4 for h in holes)} | near | {i for h in holes for i in h}
        return Skin(part, g, sorted(cols), rows, holes, sectors, slope)

    def outside(self, s, mat, cols, heights, gone, high=None):
        """Sheets of the outer face. heights[col] = z of every row; gone(column pair, row): no wall there."""
        for n, (low, end) in enumerate(zip(s.ends(), s.ends()[1:])):
            pick = [i for i in cols if low <= i <= end]
            verts, flat, m = [], [], len(s.rows)
            for i in pick:
                for z in heights[i]:
                    v, run = s.g.between(s.g.height(i, z), i, s.k)
                    v.z = max(v.z, 0)
                    verts.append(v)
                    flat.append(s.flat(s.g.angle(i), run))
            faces = [(a * m + j, (a + 1) * m + j, (a + 1) * m + j + 1, a * m + j + 1) for a in range(len(pick) - 1) for j in range(m - 1) if not gone(pick[a], pick[a + 1], j)]
            axis = s.g.m.translation
            faces = [t for a, b, c, d in faces for t in ((a, b, c), (a, c, d))]  # cut the same way in the bake and in the game
            p = self.add((s.part, n), mat, verts, faces, high, flat, away=lambda c: Vector((c.x - axis.x, c.y - axis.y, 0)))
            if p:
                p.name = "wall"

    def through(self, s, i, j, r):
        """Is the face between columns i and j over row r in an opening?"""
        for h in s.holes:
            if i in h and j in h:
                return r <= 3 if "door" in h[i] else min(h[i]) <= r < max(h[i])
        return False

    def finished(self, o, profile, mat, m, seg):
        s = self.skins[self.T.PART] = self.skin(o, profile, seg, m)
        at = {i: z for h in s.holes for i, z in h.items()}
        self.outside(s, mat, s.cols, {i: [at.get(i, {}).get(r, z) for r, z in enumerate(s.rows)] for i in s.cols}, lambda i, j, r: self.through(s, i, j, r))

    def raised(self, o, co, mat):
        """The wall of a stage as raise_wall() has made it: outside as finished, rough top, inside."""
        self.around = []
        ST, C, part = self.ST, self.C, self.T.PART
        s, thick, top = self.skins[part], ST.THICK[part], ST.wall_top(part)
        seg, home, radius = s.g.seg, ST.AXIS[part], ST.RADIUS[part]
        tops = [top(s.g.angle(i % seg)) for i in range(seg + 1)]
        m, whole = len(co) // (seg + 1), self.stage == 2 and part == "hall-wall"
        down = round(max(tops[:-1]) / .035) if thick else 0
        lip = m - down - 12  # first row of the rough top
        inside = lambda v: part == "hall-wall" and (v - C.TOWER).xy.length < ST.tower_radius(v.z) - .22  # noqa: E731
        cols, holes = set(s.cols), s.holes
        door = next((h for h in holes if "door" in next(iter(h.values()))), {})
        if part == "hall-wall":  # where it goes into the tower
            d = C.TOWER - C.HOME
            mid = (math.atan2(d.x, -d.y) + math.pi) / math.tau * seg
            cols |= {round(mid + q * k) for q in (-1, 1) for k in range(44, 84, 7)}
        if self.stage == 1:
            cols |= {j for i in range(seg) if abs(tops[i + 1] - tops[i]) > STEP for j in (i, i + 1)}
        cols = sorted(cols)
        live = [h for h in holes if self.stage == 2 and max(z for i in h.values() for r, z in i.items() if r != "door") < min(tops)]
        at = {i: z for h in live for i, z in h.items()}
        if self.stage == 1:  # nothing over the sill at the door
            closed = lambda i, j: bool(door) and min(tops[i], tops[j]) < .2  # noqa: E731
        else:
            closed = lambda i, j: False  # noqa: E731
        heights = {i: [min(tops[i] - .012, at.get(i, {}).get(r, z)) for r, z in enumerate(s.rows)] for i in cols}
        for i in cols:
            heights[i][-1] = tops[i] - .012
        jump = lambda i, j: j - i == 1 and abs(tops[i] - tops[j]) > STEP  # noqa: E731

        def middle(i, j, z):
            return home + self.T.around((s.g.angle(i) + s.g.angle(j)) / 2, radius(z), z)
        open_ = lambda i, j, r: any(i in h and j in h for h in live) and self.through(s, i, j, r)  # noqa: E731
        self.outside(s, mat, cols, heights, lambda i, j, r: closed(i, j) or open_(i, j, r) or inside(middle(i, j, (heights[i][r] + heights[i][r + 1]) / 2)), [o])
        edge = {i: s.g.between(s.g.height(i, tops[i] - .012), i, s.k)[0] for i in cols}
        name = f"{part}-{self.stage}"
        if not thick:
            n = [i for i in cols if i < seg]
            verts = [co[lip + 11], *(co[i * m + lip + 6] for i in n), *(edge[i] for i in n)]
            k = len(n)
            faces = [(0, 1 + a, 1 + (a + 1) % k) for a in range(k)] + [(1 + a, 1 + k + a, 1 + k + (a + 1) % k, 1 + (a + 1) % k) for a in range(k)]
            self.add(f"{name}-top", mat, verts, faces, [o], [(v.x, v.y) for v in verts], away=UPWARD)
            return
        ring = {i: [edge[i], co[i * m + lip + 5], co[i * m + lip + 10]] for i in cols}
        parts, run = [], [cols[0]]
        for i, j in zip(cols, cols[1:]):
            if jump(i, j) or closed(i, j) or j in s.ends() and s.sectors > 1:
                if j in s.ends() and not jump(i, j) and not closed(i, j):
                    run.append(j)
                parts.append(run)
                run = [j]
                if jump(i, j):
                    low, high = sorted((i, j), key=lambda q: tops[q])
                    foot = max(tops[low] - .06, .02)
                    turn = 0 if min(tops[i], tops[j]) < .2 else s.g.angle(low) - s.g.angle(high)
                    lie, seen = Matrix.Rotation(turn, 3, "Z"), sorted({foot, *(z for z in heights[high] if foot < z)})
                    verts, w = list(ring[high]), 3
                    for z in reversed(seen):  # follows the lean of the wall
                        out = s.g.between(s.g.height(high, z), high, s.k)[0]
                        deep = home + self.T.around(s.g.angle(high), radius(z) - thick, z)
                        line = ring[high] if z == seen[-1] else [out, out.lerp(deep, .5), deep]
                        verts += [home + lie @ (v - home) for v in line]
                    way = home + self.T.around(s.g.angle(low), 1, 0) - (home + self.T.around(s.g.angle(high), 1, 0))
                    self.add(f"{name}-step-{i}", mat, verts, [(y * 3 + q, y * 3 + 3 + q, y * 3 + 4 + q, y * 3 + 1 + q) for y in range(len(seen)) for q in range(2)], [o],
                             [((v - home).xy.length, v.z + (.03 if y < 3 else 0)) for y, v in enumerate(verts)], away=lambda c, way=way: way)
            else:
                run.append(j)
        parts.append(run)
        wide, run = [], [cols[0]]
        for i, j in zip(cols, cols[1:]):
            if closed(i, j):
                wide.append(run)
                run = [j]
            else:
                run.append(j)
                if s.sectors > 1 and j in s.ends():
                    wide.append(run)
                    run = [j]
        wide.append(run)
        for n, part_ in enumerate(p for p in parts if len(p) > 1):
            verts = [v for i in part_ for v in ring[i]]
            faces = [(q * 3 + r, q * 3 + 3 + r, q * 3 + 4 + r, q * 3 + 1 + r) for q in range(len(part_) - 1) for r in range(2)]
            self.add(f"{name}-top-{n}", mat, verts, [f for f in faces if not inside(sum((verts[i] for i in f), Vector()) / 4)], [o], [(v.x, v.y) for v in verts], away=UPWARD)
        for n, part_ in enumerate(p for p in wide if len(p) > 1):
            # The inside; the openings go down on their way in, as the wall leans.
            slope = (lambda z: C.slant(z)) if part == "hall-wall" else (lambda z: 0)

            def back(i, z):
                q = s_low = 0
                deg = C.LEAN if i in door else math.atan(slope(1.55))
                for q in (k * .01 for k in range(100)):
                    s_low = z - q * math.sin(deg)
                    if radius(z) - q * math.cos(deg) <= radius(max(0, s_low)) - thick:
                        break
                return s_low
            floor = .03 if part == "hall-wall" else (1.0 if self.stage == 1 else 1.85)
            some = [i for k, i in enumerate(part_) if i in at or k in (0, len(part_) - 1) or k % 2 == 0 or self.stage == 1]
            some = sorted({*some, *(i for i in part_ if inside(co[i * m + lip + 10]))})
            verts, flat, faces = [], [], []
            if live:
                r0 = [r for r in next(iter(live[0].values())) if r != "door"]
                rows = [0] + ([2, 4, 5] if whole else r0)
            else:
                rows = [0]
            for i in some:
                zs = []
                for r in rows:
                    z = at.get(i, {}).get(r)
                    zs.append(floor if r == 0 else back(i, z) if z is not None else s.rows[r] - (.25 if whole and r < 5 else 0))
                zs = [min(z, tops[i] - .1) for z in zs]
                for z in zs:
                    verts.append(home + self.T.around(s.g.angle(i), radius(z) - thick, z))
                    flat.append((s.g.angle(i) * (radius(0) - thick), z))
                verts.append(ring[i][2])
                flat.append((s.g.angle(i) * (radius(0) - thick), tops[i]))
            w = len(rows) + 1
            for a, (i, j) in enumerate(zip(some, some[1:])):
                hole = next((h for h in live if i in h and j in h), None)
                for r in range(w - 1):
                    if hole and (r < rows.index(4) if hole is door else rows[r] == min(hole[i])):
                        continue
                    f = (a * w + r, (a + 1) * w + r, (a + 1) * w + r + 1, a * w + r + 1)
                    if not inside(sum((verts[q] for q in f), Vector()) / 4):
                        faces.append(f)
            q = self.add(f"{name}-in-{n}", mat, verts, faces, [o], flat, away=lambda c: Vector((home.x - c.x, home.y - c.y, 0)))
            if q:
                q.scale = .55
                self.around.append(q)

    def reveal(self, o, mat):
        """The worn edge of an opening, from the outside of the wall to its inside."""
        for p in self.around:  # its lip lies on the inside of the wall
            p.high.append(o)
        co = [v.co.copy() for v in o.data.vertices]
        door = len(co) % 18 == 0 and len(co) // 18 == 119
        m = 18 if door else 16
        n = len(co) // m
        pick = sorted({round(i * (n - 1) / 18) for i in range(19)}) if door else [round(i * n / 10) for i in range(10)]
        rows = (0, 1, 3, 14, 17) if door else (1, 12)
        verts, w, middle = [co[i * m + j] for i in pick for j in rows], len(rows), sum(co, Vector()) / len(co)
        faces = [(a * w + j, (a + 1) % len(pick) * w + j, (a + 1) % len(pick) * w + j + 1, a * w + j + 1) for a in range(len(pick) - door) for j in range(w - 1)]
        self.add(("reveal", "door") if door else self.sample("reveal", self.T.PART, n=2), mat, verts, faces, [o], away=lambda c: middle - c)

    # ------------------------------------------------------------ turned shapes
    def twin_turned(self, name, profile, mat, m, seg, **_):
        o, part = self.made[0], self.T.PART
        if name == "wall":
            return self.finished(o, profile, mat, m, seg)
        if name in ("lid", "hoop"):
            self.cask.high.append(o)
        if name in SKIP:
            if name in ("belt", "cap", "roof") and len(profile) > 3:
                self.lining(name, profile, mat, m)
            return
        if name == "cask":
            return self.barrel(o, m, mat)
        g = armory.Grid(o, profile, seg, m)
        if name == "lip":
            if len(profile) == 2:
                n = 16
                verts = [g.at(0, round(i * seg / n)) for i in range(n)]
                self.add("turret-lid", mat, verts, [tuple(range(n))], away=UPWARD)
                return
            count, rows = 18, [6, 10, 14, 18]
        elif part == "iron-ball" and name == "ball":
            count, rows = 18, [2, 6, 10, 15, 20, 25, 30, 35, 40]
        else:
            count, rows = TURNED[name]
        cols = [round(i * seg / count) for i in range(count + 1)]
        chart = self.sample(name, mat, part if name in ("bolt", "lip", "ball") else "", len(profile), n=3)
        p = self.sheet(chart, mat, g, cols, [[(float(j), None) for j in rows] for _ in cols], .5 * (1 + 1 / math.cos(math.pi / count)))
        if name == "bed":  # its foot in the clay
            for v in p.verts[::3]:
                p.stay = True
                v.xy, v.z = self.C.HOME.xy + (v.xy - self.C.HOME.xy) * .97, v.z - .03
        if name in ("hollow", "core", "bed"):
            p.scale = .4
        if name == "hollow":  # it looks up, at whoever looks in
            p.faces = armory.tower_pieces.outward(p.verts, p.faces, lambda c: UP)

    def barrel(self, o, m, mat):
        r = lambda z: .565 - .135 * abs((z - .56) / .56) ** 2.1  # noqa: E731
        line = [(r(0), 0), (r(.10) + .036, .10), (r(.24), .24), (r(.38) + .038, .38), (r(.55), .55), (r(.72) + .038, .72), (r(.87), .87), (r(1.02) + .036, 1.02), (.415, 1.13), (.37, 1.07)]
        n, k = 14, .5 * (1 + 1 / math.cos(math.pi / 14))
        run = [0.0]
        for a, b in zip(line, line[1:]):
            run.append(run[-1] + math.dist(a, b))
        verts, flat = [], []
        for i in range(n + 1):
            a = math.tau * i / n - math.pi
            for (q, z), f in zip(line, run):
                verts.append(m @ self.T.around(a, q * k, z))
                flat.append((a * .56, f))
        w, axis = len(line), m.translation.copy()
        faces = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(n) for j in range(w - 1)]
        i = self.T.PART
        self.cask = self.add(("cask", i), mat, verts, faces, [o], flat, away=lambda c: Vector((c.x - axis.x, c.y - axis.y, 0)))
        verts = [m @ self.T.around(math.tau * i / n - math.pi, .385 * k, 1.075) for i in range(n)]
        lid = self.add(("lid", i), mat, verts, [tuple(range(n))], [o], [(v.x, v.y) for v in verts], away=UPWARD)
        lid.high = self.cask.high  # one list: hoops and lid come later

    def twin_shingles(self, name, mat, pieces):
        """Every shingle is one face with a cut round end; TILES of each roof have a picture, made from that shingle alone."""
        o, size = self.made[0], 73  # points of one: 6 rows of 9, and its edge
        co, last = [v.co.copy() for v in o.data.vertices], len(pieces) - {"cap": 40, "roof": 27}.get(name, 0)
        assert len(co) == size * len(pieces)
        step = len(pieces) // TILES
        for n in range(len(pieces)):
            q = co[n * size:(n + 1) * size]
            key, verts = n % TILES, [q[i] for i in (0, 45, 47, 51, 53, 8)]
            if (name, key) not in self.tiles:  # spread over the roof, so all sizes are there
                self.tiles[name, key] = self.alone(o, (n * step) * size, size, key), n * step
            high, model = self.tiles[name, key]
            self.tile((name, key), mat, verts, high, co[model * size:(model + 1) * size], n >= last and name != "belt", q)

    def tile(self, chart, mat, verts, high, model, rim, q):
        up = (verts[1] - verts[0]).cross(verts[5] - verts[0])
        flat = self.tile_flat([model[i] for i in (0, 45, 47, 51, 53, 8)])
        p = Piece(chart, mat, verts, armory.tower_pieces.outward(verts, [(0, 1, 2, 3, 4, 5)], lambda c: up if up.z > 0 else -up), [high], flat)
        p.part, p.scale, p.model = self.T.PART, 1.0, [model[i] for i in (0, 45, 47, 51, 53, 8)]
        self.out.append(p)
        if rim:  # the lowest row: its ends are seen from the side
            ends = [q[i] for i in (45, 47, 51, 53)]
            away = ends[1] - q[2]
            thick = (up if up.z > 0 else -up).normalized() * .045
            up_ = [(x, y + .045) for x, y in flat[1:5]]  # drawn with the wood just above its end
            self.add(chart, mat, [*ends, *(v - thick for v in ends)], [(i, i + 1, 5 + i, 4 + i) for i in range(3)], [high], [*flat[1:5], *up_], away=lambda c: away).scale = 1.0

    @staticmethod
    def tile_flat(v):
        """Drawn in its own plane."""
        x = (v[5] - v[0]).normalized()
        y = (v[2] - v[0]) - x * (v[2] - v[0]).dot(x)
        y.normalize()
        return [((q - v[0]).dot(x), -(q - v[0]).dot(y)) for q in v]

    def alone(self, o, first, size, key):
        """One shingle of the many as an object of its own, with all its values."""
        me = bpy.data.meshes.new("tile")
        faces = [[i - first for i in p.vertices] for p in o.data.polygons[(first // size) * self.per(o, size):(first // size + 1) * self.per(o, size)]]
        me.from_pydata([v.co for v in o.data.vertices[first:first + size]], [], faces)
        for a in o.data.attributes:
            if a.domain == "POINT" and a.name != "position" and not a.name.startswith(".") and a.data_type in ("FLOAT", "FLOAT_VECTOR"):
                new, k = me.attributes.new(a.name, a.data_type, "POINT"), "vector" if a.data_type == "FLOAT_VECTOR" else "value"
                for i in range(size):
                    setattr(new.data[i], k, getattr(a.data[first + i], k))
        me.materials.append(o.data.materials[0])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(40))
        new = bpy.data.objects.new("tile", me)
        bpy.context.scene.collection.objects.link(new)
        new["part"] = "sample"
        return new

    @staticmethod
    def per(o, size):
        return len(o.data.polygons) * size // len(o.data.vertices)

    def lining(self, name, profile, mat, m):
        """The dark under the shingles, seen where three of them meet."""
        n, pick = 24, [profile[round(i * (len(profile) - 1) / 5)] for i in range(6)]
        k = .5 * (1 + 1 / math.cos(math.pi / n))
        verts = [m @ self.T.around(math.tau * i / n, max(.01, r * k - .01), z) for r, z in pick for i in range(n)]
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)]
        axis = m.translation.copy()
        self.add(("lining", name), mat, verts, faces, away=lambda c: Vector((c.x - axis.x, c.y - axis.y, .3))).stay = True

    # ------------------------------------------------------------ stones, door, small things
    def twin_window(self, p, out, **_):
        super().twin_window(p, out)
        out = out.normalized()
        if self.T.PART == "tower-window-blind":  # filled with clay: a picture of its own
            self.out[-1].chart = "slot-blind"
        for v in self.out[-1].verts:  # a little over the clay
            v += out * .028

    def twin_cushion(self, mat, c, size, turn, e):
        """A pillow: eight sides, a smaller top; its under side is never seen."""
        w, d, h = (q / 2 for q in size)
        m = Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        plan = [(-.72, -1), (.72, -1), (1, -.66), (1, .66), (.72, 1), (-.72, 1), (-1, .66), (-1, -.66)]
        verts = [m @ Vector((x * w * .93, y * d * .93, -h)) for x, y in plan] + [m @ Vector((x * w * .99, y * d * .99, h * .52)) for x, y in plan]
        verts += [m @ Vector((x * w * .80, y * d * .78, h * .97)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        faces = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [(8, 9, 17, 16), (9, 10, 17), (10, 11, 18, 17), (11, 12, 18), (12, 13, 19, 18), (13, 14, 19), (14, 15, 16, 19), (15, 8, 16), (16, 17, 18, 19)]
        self.add(self.sample("cushion", n=9), mat, verts, faces, away=None if False else (lambda q: q - Vector(c)))

    def twin_plate(self, mat, outline, thick, m, **_):
        C = self.C
        if self.T.PART != "door":
            return super().twin_plate(mat, outline, thick, m)
        if mat == "black":  # the dark behind door and stones
            line = [((C.HALF + .22) * math.cos(math.pi * i / 12), C.SPRING + (C.RISE + .22) * math.sin(math.pi * i / 12)) for i in range(13)] + [(-C.HALF - .22, 0), (C.HALF + .22, 0)]
            verts, fore = [m @ Vector((x, -thick / 2, z)) for x, z in line], C.FORE
            self.add("behind", mat, verts, [tuple(range(len(line)))], away=lambda c: fore).stay = True
        self.leaves += self.made
        if len(self.leaves) < 11:
            return
        # Ten planks are one board with one picture.
        n = 12
        xs = [-C.HALF * math.cos(math.pi * i / n) for i in range(n + 1)]
        outline = [(x, C.arch(x) - .02) for x in xs] + [(C.HALF - .02, -.05), (-C.HALF + .02, -.05)]
        m, k = self.Y.basis(C.door_at(0, 0, 0), C.axes(C.DOOR)[0], C.HIGH), len(outline)
        verts = [m @ Vector((x, y, z)) for y in (-.062, .055) for x, z in outline]
        faces = [tuple(range(k)), tuple(reversed(range(k, 2 * k)))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]
        self.add("leaves", mat, verts, faces, self.leaves[1:] + self.leaves[:1], smooth=False)

    def twin_brick(self, mat, size, m, narrow=1.0, **_):
        w, d, h = size
        if mat != "arch":
            k = 1 - .008 * (len(self.out) % 5)  # a hair apart, no flicker
            w, d = w * k, d * k
            verts = [m @ Vector((x * w, y * d, z * h)) for z in (-.5, .5) for x, y in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
            faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(0, 1, 2, 3), (7, 6, 5, 4)]
            self.add(self.sample("brick", mat, *armory.size(w, d, h)), mat, verts, faces)
            return
        c, verts = .05, []
        for z in (-.5, .5):
            s = 1 - (narrow - 1) * -z * 1.0 if narrow != 1 else 1
            verts += [m @ Vector((x * s, y, z * h * (.90 if y < c - d / 2 - 1e-6 else 1))) for x, y in ((-w / 2, d / 2), (w / 2, d / 2), (w / 2, c - d / 2), (w / 2 - c, -d / 2), (c - w / 2, -d / 2), (-w / 2, c - d / 2))]
        faces = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6)), tuple(range(11, 5, -1))]
        self.add(self.sample("arch", n=16), mat, verts, faces)

    def twin_round_bar(self, mat, pts, r, **_):
        """The ring of a knocker."""
        middle, pts = sum(pts, Vector()) / len(pts), pts[::4]
        n, verts = len(pts), []
        for i, p in enumerate(pts):
            out = (p - middle).normalized()
            side = out.cross(pts[(i + 1) % n] - pts[i - 1]).normalized()
            verts += [p + (out * math.cos(a) + side * math.sin(a)) * r * 1.2 for a in (math.tau * q / 4 for q in range(4))]
        faces = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) % n * 4 + (k + 1) % 4, (i + 1) % n * 4 + k) for i in range(n) for k in range(4)]
        self.add(self.sample("ring", n=1), mat, verts, faces)

    def sill(self, o, mat):
        k, co = 20, [v.co.copy() for v in o.data.vertices]
        n, cols = len(co) // k, (0, 3, 14, 26, 38, 45, 52, 64, 76, 87, 90)
        rows = (0, 1, 9, 15, 17, 19)
        assert n == 91, (len(co), k)
        verts = [co[i * k + j] for i in cols for j in rows]
        w = len(rows)
        faces = [(a * w + j, (a + 1) * w + j, (a + 1) * w + j + 1, a * w + j + 1) for a in range(len(cols) - 1) for j in range(w - 1)]
        faces += [tuple(range(w)), tuple(reversed(range((len(cols) - 1) * w, len(cols) * w)))]
        middle = sum(co, Vector()) / len(co)
        middle.z = -1
        self.add("sill", mat, verts, faces, [o], away=lambda c: c - middle)

    def twin_bar(self, mat, a, b, w, t, across, rough, tone):
        if mat != "golden":
            return super().twin_bar(mat, a, b, w, t, across, rough, tone)
        self.stack.append((self.made[0], Vector(a), Vector(b)))
        if len(self.stack) < 8:
            return
        # Eight shingles on each other are one box with their picture.
        mid = sum((p + q for _, p, q in self.stack), Vector()) / 16
        z0, z1 = self.stack[0][1].z - .027, self.stack[-1][1].z + .027
        verts = [Vector((mid.x + x * .178, mid.y + y * .262, z)) for z in (z0, z1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(3, 2, 1, 0), (4, 5, 6, 7)]
        self.add(self.sample("golden", n=5), mat, verts, faces, [o for o, *_ in self.stack], smooth=False)
        self.stack = []

    def twin_disc(self, mat, z, r, rough):
        super().twin_disc(mat, z, r * (1.03 if r > 3 else 1), rough)
        self.out[-1].chart, self.out[-1].scale = "floor", .5


def concept(stage=3, media=""):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(stage), "none", "none", str(media), "1"]
    ST = module("brewery_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    return ST


WHOLE = []  # every detailed object of the finished building
WALLS = {}  # wall: its points before the openings were cut, in units of character.py; part; openings
FIT = .85


def group(part):
    return part if part in ("works", "crane", "stock") else "props" if part.startswith(("barrel", "rail")) else "wall"


def fit(pieces, objects):
    for p in pieces:
        p.verts = [v * FIT for v in p.verts]
        if hasattr(p, "model"):
            p.model = [v * FIT for v in p.model]
    for o in objects:
        o.data.transform(Matrix.Scale(FIT, 4))


def load(site=True):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    ST = concept()
    T, scene = ST.T, bpy.context.scene
    assert ST.FIT == FIT
    m = Maker(ST)
    ST.C.build()
    for name, tint in CLAYS.items():
        if name == "golden" and not site:  # the high detail shingles have their relief and need no more light
            continue
        ST.Y.over(T.M[name], "MULTIPLY", tint)
    # A black metal gives back no light at all: the slot of a window needs no material of its own.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    whole = [o for o in scene.objects if o.type == "MESH" and o["part"] != "sample"]
    samples = [o for o in scene.objects if o.type == "MESH" and o["part"] == "sample"]
    WHOLE[:] = whole
    WALLS.update(m.walls)
    finished = m.out
    fit(finished, [])
    for p in finished:
        for v in p.verts:
            v.z = max(v.z, 0)
    stages, hidden = {3: finished}, whole + samples
    for stage in (1, 2) if site else ():
        ST.STAGE = ST.A.STAGE = ST.S.STAGE = m.stage = stage
        m.out = []
        put_away(scene)
        copies = {}
        for o in whole:
            if o in m.walls:
                continue
            c = copies[o] = o.copy()
            scene.collection.objects.link(c)
        old = set(scene.objects)
        for o, (data, part, gone) in m.walls.items():
            c = bpy.data.objects.new("wall", data.copy())
            scene.collection.objects.link(c)
            c["part"] = T.PART = part
            ST.openings(c, gone)
        fit(m.out, [o for o in scene.objects if o not in old])
        random.seed(472)
        waits = ST.unfinished()
        ST.placed(Matrix.Scale(FIT, 4), ST.new_parts)

        def works():
            T.PART = "works"
            (ST.works_1 if stage == 1 else ST.works_2)()
        ST.placed(Matrix.Scale(FIT, 4), works)
        ST.placed(ST.CRANE, ST.S.crane)
        ST.stock(waits)
        bpy.context.view_layer.update()
        for p in list(m.out):
            host = p.high[0]
            if alive(host):
                p.part, p.matrix_world = host["part"], host.matrix_world.copy()
            else:
                m.out.remove(p)
        for p in finished:
            c = copies.get(p.high[0])
            if c is None or not alive(c):
                continue
            q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
            q.part, q.matrix_world = c["part"], c.matrix_world.copy()
            m.out.append(q)
        mine = set(copies.values())
        hidden += [o for o in scene.objects if o not in mine]
        for c in mine:
            if alive(c):
                bpy.data.objects.remove(c)
        stages[stage] = m.out
    put_away(scene)
    for o in hidden:
        scene.collection.objects.link(o)
        look_out(o)
    for pieces in stages.values():
        for p in pieces:
            p.group = group(p.part)
    return stages, T.M
