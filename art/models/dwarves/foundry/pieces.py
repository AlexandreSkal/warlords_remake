"""Every piece of the Dwarf Foundry and its building site, detailed and light (T434).

`load()` runs the solid of the approved views (art/concepts/dwarves/foundry/stages/stages.py) once, takes it down to
each stage as that script does, and makes a light twin of every shape. Works as the Armory (../armory/pieces.py),
whose walls, timber, ropes and heaps are used here; `clip` is the Citadel's. New here: the crag, one mesh made light
by joining points, drawn in flat sheets; the wheel, the saw blade and pieces that are set in place mirrored.
A Piece has a group (wall, works, crane, stock) and a chart, its place on the picture. Whatever is cut (drum, crag)
keeps the place of the finished one. Metres, front -Y, up +Z, ground 0.
"""
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


citadel = module("citadel_pieces", HERE.parent / "citadel-wbc2/pieces.py")
armory = citadel.armory
Piece, Grid, ROOT, UPWARD, alive, put_away, look_out = armory.Piece, armory.Grid, armory.ROOT, armory.UPWARD, armory.alive, armory.put_away, armory.look_out
CONCEPT = ROOT / "art/concepts/dwarves/foundry"
TEAM = ("paint",)  # blue as approved: the game dyes it
# The relief is deeper than a normal picture can shade: measured on the approved front.
CLAYS = {"furnace": (.655, .65, .65), "roll": (1, 1, 1), "crag": (.80, .80, .80)}
CRAG = 3000                    # triangles of the whole crag
CUT = 2.95                     # rock() of stages.py keeps the crag this far from the middle of the drum
PRESS = 1.9                    # and presses it down above this height in stage 1
SHEETS = HERE / "crag.json"
# name of a turned shape: columns, rows of its profile
TURNED = {"axle": (20, [0, 1, 3, 4, 6]), "hub": (20, [1, 2, 3, 5, 6, 7, 8, 9, 11]), "shaft": (16, [0, 1, 3, 4, 5, 7]), "nut": (12, [0, 2, 3, 5, 6]), "ring": (48, [0, 1, 9, 17, 18])}


def corners(p):
    """The faces of a piece as it stands: a mirrored one is wound the other way."""
    return [tuple(reversed(f)) for f in p.faces] if p.matrix_world.determinant() < 0 else p.faces


class Maker(armory.Maker):
    def __init__(self, ST):
        self.ST, self.A, self.C, self.S, self.Y, self.T = ST, ST.A, ST.C, ST.S, ST.Y, ST.T
        self.site, self.depth, self.made, self.out, self.count, self.stage = vars(self.S), 0, [], [], {}, 3
        self.D = Vector(self.C.D)
        real = self.Y.mesh

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth and name in ("fresh", "blade", "boulder"):
                getattr(self, name)(o, mat)
            return o
        self.Y.mesh = self.T.mesh = mesh
        for name in ("turned", "brick", "plate", "rivets"):
            self.wrap(vars(self.Y), name)
        for name in ("round_bar", "rock"):
            self.wrap(vars(self.C), name)
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        for m in (self.A, ST):  # they keep names of their own for these two
            m.bar, m.pole = self.S.bar, self.S.pole
        self.wrap(vars(self.A), "cut")

    # ------------------------------------------------------------ the building
    def twin_turned(self, name, profile, mat, m, seg, **_):
        o, part = self.made[0], self.T.PART
        g = Grid(o, profile, seg, m, name == "wall")
        if name == "dome":
            return self.dome(o, profile, mat, m, seg)
        if name == "hole":
            verts = [g.at(0, round(i * seg / 12)) for i in range(12)]
            return self.add("hole", mat, verts, [tuple(range(12))], away=lambda c: self.C.U)
        if name == "wall":
            count, rows = 60, [round(z / 4 * 330) for z in (0, .7, 1.3, 1.9, 2.5, 3.1, 3.6, 4)]
        elif name == "roll":
            count, rows = 60, [4, 10, 16, 22, 28, 34, 40]
        else:
            count, rows = TURNED[name]
        self.sheet_of((name, part), mat, g, seg, count, rows).name = name
        if part == "drum":
            self.source = self.out[-1]
        if part == "upper-rim":  # its inside shows while the drum has no dome
            self.sheet_of((name, part, "in"), mat, g, seg, 30, [40, 47, 54, 61, 68]).scale = .7
            self.out[-1].faces = armory.tower_pieces.outward(self.out[-1].verts, self.out[-1].faces, lambda c: self.D - Vector((c.x, c.y, 0)))

    def sheet_of(self, chart, mat, g, seg, count, rows):
        cols, k = [round(i * seg / count) for i in range(count + 1)], .5 * (1 + 1 / math.cos(math.pi / count))
        p = self.sheet(chart, mat, g, cols, [[(float(j), None) for j in rows] for _ in cols], k)
        p.grid, p.cols, p.rows, p.k = g, cols, rows, k
        return p

    def dome(self, o, profile, mat, m, seg):
        count, n = 56, 10
        g, k = Grid(o, profile, seg, m), .5 * (1 + 1 / math.cos(math.pi / count))
        rows = [0, 1] + [1 + round(150 * i / n) for i in range(1, n)]
        verts, flat = [g.raw(g.rows - 1, 0)], [(0, 0)]
        for j in rows:
            for q in range(count):
                i = round(q * seg / count)
                a, far = g.angle(i), g.run[-1] - g.run[j]
                verts.append(g.at(j, i, k))
                flat.append((far * math.sin(a), -far * math.cos(a)))
        at = lambda j, i: 1 + j * count + i % count  # noqa: E731
        faces = [(0, at(len(rows) - 1, i), at(len(rows) - 1, i + 1)) for i in range(count)]
        faces += [(at(j, i), at(j, i + 1), at(j + 1, i + 1), at(j + 1, i)) for j in range(len(rows) - 1) for i in range(count)]
        centre = m @ Vector((0, 0, 4))
        self.add("dome", mat, verts, faces, flat=flat, away=lambda c: c - centre)

    def twin_rivets(self, spots, r, mat, **_):
        """Low cones, round by their picture; the smallest are only drawn on what they sit on."""
        if r < .06:
            if self.T.PART == "hub":
                next(p for p in self.out if p.part == "hub" and p.chart[0] == "hub").high += self.made
            return
        verts, faces, out = [], [], []
        for at, way in spots:
            m, b = self.Y.axis(Vector(at), Vector(at) + Vector(way)), len(verts)
            verts += [m @ Vector((0, 0, r * .66))] + [m @ self.T.around(math.tau * i / 8, r * 1.02, -.01) for i in range(8)]
            faces += [(b, b + 1 + i, b + 1 + (i + 1) % 8) for i in range(8)]
            out.append((Vector(at), Vector(way)))
        self.add(self.sample("rivets", self.T.PART, n=9), mat, verts, faces, away=lambda c: min(out, key=lambda q: (q[0] - c).length)[1])

    def twin_brick(self, mat, size, m, narrow=1.0, **_):
        w, d, h = size
        if mat in ("wood", "plank", "iron"):  # beams that cross in one plane: a hair apart, no flicker
            k = 1 - .008 * (len(self.out) % 5)
            w, d = w * k, d * k
        verts = [m @ Vector((x * w * (1 - (narrow - 1) * z), y * d, z * h)) for z in (-.5, .5) for x, y in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
        faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(0, 1, 2, 3), (7, 6, 5, 4)]
        big = mat == "gate stone" or w * h > .8 and self.T.PART not in ("paddles", "stock")
        self.add(self.sample("brick", mat, *armory.tower_pieces.size(w, d, h), round(narrow, 2), n=12 if big else 6 if self.T.PART == "paddles" else 3), mat, verts, faces)

    def twin_round_bar(self, mat, pts, r, seg, **_):
        co, n, sides = [v.co.copy() for v in self.made[0].data.vertices], 28, 5
        verts = []
        for i in range(n):
            j = round(i * len(pts) / n)
            verts += [pts[j] + (co[j * seg + round(seg * k / sides)] - pts[j]) * 1.12 for k in range(sides)]
        faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) % n * sides + (k + 1) % sides, (i + 1) % n * sides + k) for i in range(n) for k in range(sides)]
        self.add("wheel hoop", mat, verts, faces)

    def blade(self, o, mat):
        """The saw: twenty teeth, each with its foot, its middle and its tip."""
        co, n, rows = [v.co.copy() for v in o.data.vertices], 360, len(o.data.vertices) // 720
        B, U, V = self.C.B, self.C.U, Vector(self.C.V)
        at = lambda side, row, i: co[side * rows * n + row * n + i % n]  # noqa: E731
        cols = [t * 18 + k for t in range(20) for k in (0, 7, 14)]
        for side in (0, 1):
            verts = [at(side, 6, t * 18) for t in range(20)] + [at(side, rows - 1, i) for i in cols]
            faces = [tuple(range(20))] + [(t, 20 + 3 * t, 21 + 3 * t, 22 + 3 * t, 20 + (3 * t + 3) % 60, (t + 1) % 20) for t in range(20)]
            way = V * (1 if side else -1)
            self.add(("blade", side), mat, verts, faces, [o], [((v - B).dot(U), v.z) for v in verts], away=lambda c, way=way: way)
        verts = [at(side, rows - 1, i) for side in (0, 1) for i in cols]
        self.add("blade edge", mat, verts, [(i, (i + 1) % 60, 60 + (i + 1) % 60, 60 + i) for i in range(60)], [o], away=lambda c: c - B).scale = .8

    def boulder(self, o, mat):
        """The same corners of a finer ball, so it keeps the shape."""
        balls = []
        for level in (5, 2):
            b = bmesh.new()
            bmesh.ops.create_icosphere(b, subdivisions=level, radius=1)
            b.verts.ensure_lookup_table()
            balls.append(([v.co.copy() for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]))
            b.free()
        tree = KDTree(len(balls[0][0]))
        for i, v in enumerate(balls[0][0]):
            tree.insert(v, i)
        tree.balance()
        middle = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
        verts = [middle + (o.data.vertices[tree.find(v)[1]].co - middle) * 1.03 for v in balls[1][0]]
        for v in verts:
            v.z = max(v.z, 0)
        self.add(self.sample("boulder", n=6), mat, verts, balls[1][1], [o])

    # ------------------------------------------------------------ the crag
    def twin_rock(self):
        """Its light shape is kept in crag.json: the solid comes out a hair different at every run."""
        o = self.crag = self.made[0]
        if not SHEETS.exists():
            SHEETS.write_text(json.dumps(self.light_crag(o)))
        kept = json.loads(SHEETS.read_text())
        verts, sheets = [Vector(v) for v in kept["verts"]], kept["sheets"]
        way = [Vector() for _ in verts]
        for a, b, c in (f for s in sheets for f in s):
            n = (verts[b] - verts[a]).cross(verts[c] - verts[a])
            for i in (a, b, c):
                way[i] += n
        for n, sheet in enumerate(sheets):
            used = sorted({i for f in sheet for i in f})
            at = {v: i for i, v in enumerate(used)}
            co, faces = [verts[i].copy() for i in used], [tuple(at[i] for i in f) for f in sheet]
            p = Piece(("crag", n), "crag", co, faces, [o], self.drawing(co, faces))
            p.part, p.lift = "rock", [way[i].normalized() * .15 for i in used]  # only for the bake: rays start over the crests
            self.out.append(p)

    def light_crag(self, o):
        D, me = self.D, o.data.copy()
        b = bmesh.new()
        b.from_mesh(me)
        for v in b.verts:
            v.co.z = max(v.co.z, 0)
        inside = lambda c: (c - D).xy.length < 1.9 and c.z < self.C.dome_z(min((c - D).xy.length, 2.97)) - .2  # noqa: E731
        bmesh.ops.delete(b, geom=[f for f in b.faces if inside(f.calc_center_median())], context="FACES")
        for _ in range(9):  # the cracks go to the picture
            bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        count = len(b.faces) * 2
        b.to_mesh(me)
        b.free()
        q = bpy.data.objects.new("light rock", me)
        bpy.context.scene.collection.objects.link(q)
        k = q.modifiers.new("fewer", "DECIMATE")
        k.ratio = CRAG / count
        light = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(q)
        b = bmesh.new()
        b.from_mesh(light)
        big = max(self.lumps(b), key=len)  # no crumbs
        bmesh.ops.delete(b, geom=[f for f in b.faces if f not in big], context="FACES")
        b.normal_update()
        tree = KDTree(len(o.data.vertices))
        for i, v in enumerate(o.data.vertices):
            tree.insert(v.co, i)
        tree.balance()
        for v, far in [(v, sum((co - v.co).dot(v.normal) for co, *_ in tree.find_n(v.co, 25)) / 25) for v in b.verts]:
            v.co += v.normal * max(-.12, min(.12, far))  # smoothing drew it in: back to the middle of the relief
        for v in b.verts:
            if v.is_boundary and v.co.z < .2:
                v.co.z = 0
        bmesh.ops.triangulate(b, faces=b.faces)
        b.normal_update()
        b.verts.index_update()
        out = {"verts": [[round(q, 4) for q in v.co] for v in b.verts], "sheets": [[[v.index for v in f.verts] for f in sheet] for sheet in self.flat_sheets(b)]}
        b.free()
        return out

    @staticmethod
    def lumps(b):
        todo, out = set(b.faces), []
        while todo:
            heap = [todo.pop()]
            lump = set(heap)
            while heap:
                for e in heap.pop().edges:
                    for f in e.link_faces:
                        if f in todo:
                            todo.discard(f)
                            lump.add(f)
                            heap.append(f)
            out.append(lump)
        return out

    @staticmethod
    def flat_sheets(b):
        """Groups of faces that look nearly the same way, the largest first."""
        todo, sheets = set(b.faces), []
        near = lambda f: {g for e in f.edges for g in e.link_faces if g is not f}  # noqa: E731
        for start in sorted(b.faces, key=lambda f: (-f.calc_area(), f.index)):
            if start not in todo:
                continue
            mean, sheet, edge = start.normal.copy(), [], [start]
            todo.discard(start)
            while edge:
                f = edge.pop(0)
                sheet.append(f)
                mean += f.normal * f.calc_area() * 2
                for g in sorted(near(f), key=lambda g: g.index):
                    if g in todo and g.normal.dot(mean.normalized()) > .60:
                        todo.discard(g)
                        edge.append(g)
            sheets.append(sheet)
        of = {f: n for n, s in enumerate(sheets) for f in s}
        mean = lambda s: sum((f.normal * f.calc_area() for f in s), Vector()).normalized()  # noqa: E731
        for n in sorted(range(len(sheets)), key=lambda n: len(sheets[n])):  # crumbs join a neighbour that sees them
            s = sheets[n]
            if len(s) > 10:
                continue
            rest = {of[g] for f in s for g in near(f)} - {n}
            good = [m for m in rest if all(f.normal.dot(mean(sheets[m])) > .30 for f in s)]
            if good:
                m = max(good, key=lambda m: (mean(sheets[m]).dot(mean(s)), -m))
                sheets[m] += s
                for f in s:
                    of[f] = m
                sheets[n] = []
        return [s for s in sheets if s]

    @staticmethod
    def drawing(verts, faces):
        """Seen from its mean direction, in metres."""
        n = Vector()
        for f in faces:
            a, *rest = (verts[i] for i in f)
            for q, w in zip(rest, rest[1:]):
                n += (q - a).cross(w - a)
        n.normalize()
        s = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((0, 1, 0))).normalized() * -1
        u = n.cross(s)
        return [(v.dot(s), v.dot(u)) for v in verts]

    def clip(self, p, value):
        """A copy of the piece where value(point) >= 0, or None."""
        q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
        q.part = p.part
        citadel.Maker.clip(self, q, value)
        return q if q.faces else None

    def crag_under_work(self, finished, now):
        """The finished crag kept off the hollow drum; in stage 1 pressed down as rock() of stages.py does."""
        D, stage = self.D, self.stage
        far = lambda v: (v - D).xy.length  # noqa: E731
        parts = [q for q in (self.clip(p, lambda v: far(v) - CUT) for p in finished if p.part == "rock") if q]
        if stage == 1:
            tree, was, smooth = KDTree(len(self.crag.data.vertices)), self.crag.data.vertices, lambda z: PRESS + .34 * (z - PRESS) + .30 * (1 - math.exp(-(z - PRESS) / .45))
            for i, v in enumerate(was):
                if v.co.z > PRESS and far(v.co) > CUT:
                    tree.insert(v.co, i)
            tree.balance()
            rough = [n.co.z - smooth(w.co.z) for n, w in zip(now.data.vertices, was)]
            mean = lambda v: sum(rough[i] for _, i, _ in tree.find_n(v, 40)) / 40  # noqa: E731
            for n, w in zip(now.data.vertices, was):  # broken faces without their folds, which a picture shows as black holes
                if w.co.z > PRESS and far(w.co) > CUT:
                    n.co.z = smooth(w.co.z) + min(1, (w.co.z - PRESS) / .5) * mean(w.co)
            now.data.update()
            low = [q for q in (self.clip(p, lambda v: PRESS - v.z) for p in parts) if q]
            top = [q for q in (self.clip(p, lambda v: v.z - PRESS) for p in parts) if q]
            for n, q in enumerate(top):
                q.chart, q.high = ("crag-1", n), [now]
                for v in q.verts:
                    up = v.z - PRESS
                    if up > 1e-4:
                        v.z = smooth(v.z) + min(1, up / .5) * mean(v)
                q.flat = self.drawing(q.verts, q.faces)
                q.lift = self.lifted(q, .20)
            parts = low + top
        self.out += parts
        # Where the drum will stand against it: from the edge down into the wall.
        floor = 1.25 if stage == 1 else 3.85
        verts, faces, flat = [], [], []
        for p in parts:
            edges = [frozenset(e) for f in p.faces for e in zip(f, f[1:] + f[:1])]
            for f in p.faces:
                for a, b in zip(f, f[1:] + f[:1]):
                    if edges.count(frozenset((a, b))) > 1:
                        continue
                    a, b = p.verts[a], p.verts[b]
                    if abs(far(a) - CUT) < .09 and abs(far(b) - CUT) < .09 and max(a.z, b.z) > floor:
                        n = len(verts)
                        verts += [a.copy(), b.copy(), Vector((b.x, b.y, min(b.z, floor))), Vector((a.x, a.y, min(a.z, floor)))]
                        faces.append((n, n + 1, n + 2, n + 3))
        flat = [(math.atan2(v.x - D.x, D.y - v.y) * CUT, v.z) for v in verts]
        q = self.add(("crag side", stage), "crag", verts, faces, [now], flat, away=lambda c: Vector((D.x - c.x, D.y - c.y, 0))) if faces else None
        if q:
            q.part, q.scale = "rock", .8

    @staticmethod
    def lifted(p, far):
        way = [Vector() for _ in p.verts]
        for f in p.faces:
            a, *rest = (p.verts[i] for i in f)
            n = sum(((q - a).cross(w - a) for q, w in zip(rest, rest[1:])), Vector())
            for i in f:
                way[i] += n
        return [w.normalized() * far for w in way]

    # ------------------------------------------------------------ the drum under work
    def twin_cut(self, o, seg, top, inner, floor, gap):
        """stages.py cuts it round the origin and then sets it in place: so does its twin."""
        p, first, real = self.source, len(self.out), self.source.grid
        g = Grid.__new__(Grid)
        g.__dict__.update(real.__dict__)
        g.co, g.m, g.back = [v - self.D for v in real.co], Matrix(), Matrix()
        p.grid = g
        super().twin_cut(o, seg, top, inner, floor, gap)
        p.grid = real
        for q in self.out[first:]:
            q.verts = [v + self.D for v in q.verts]


def concept(stage=3, media=""):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(stage), "none", "none", str(media), "1"]
    ST = module("foundry_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    return ST


WHOLE = []  # every detailed object of the finished building


def load(site=True):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    ST = concept()
    T, scene = ST.T, bpy.context.scene
    m = Maker(ST)
    ST.C.ROLL = 71  # the first 45 steps are those of the finished rolls, the others their inside
    ST.C.build()
    if site:  # the light drum has no relief at all: a tenth darker than the detailed one
        ST.Y.over(T.M["furnace"], "MULTIPLY", (.91, .90, .885))
    for name, tint in CLAYS.items():
        ST.Y.over(T.M[name], "MULTIPLY", tint)
    # A black metal gives back no light at all: the dark behind the bars needs no material of its own.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    whole = [o for o in scene.objects if o.type == "MESH"]
    WHOLE[:] = whole
    finished = m.out
    for p in finished:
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
            if o["part"] in ("drum", "rock"):  # stages.py changes their points
                c.data = o.data.copy()
            scene.collection.objects.link(c)
        random.seed(421)
        waits = ST.unfinished()
        T.PART = "works"
        (ST.works_1 if stage == 1 else ST.works_2)()
        ST.placed(ST.CRANE, ST.S.crane)
        if stage == 1:
            for o in [o for group in waits.values() for o in group]:
                bpy.data.objects.remove(o)
            waits = {}
        ST.stock(waits)
        for p in m.out:
            if alive(p.high[0]):
                p.part, p.matrix_world = p.high[0]["part"], p.high[0].matrix_world.copy()
        m.out = [p for p in m.out if alive(p.high[0])]
        rock = next(c for o, c in copies.items() if o["part"] == "rock")
        for p in finished:
            c = copies[p.high[0]]
            if p.part in ("rock", "drum") or not alive(c):
                continue
            q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
            q.part, q.matrix_world = c["part"], c.matrix_world.copy()
            m.out.append(q)
        m.crag_under_work(finished, rock)
        hidden += [o for o in scene.objects if o is rock or o not in copies.values()]
        for c in copies.values():
            if alive(c) and c is not rock:
                bpy.data.objects.remove(c)
        stages[stage] = m.out
    put_away(scene)
    for o in hidden:
        scene.collection.objects.link(o)
        look_out(o)
    for pieces in stages.values():
        for p in pieces:
            p.group = p.part if p.part in ("works", "crane", "stock") else "wall"
    return stages, T.M
