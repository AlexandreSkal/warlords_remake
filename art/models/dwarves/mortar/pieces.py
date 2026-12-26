"""Every piece of the Dwarf Mortar and its building site, detailed and light (T479).

`load()` runs the solid of the approved views (art/concepts/dwarves/mortar/stages/stages.py) once, takes it down to
each stage as that script does, and makes a light twin of every shape. Works as the Workshop (../workshop/pieces.py);
timber, ropes and heaps are the Armory's and the Tower's. The parts of the machine only move: a stage uses the pieces
of the finished one, where the detailed part went. The case of the furnace is cut, and keeps its place on the picture.
A Piece has a group (wall, works, crane, stock) and a chart, its place on the picture. Metres, front -Y, up +Z, ground 0;
u and v as in character.py: along the beams to the back, and to the near beam.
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
Piece, Grid, ROOT, UPWARD, alive, put_away = armory.Piece, armory.Grid, armory.ROOT, armory.UPWARD, armory.alive, armory.put_away
outward = armory.tower_pieces.outward
CONCEPT = ROOT / "art/concepts/dwarves/mortar"
TEAM = ("paint",)  # blue as approved: the game dyes it
GLOW = 1.5  # strength of the coals, as in character.py
TINT = {"drum": (.66, .67, .69)}  # the bed of clay: its relief is deeper than a picture can shade, measured on the approved stage 1
# name of a turned shape: columns, rows of its profile. The rows name the corners that `soft` rounds off.
TURNED = {"egg": (72, range(0, 161, 16)), "bowl": (48, (0, 12, 30, 48, 66, 90)), "hoop": (48, range(0, 25, 4)), "lip": (48, (0, 1, 5, 9, 10, 14, 18, 23, 28)),
          "bore": (24, (0, 2)), "spike": (8, (0, 31)), "trunnion": (32, (0, 3, 8, 13, 18, 23, 28, 31)), "axle": (24, (0, 1, 5, 6)),
          "neck": (40, (0, 3, 6, 7, 8)), "bowl edge": (48, (0, 3, 8, 11)), "pan": (14, (0, 3, 8, 13, 21)), "coal": (12, (0, 1, 2)), "coals": (12, (0, 1, 2))}
BY_ROWS = {("knob", 15): (10, (0, 1, 5, 9, 14)), ("knob", 28): (18, (0, 1, 2, 8, 14, 20, 27)), ("collar", 7): (14, (0, 3, 6)), ("collar", 12): (14, (0, 3, 8, 11))}
ROLLED = ("egg", "bowl", "hoop", "lip", "bore", "neck", "bowl edge")  # drawn rolled out; the others are unwrapped
INWARD = ("bore", "neck", "bowl edge", "inside", "pan")  # seen from the middle
ABOVE = ("grate", "ember", "bed", "deep", "coal", "coals", "pan")


def corners(p):
    """The faces of a piece as it stands: a mirrored one is wound the other way."""
    return [tuple(reversed(f)) for f in p.faces] if p.matrix_world.determinant() < 0 else p.faces


def bake_glow(baking, mats, path, size, nodes):
    """A small picture of what glows: the coals under the grate and in the brazier."""
    im = baking.picture(path.stem, "color", size)
    baking.show(mats, "normal")
    for n in nodes:
        n.image = im
    baking.bake("glow")
    baking.save(im, path, "glow")


def glowing(m, path):
    nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(path), check_existing=True)
    b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
    nt.links.new(n.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = GLOW
    return m


def look_out(o):
    kind = o.name.split(".")[0]
    if kind in ABOVE:
        if sum(p.normal.z * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
        return
    armory.look_out(o)
    if kind in INWARD:
        o.data.flip_normals()


class Maker(armory.Maker):
    MESHES = {"band": "bent", "mantle": "bent", "beam": "beam", "hose": "hose", "grate": "grate", "ember": "ember", "bed": "bed", "inside": "inside"}

    def __init__(self, ST):
        self.ST, self.A, self.C, self.S, self.Y, self.T = ST, ST.A, ST.C, ST.S, ST.Y, ST.T
        self.site, self.depth, self.made, self.out, self.count, self.stage = vars(self.S), 0, [], [], {}, 3
        real = self.Y.mesh

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth and name in self.MESHES:
                getattr(self, self.MESHES[name])(o, mat)
            return o
        self.Y.mesh = self.T.mesh = mesh
        for name in ("turned", "brick", "plate", "rivets"):
            self.wrap(vars(self.Y), name)
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        for m in (self.A, ST):  # they keep names of their own for these two
            m.bar, m.pole = self.S.bar, self.S.pole
        seat, copy = ST.seat, ST.copy

        def open_seat(o, side):
            """The bracket without its barrel. Under the barrel (stage 2) the finished one looks the same."""
            old = next(p for p in self.finished if p.high[0] is self.original[o])
            self.depth, before = 1, set(bpy.data.objects)
            seat(o, side)
            self.depth = 0
            new = next(o for o in bpy.data.objects if o not in before)
            if self.stage == 1:
                self.seat(new, side)
            else:
                q = Piece(old.chart, old.mat, old.verts, old.faces, old.high, old.flat)
                q.host = new
                self.out.append(q)

        def upper_rivets(o):
            self.upper = copy(o)
            return self.upper
        ST.seat, ST.copy = open_seat, upper_rivets

    # ------------------------------------------------------------ turned parts
    def twin_turned(self, name, profile, mat, m, seg, **_):
        o = self.made[0]
        if name == "deep":  # the dark bottom of the barrel
            g = Grid(o, profile, seg, m)
            self.add("deep", mat, [g.at(0, round(i * seg / 16)) for i in range(16)], [tuple(range(16))], away=UPWARD).scale = .2
            return
        count, rows = BY_ROWS.get((name, len(profile))) or TURNED[name]
        assert max(rows) == len(profile) - 1, (name, len(profile))
        g = Grid(o, profile, seg, m)
        chart = name if name in ROLLED else (name, len(profile), self.T.PART) if name in ("trunnion", "axle", "knob") else self.sample(name, len(profile), n=4 if name == "spike" else 3)
        cols = [round(i * seg / count) for i in range(count + 1)]
        p = self.sheet(chart, mat, g, cols, [[(float(j), None) for j in rows] for _ in cols], .5 * (1 + 1 / math.cos(math.pi / count)))
        if name not in ROLLED:
            p.flat = None
        if name in INWARD:
            p.faces = [f[::-1] for f in p.faces]
        if name in ("bore", "neck"):
            p.scale = .5
        if name in ("coal", "coals"):  # what lies on it is only on the picture: the rays start above it
            p.lift = [Vector((0, 0, .09))] * len(p.verts)
        if name == "collar" and len(profile) == 12:  # dark until its hose is there
            way = m.to_3x3() @ Vector((0, 0, 1))
            ring = [m @ self.T.around(math.tau * i / 8, .175, .215) for i in range(8)]
            self.depth = 1
            dark = self.Y.mesh("collar hole", ring, [tuple(range(8))], "black")
            self.depth = 0
            self.add("collar hole", "black", ring, [tuple(range(8))], [dark], away=lambda c: way).scale = .5

    def bent(self, o, mat):
        """Band and mantle: columns at the points of the zigzag and between them, the edge with its thickness, and an inside."""
        n = 1200
        co, name = [v.co.copy() for v in o.data.vertices], o.name.split(".")[0]
        last, axis = len(co) // n - 1, self.ST.TIP
        rows = [0, 1, *([31] if name == "band" else [31, 61]), last - 1, last]
        cols, k = range(0, n + 1, 30), .5 * (1 + 1 / math.cos(math.pi / 40))
        verts, flat = [], []
        for i in cols:
            run = 0
            for a, j in enumerate(rows):
                v = co[j * n + i % n]
                run += (v - co[rows[a - 1] * n + i % n]).length if a else 0
                verts.append(Vector((axis.x + (v.x - axis.x) * k, axis.y + (v.y - axis.y) * k, v.z)))
                flat.append((i / n * math.tau * 1.6, v.z + (0 if 0 < a < len(rows) - 1 else -.035 if a == 0 else .035)))
        m = len(rows)
        out = lambda c: Vector((c.x - axis.x, c.y - axis.y, 0))  # noqa: E731
        quads = [(c * m + r, (c + 1) * m + r, (c + 1) * m + r + 1, c * m + r + 1) for c in range(len(cols) - 1) for r in range(m - 1)]
        self.add(name, mat, verts, quads, [o], flat, away=out)
        ring = [verts[c * m + r] for c in range(0, len(cols), 2) for r in (0, m - 1)]  # seen while it waits on the ground
        self.add(name, mat, ring, [(2 * c, 2 * c + 2, 2 * c + 3, 2 * c + 1) for c in range(len(cols) // 2)], [o], [flat[c * m + r] for c in range(0, len(cols), 2) for r in (0, m - 1)],
                 away=lambda c: -out(c))  # with the picture of the outside

    def twin_rivets(self, spots, r, mat, **_):
        """Low heads, eight to a piece; the loose ones only on the picture of their heap."""
        if r < .065:
            self.out[-1].high += self.made
            return
        for n in range(0, len(spots), 8):
            verts, faces, out = [], [], spots[n:n + 8]
            for at, way in out:
                m, b = self.Y.axis(Vector(at), Vector(at) + Vector(way)), len(verts)
                verts += [m @ Vector((0, 0, r * .64))] + [m @ self.T.around(math.tau * i / 6, r * k, z) for k, z in ((.74, r * .44), (1.05, -.01)) for i in range(6)]
                faces += [(b, b + 1 + i, b + 1 + (i + 1) % 6) for i in range(6)] + [(b + 1 + i, b + 7 + i, b + 7 + (i + 1) % 6, b + 1 + (i + 1) % 6) for i in range(6)]
            p = self.add(("rivets", n // 8 % 3), mat, verts, faces, away=lambda c, out=out: min(out, key=lambda q: (q[0] - c).length)[1])
            p.row = "low" if out[0][0].z < self.C.HOOP else "high"

    # ------------------------------------------------------------ frame and furnace
    def beam(self, o, mat):
        """Three squared timbers in a row, as beams() of character.py."""
        side = 1 if self.T.PART.endswith("near") else -1
        bend = lambda u: 1.05 + .07 * min(1, (u - .80) / 1.7) - .14 * max(0, u - 2.55) / 2.75  # noqa: E731
        for n, (us, top, v0, v1) in enumerate((((0, .42), lambda u: .92, 1.05, 1.85), ((.42, .80), lambda u: .62, 1.13, 1.77), ((.80, 2.52, 5.30), bend, 1.05, 1.85))):
            c, verts = .014, []
            for u in us:
                z = top(u)
                verts += [self.C.at(u, side * v, w) for v, w in ((v0 + c, 0), (v1 - c, 0), (v1, c), (v1, z - c), (v1 - c, z), (v0 + c, z), (v0, z - c), (v0, c))]
            faces = [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for j in range(len(us) - 1) for i in range(8)]
            self.add(("beam", side, n), mat, verts, faces + [tuple(range(8)), tuple(8 * len(us) - 8 + i for i in range(8))], [o])

    def hose(self, o, mat):
        """A smooth pipe: its ribs are on the picture."""
        co, seg = [v.co.copy() for v in o.data.vertices], 40
        n = len(co) // seg
        mid = [sum(co[i * seg:(i + 1) * seg], Vector()) / seg for i in range(n)]
        rows = [round(f * (n - 1)) for f in (0, .05, .10, .15, .20, .25, .30, .35, .40, .47, .56, .66, .78, .90, 1)]
        near_side = "near" in self.T.PART
        turns = [round(q * seg / 12) for q in range(13)]
        verts, flat, run, m = [], [], 0, 13
        for a, i in enumerate(rows):
            run += (mid[i] - mid[rows[a - 1]]).length if a else 0
            for q in turns:  # the far hoses are the near ones mirrored: they run round the other way
                verts.append(mid[i] + (co[i * seg + (q if near_side else -q) % seg] - mid[i]).normalized() * .172 * .985)
                flat.append((q / seg * math.tau * .172, run))
        near = lambda c: c - min((mid[i] for i in range(0, n, 8)), key=lambda p: (p - c).length)  # noqa: E731
        self.add(self.sample("hose"), mat, verts, [(a * m + q, a * m + q + 1, (a + 1) * m + q + 1, (a + 1) * m + q) for a in range(len(rows) - 1) for q in range(12)], [o], flat, away=near)
        for i, j in ((0, 9), (n - 1, n - 10)):
            way = mid[i] - mid[j]
            self.add("hose end", mat, [mid[i] + (co[i * seg + q] - mid[i]) * .97 for q in turns[:-1]], [tuple(range(12))], [o], away=lambda c, way=way: way).scale = .4

    def grate(self, o, mat):
        """One plate: the holes and what is behind them are on its picture. `cold`: on the ground, without coals."""
        co = [v.co for v in o.data.vertices]
        us = [(v - self.C.ORIGIN).dot(self.C.BACK) for v in co]
        vs, z = [(v - self.C.ORIGIN).dot(self.C.NEAR) for v in co], max(v.z for v in co)
        verts = [self.C.at(u, v, z) for u, v in ((min(us), min(vs)), (max(us), min(vs)), (max(us), max(vs)), (min(us), max(vs)))]
        self.plate = self.add("grate", mat, verts, [(0, 1, 2, 3)], [o], away=UPWARD)
        self.plate.scale = 2  # its holes are small
        lid = next(p for p in self.out if p.chart == "lid")
        self.cold = Piece("cold grate", mat, verts, self.plate.faces, [o, *lid.high])
        self.cold.scale = 1.5

    def ember(self, o, mat):
        self.plate.high.append(o)

    def twin_plate(self, mat, outline, thick, m, **_):
        n = len(outline)
        if mat == "oxblood" and n == 6:  # the case: drawn flat, so that it can be cut
            line, run, middle = [*outline, outline[0]], [0.0], m @ Vector((0, 0, 1.1))
            for a, b in zip(line, line[1:]):
                run.append(run[-1] + math.dist(a, b))
            verts = [m @ Vector((x, y, z)) for x, z in line for y in (-thick / 2, thick / 2)]
            self.add("case", mat, verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], flat=[(r, y) for r in run for y in (-thick / 2, thick / 2)], away=lambda c: c - middle)
            for s in (-1, 1):
                way = m.to_3x3() @ Vector((0, s, 0))
                self.add(("case", s), mat, [m @ Vector((x, s * thick / 2, z)) for x, z in outline], [tuple(range(n))], flat=outline, away=lambda c, way=way: way)
            return
        if n == 40:  # a bracket
            outline = [outline[i] for i in (0, 1, 2, 6, 10, 14, 18, 19)] + [outline[39 - i] for i in (19, 18, 14, 10, 6, 2, 1, 0)]
        super().twin_plate(mat, outline, thick, m)
        if mat == "oxblood":
            self.out[-1].chart = "lid"

    def twin_brick(self, mat, size, m, **_):
        if mat == "bowl":  # coals of the brazier
            self.out[-1].high += self.made
            return
        super().twin_brick(mat, size, m)

    # ------------------------------------------------------------ what the finished machine hides
    def seat(self, o, side):
        """As seat() of stages.py, from few points."""
        C, r = self.C, .525
        half = [(.68, 1.00), (.68, 1.12)] + [(.45 + .21 * (1 - t) ** 2.2, 1.14 + .92 * t) for t in (i / 4 for i in range(5))]
        half = [(x, z) for x, z in half if x * x + (z - C.AXLE) ** 2 > r * r]
        t = 1.0
        while (.45 + .21 * (1 - t) ** 2.2) ** 2 + (1.14 + .92 * t - C.AXLE) ** 2 < r * r:
            t -= .005
        if abs(half[-1][1] - 1.14 - .92 * t) > .02:
            half.append((.45 + .21 * (1 - t) ** 2.2, 1.14 + .92 * t))
        a = math.atan2(half[-1][1] - C.AXLE, half[-1][0])
        arc = [(r * math.cos(q), C.AXLE + r * math.sin(q)) for q in (a + (-math.pi - 2 * a) * i / 7 for i in range(1, 7))]
        self.depth, part = 1, self.T.PART
        raw = self.Y.plate("mount", half + arc + [(-x, z) for x, z in reversed(half)], .50, self.Y.basis(C.at(C.AXIS, side * 1.54), C.BACK, C.UP), 0)
        n, rows = 40, [.8, 1.1, 1.4, 1.7, 2.0, 2.3, 2.7]
        k = .5 * (1 + 1 / math.cos(math.pi / n))
        ring = [C.BARREL @ self.T.around(math.tau * i / n, C.radius(z) * k, z) for z in rows for i in range(n)]
        faces = [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(len(rows) - 1) for i in range(n)]
        egg = self.Y.mesh("egg", ring, faces + [tuple(range(n - 1, -1, -1)), tuple((len(rows) - 1) * n + i for i in range(n))], "bowl")
        b = raw.modifiers.new("egg", "BOOLEAN")
        b.operation, b.object, b.solver = "DIFFERENCE", egg, "EXACT"
        done = raw.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        verts, faces = [v.co.copy() for v in done.vertices], [tuple(p.vertices) for p in done.polygons]
        for x in (raw, egg):
            bpy.data.objects.remove(x)
        self.depth, self.T.PART = 0, part
        self.add(("seat", side), "mount", verts, faces, [o])

    def bed(self, o, mat):
        """The clay in the bowl."""
        co, n = [v.co for v in o.data.vertices], 24
        verts = [Vector((*co[1 + 23 * 128 + round(i * 128 / n)][:2], self.ST.BED)) for i in range(n)]
        p = self.add("bed", mat, verts, [tuple(range(n))], [o], [(v.x, v.y) for v in verts], away=UPWARD)
        p.lift = [Vector((0, 0, .06))] * n

    def inside(self, o, mat):
        """The open furnace: this shape is light already."""
        co = [v.co.copy() for v in o.data.vertices]
        middle = sum(co, Vector()) / len(co)
        self.add(("inside", self.stage), mat, co, [tuple(p.vertices) for p in o.data.polygons], [o], away=lambda c: middle - c).scale = .7


def concept(stage=3, media=""):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(stage), "none", "none", str(media), "1"]
    ST = module("mortar_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    return ST


WHOLE = []  # every detailed object of the finished machine


def group(part):
    return part if part in ("works", "crane", "stock") else "wall"


def load(site=True):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    ST = concept()
    T, scene = ST.T, bpy.context.scene
    m = Maker(ST)
    ST.C.build()
    ST.weld()
    next(n for n in T.M["ember"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 1  # GLOW is in the material
    for name, tint in TINT.items():
        ST.Y.over(T.M[name], "MULTIPLY", tint)
    # A black metal gives back no light at all: the dark of the barrel needs no material of its own.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    whole = [o for o in scene.objects if o.type == "MESH"]
    WHOLE[:] = whole
    finished = m.finished = m.out
    stages, hidden = {3: finished}, list(whole)
    for stage in (1, 2) if site else ():
        ST.STAGE = ST.A.STAGE = ST.S.STAGE = m.stage = stage
        m.out = []
        put_away(scene)
        copies = {}
        for o in whole:
            c = copies[o] = o.copy()
            if o["part"] in ("furnace", "rivets"):  # stages.py cuts these
                c.data = o.data.copy()
            scene.collection.objects.link(c)
        m.original = {c: o for o, c in copies.items()}
        random.seed(471)
        waits = ST.unfinished()
        T.PART = "works"
        ST.works()
        ST.crane(waits)
        ST.stock(waits)
        bpy.context.view_layer.update()
        for p in list(m.out):
            host = getattr(p, "host", p.high[0])
            if alive(host):
                p.part, p.matrix_world = host["part"], host.matrix_world.copy()
            else:
                m.out.remove(p)
        for p in finished:
            c = copies[p.high[0]]
            if p.part == "rivets" and stage == 1 and p.row == "high":
                c = m.upper
            if not alive(c):
                continue
            p = m.cold if p.chart == "grate" else p
            q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
            q.part, q.matrix_world = c["part"], c.matrix_world.copy()
            if hasattr(p, "scale"):
                q.scale = p.scale
            if q.chart == "case" or q.chart[0] == "case":
                citadel.Maker.clip(m, q, lambda v: ST.CASE[stage] - v.z)
                if not q.faces:
                    continue
            m.out.append(q)
        for c in [*copies.values(), *([m.upper] if stage == 1 else [])]:
            if alive(c):
                bpy.data.objects.remove(c)
        hidden += list(scene.objects)
        stages[stage] = m.out
    put_away(scene)
    seen = set()
    for o in hidden:
        scene.collection.objects.link(o)
        if o.data not in seen:
            look_out(o)
        seen.add(o.data)
    for pieces in stages.values():
        for p in pieces:
            p.group = group(p.part)
    return stages, T.M
