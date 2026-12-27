"""Every piece of the Dwarf College and its building site, detailed and light (T487).

`load()` runs the solid of the approved views (art/concepts/dwarves/college/stages/stages.py) once, takes it down to
each stage as that script does, and makes a light twin of every shape. Works as the Brewery (../brewery/pieces.py) and the
Armory (../armory/pieces.py), whose openings, timber, ropes and heaps are used here. New here: one tall wall in two sheets
that meet behind the collar, turrets whose lower end is cut aslant, and blocks that character.py bends after making them.
A Piece has a group (wall, props, works, crane, stock) and a chart, its place on the picture. Metres, front -Y, up +Z, ground 0.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("brewery_pieces", HERE.parent / "brewery/pieces.py")
brewery = sys.modules["brewery_pieces"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brewery)
armory = brewery.armory
Piece, ROOT, UPWARD, alive, put_away, corners, look_out = armory.Piece, armory.ROOT, armory.UPWARD, armory.alive, armory.put_away, brewery.corners, brewery.look_out
CONCEPT = ROOT / "art/concepts/dwarves/college"
TEAM = ("arch",)  # blue as approved: the game dyes it
# A baked picture of these comes out lighter than the approved sides: measured on their front.
CLAYS = {"shaft": (.565, .555, .55), "turret": (.585, .575, .57), "tan": (.94, .94, .94), "pale clay": (.93, .92, .91)}
STEP = .11      # a wall whose top changes more than this from one column to the next has an upright end there
SPLIT = 5.6     # the two sheets of the wall meet behind the collar
LOWER = (0, .7, 1.45, 2.1, 2.75, 3.2, 3.62, 4.2, 4.78, 5.2, SPLIT)
UPPER = (SPLIT, 6.6, 7.68, 8.9, 10.1, 11.3, 12.46)
DOOR_ROW, SILL_ROW = 4, 6    # rows of LOWER: top of the door; lowest of the three of a window
INNER = (0, 4, 6, 8, 10)     # rows of LOWER that the inside keeps
FLARE = .13                  # how much narrower the lower wall gets for each metre up its side
# Turned shapes: columns, rows of the profile.
TURNED = {"lip": (36, [3, 8, 12, 17]), "joint": (36, [0, 1]), "rose": (8, [0, 1, 2, 3]), "ball": (10, [4, 12, 20, 28, 36]), "post": (8, [0, 2, 4, 6, 8, 10, 11])}


class Maker(brewery.Maker):
    def __init__(self, ST):
        self.ST, self.A, self.C, self.S, self.Y, self.T = ST, ST.A, ST.C, ST.S, ST.Y, ST.T
        self.site, self.depth, self.made, self.out, self.count, self.stage = vars(self.S), 0, [], [], {}, 3
        self.walls, self.leaves, self.bent, self.around = {}, [], [], []
        real = self.Y.mesh

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth:
                if name in ("fresh", "reveal"):
                    getattr(self, name)(o, mat)
                elif name == "star":
                    self.add(self.sample("star", n=3), mat, verts, faces, [o], smooth=False)
                elif name.split(".")[0] == "wall":  # Blender numbers the copies
                    self.raised(o, [Vector(v) for v in verts], mat)
            return o
        self.Y.mesh = self.T.mesh = mesh
        for name in ("turned", "window", "brick", "plate", "rod"):
            self.wrap(vars(self.Y), name)
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        for m in (self.A, ST.R, ST):  # they keep names of their own for these two
            m.bar, m.pole = self.S.bar, self.S.pole
        cut = self.C.B.cut_where

        def cut_where(o, gone):
            if o["part"] == "wall":  # stages.py builds it again from the whole one
                self.walls[o] = o.data.copy(), gone
            else:  # a turret has its slanting end by now
                self.tube(o) if o.name.startswith("tube") else None
            cut(o, gone)
        self.C.B.cut_where = cut_where

    # ------------------------------------------------------------ the wall
    def finished(self, o, profile, mat, m, seg):
        C = self.C
        self.grid = g = armory.Grid(o, profile, seg, m, True)
        at = lambda deg: (deg + 180) / 360 * seg  # noqa: E731
        almond = lambda c: math.sqrt(1 - min(1, abs(c)) ** (1 / .85))  # noqa: E731
        door, half = {}, C.HALF + .15
        for c in (-1, -.95, -.82, -.62, -.36, 0, .36, .62, .82, .95, 1):
            z = C.arch(c * half, .15) * math.cos(C.LEAN)
            door[round(at(C.DOOR + math.degrees(math.asin(c * half / 2.1))))] = {1: z * .25, 2: z * .5, 3: z * .75, DOOR_ROW: z}
        self.door, self.holes, near = door, [door], set()
        for deg in C.LARGE_WINDOWS:
            wide, high = .60 * .36 / C.radius(4.2) / math.tau * seg, 1.45 * .40 * math.cos(math.atan(C.slant(4.2)))
            hole = {round(at(deg) + c * wide): {SILL_ROW: 4.2 - high * almond(c), SILL_ROW + 1: 4.2, SILL_ROW + 2: 4.2 + high * almond(c)} for c in (-1, -.6, 0, .6, 1)}
            self.holes.append(hole)
            near |= {round(at(deg) + q * wide * 1.8) for q in (-1, 1)}  # keeps the shade of the frame near it
        free = lambda i, gap: not any(min(h) - gap < i < max(h) + gap for h in self.holes)  # noqa: E731
        regular = {round(i * seg / 40) for i in range(41)}
        self.cols = sorted({i for i in regular if free(i, 9) and not any(abs(i - j) < 9 for j in near)} | {i for i in near if free(i, 4)} | {i for h in self.holes for i in h} | {0, seg})
        self.k = .5 * (1 + 1 / math.cos(math.pi / len(self.cols)))
        put = {i: z for h in self.holes for i, z in h.items()}
        self.outside(mat, "lower", self.cols, {i: [put.get(i, {}).get(r, z) for r, z in enumerate(LOWER)] for i in self.cols}, self.through)
        self.outside(mat, "upper", self.cols, {i: list(UPPER) for i in self.cols}, lambda *_: False)

    def through(self, i, j, r):
        """Is the face between columns i and j over row r of LOWER in an opening?"""
        for h in self.holes:
            if i in h and j in h:
                return r < DOOR_ROW if h is self.door else SILL_ROW <= r < SILL_ROW + 2
        return False

    def outside(self, mat, band, cols, heights, gone, high=None):
        """A sheet of the outer face, drawn rolled out. heights[col] = z of every row; gone(column pair, row): no wall there."""
        g, verts, flat, m = self.grid, [], [], len(heights[cols[0]])
        far = g.wide / FLARE
        for i in cols:
            a = g.angle(i)
            for z in heights[i]:
                v, run = g.between(g.height(i, z), i, self.k)
                v.z = max(v.z, 0)
                verts.append(v)
                flat.append((a * 1.45, run) if band == "upper" else ((far - run) * math.sin(a * FLARE), -(far - run) * math.cos(a * FLARE)))
        faces = [(a * m + j, (a + 1) * m + j, (a + 1) * m + j + 1, a * m + j + 1) for a in range(len(cols) - 1) for j in range(m - 1) if not gone(cols[a], cols[a + 1], j)]
        faces = [t for a, b, c, d in faces for t in ((a, b, c), (a, c, d))]  # cut the same way in the bake and in the game
        self.add(("wall", band), mat, verts, faces, high, flat, away=lambda c: Vector((c.x, c.y, 0)))

    def raised(self, o, co, mat):
        """The wall of a stage as raise_wall() has made it: outside as finished, rough top, inside."""
        self.around, g, T, radius, thick = [], self.grid, self.T, self.C.radius, self.ST.THICK
        seg, top = g.seg, self.ST.wall_top("wall")
        tops = [top(g.angle(i % seg)) for i in range(seg + 1)]
        m = len(co) // (seg + 1)
        lip = m - round(max(tops) / .035) - 12  # first row of the rough top
        jump = lambda i, j: j - i == 1 and abs(tops[i] - tops[j]) > STEP  # noqa: E731
        closed = lambda i, j: min(tops[i], tops[j]) < .2  # noqa: E731  nothing over the sill at the door
        cols = sorted({*self.cols, *(j for i in range(seg) if abs(tops[i + 1] - tops[i]) > STEP for j in (i, i + 1))})
        put = {i: z for h in self.holes for i, z in h.items()} if self.stage == 2 else {}
        lower = {i: [min(tops[i] - .012, put.get(i, {}).get(r, z)) for r, z in enumerate(LOWER)] for i in cols}
        if self.stage == 2:
            self.outside(mat, "lower", cols, lower, self.through, [o])
            self.outside(mat, "upper", cols, {i: [min(tops[i] - .012, z) for z in UPPER[:-1]] + [tops[i] - .012] for i in cols}, lambda *_: False, [o])
        else:
            for i in cols:
                lower[i][-1] = tops[i] - .012
            self.outside(mat, "lower", cols, lower, lambda i, j, r: closed(i, j) or jump(i, j), [o])
        edge = {i: g.between(g.height(i, tops[i] - .012), i, self.k)[0] for i in cols}
        ring = {i: [edge[i], co[i * m + lip + 5], co[i * m + lip + 10]] for i in cols}
        name = f"wall-{self.stage}"

        def runs(stop):
            out = [[cols[0]]]
            for i, j in zip(cols, cols[1:]):
                out.append([j]) if stop(i, j) else out[-1].append(j)
            return [r for r in out if len(r) > 1]
        for i, j in zip(cols, cols[1:]):
            if not jump(i, j):
                continue
            low, high = sorted((i, j), key=lambda q: tops[q])  # the upright end of a layer, or of the wall at the door
            foot = max(tops[low] - .06, .02)
            turn = 0 if min(tops[i], tops[j]) < .2 else g.angle(low) - g.angle(high)
            lie, seen = Matrix.Rotation(turn, 3, "Z"), sorted({foot, *(z for z in lower[high] if foot < z)})
            verts = list(ring[high])
            for z in reversed(seen):  # follows the lean of the wall
                out = g.between(g.height(high, z), high, self.k)[0]
                deep = T.around(g.angle(high), radius(z) - thick, z)
                verts += [lie @ v for v in (ring[high] if z == seen[-1] else [out, out.lerp(deep, .5), deep])]
            way = T.around(g.angle(low), 1, 0) - T.around(g.angle(high), 1, 0)
            self.add(f"{name}-step-{i}", mat, verts, [(y * 3 + q, y * 3 + 3 + q, y * 3 + 4 + q, y * 3 + 1 + q) for y in range(len(seen)) for q in range(2)], [o],
                     [(v.xy.length, v.z + (.03 if y < 3 else 0)) for y, v in enumerate(verts)], away=lambda c, way=way: way)
        for n, run in enumerate(runs(lambda i, j: jump(i, j) or closed(i, j))):
            verts = [v for i in run for v in ring[i]]
            self.add(f"{name}-top-{n}", mat, verts, [(q * 3 + r, q * 3 + 3 + r, q * 3 + 4 + r, q * 3 + 1 + r) for q in range(len(run) - 1) for r in range(2)], [o], [(v.x, v.y) for v in verts], away=UPWARD)
        rows = INNER if self.stage == 2 else (0,)

        def back(i, z):
            """Where the way in through an opening comes out: lower, as the wall leans."""
            deg = self.C.LEAN if i in self.door else math.atan(self.C.slant(z))
            for q in (k * .01 for k in range(100)):
                low = z - q * math.sin(deg)
                if radius(z) - q * math.cos(deg) <= radius(max(0, low)) - thick:
                    break
            return low
        for n, run in enumerate(runs(closed)):
            some = [i for k, i in enumerate(run) if i in put or k in (0, len(run) - 1) or k % 2 == 0 or self.stage == 1]
            verts, flat, w = [], [], len(rows) + 1
            for i in some:
                a = g.angle(i)
                for r in rows:
                    z = min(.03 if r == 0 else back(i, put.get(i, {}).get(r, LOWER[r])), tops[i] - .1)
                    verts.append(T.around(a, radius(z) - thick, z))
                    flat.append((a * 1.4, z))
                verts.append(ring[i][2])
                flat.append((a * 1.4, tops[i]))
            faces = []
            for a, (i, j) in enumerate(zip(some, some[1:])):
                hole = next((h for h in self.holes if i in h and j in h), None) if self.stage == 2 else None
                for r in range(w - 1):
                    if not (hole and (r < rows.index(DOOR_ROW) if hole is self.door else rows[r] == SILL_ROW)):
                        faces.append((a * w + r, (a + 1) * w + r, (a + 1) * w + r + 1, a * w + r + 1))
            q = self.add(f"{name}-in-{n}", mat, verts, faces, [o], flat, away=lambda c: Vector((-c.x, -c.y, 0)))
            q.scale = .55
            q.lift = [Vector((-v.x, -v.y, 0)).normalized() * .08 for v in q.verts]  # baked from over its relief
            self.around.append(q)

    # ------------------------------------------------------------ turned shapes
    def twin_turned(self, name, profile, mat, m, seg, **_):
        o, part = self.made[0], self.T.PART
        if name == "wall":
            return self.finished(o, profile, mat, m, seg)
        if name == "tube":  # waits for its slanting end: cut_where()
            self.turret = profile, mat, m, seg
            return
        if name == "dome":
            return self.dome(o, profile, mat, m, seg)
        count, rows = TURNED[name]
        if part.startswith("turret"):
            count = 20
        g = armory.Grid(o, profile, seg, m)
        cols = [round(i * seg / count) for i in range(count + 1)]
        self.sheet(self.sample(name, count, n=1 if name in ("lip", "joint") else 2), mat, g, cols, [[(float(j), None) for j in rows] for _ in cols], .5 * (1 + 1 / math.cos(math.pi / count)))

    def tube(self, *a, **k):
        if len(a) > 1:
            return super().tube(*a, **k)  # a round timber
        o, (profile, mat, m, seg) = a[0], self.turret
        g, count = armory.Grid(o, profile, seg, m), 20
        cols = [round(i * seg / count) for i in range(count + 1)]
        self.made = [o]
        self.sheet(self.T.PART, mat, g, cols, [[(float(j), None) for j in (2, 5, 7, 50, 94, len(profile) - 1)] for _ in cols], .5 * (1 + 1 / math.cos(math.pi / count)))

    # ------------------------------------------------------------ blocks, door, small things
    def twin_window(self, p, out, **_):
        armory.Maker.twin_window(self, p, out)
        out = out.normalized()
        for v in self.out[-1].verts:  # a little over the clay
            v += out * .028

    def twin_rod(self, mat, a, b, r0, **_):
        a, b = Vector(a), Vector(b)
        super().tube(self.sample("rod", mat, *armory.size(r0, r0, (b - a).length)), mat, [(a, r0), (b, r0)], 7)

    def twin_brick(self, mat, size, m, narrow=1.0, **_):
        w, d, h = size
        o, part = self.made[0], self.T.PART
        if mat == "arch":  # along x, its two outer edges cut off; bent later
            c = .045
            line = [(d / 2, -h / 2), (d / 2, h / 2), (c - d / 2, h / 2), (-d / 2, h / 2 - c), (-d / 2, c - h / 2), (c - d / 2, -h / 2)]
            verts = [Vector((x * w, y, z)) for x in (-.5, -.25, 0, .25, .5) for y, z in line]
            faces = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(4) for i in range(6)] + [tuple(range(6)), tuple(range(29, 23, -1))]
            chart = self.sample("arch", n=9)
        else:
            shrink = lambda z: 1 + (narrow - 1) * (z + .5)  # noqa: E731
            verts = [m @ Vector((x * w * shrink(z), y * d, z * h)) for z in (-.5, .5) for x, y in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
            faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(0, 1, 2, 3), (7, 6, 5, 4)]
            chart = self.sample("slab", n=7) if part.startswith("slab") else self.sample("brick", mat, *armory.size(w, d, h), n=7 if mat == "rib" else 3)
        p = self.add(chart, mat, verts, faces)
        if mat == "arch" and part == "door-frame" or part.startswith("slab"):
            self.bent.append((p, faces, np.array([v.co[:] for v in o.data.vertices])))

    def bend(self):
        """character.py has bent these blocks after making them: their corners go along with the points near them."""
        for p, faces, before in self.bent:
            after = np.array([v.co[:] for v in p.high[0].data.vertices])
            verts = []
            for v in p.verts:
                near = np.argsort(((before - v) ** 2).sum(1))[:40]
                one = np.c_[before[near] - v, np.ones(len(near))]
                fit, *_ = np.linalg.lstsq(one, after[near], rcond=1e-3)
                verts.append(Vector(fit[3]))
            if p.part.startswith("slab"):  # inside the worn edges, or the bake looks past them there
                mid = sum(verts, Vector()) / len(verts)
                verts = [v - Vector((v.x - mid.x, v.y - mid.y, 0)).normalized() * .035 for v in verts]
            p.verts, p.faces = verts, armory.tower_pieces.outward(verts, faces, None)

    def twin_plate(self, mat, outline, thick, m, **_):
        C = self.C
        self.leaves += self.made
        if len(self.leaves) < 8:
            return
        n = 12  # seven planks and the dark behind them are one board with one picture
        xs = [-C.HALF * math.cos(math.pi * i / n) for i in range(n + 1)]
        outline = [(x, C.arch(x) + .02) for x in xs] + [(C.HALF - .02, -.05), (-C.HALF + .02, -.05)]
        m, k = self.Y.basis(C.door_at(0, 0, 0), C.axes(C.DOOR)[0], C.HIGH), len(outline)
        verts = [m @ Vector((x, y, z)) for y in (-.068, .055) for x, z in outline]
        faces = [tuple(range(k)), tuple(reversed(range(k, 2 * k)))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]
        self.add("leaves", mat, verts, faces, self.leaves[1:] + self.leaves[:1], smooth=False)


def concept(stage=3, media=""):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(stage), "none", "none", str(media), "1"]
    ST = brewery.module("college_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    return ST


WHOLE = []  # every detailed object of the finished building


def group(part):
    return part if part in ("works", "crane", "stock") else "props" if part.startswith("rail") else "wall"


def load(site=True):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    ST = concept()
    T, scene = ST.T, bpy.context.scene
    m = Maker(ST)
    ST.C.build()
    m.bend()
    for name, tint in CLAYS.items():
        ST.Y.over(T.M[name], "MULTIPLY", tint)
    # A black metal gives back no light at all: the slot of a window needs no material of its own.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    whole = [o for o in scene.objects if o.type == "MESH"]
    WHOLE[:] = whole
    finished = m.out
    for p in finished:
        for v in p.verts:
            v.z = max(v.z, 0)
    stages, hidden = {3: finished}, list(whole)
    for stage in (1, 2) if site else ():
        ST.STAGE = ST.R.STAGE = ST.A.STAGE = ST.S.STAGE = m.stage = stage
        m.out = []
        put_away(scene)
        copies = {}
        for o in whole:
            if o not in m.walls:
                c = copies[o] = o.copy()
                scene.collection.objects.link(c)
        for data, gone in m.walls.values():
            c = bpy.data.objects.new("wall", data.copy())
            scene.collection.objects.link(c)
            c["part"] = T.PART = "wall"
            ST.openings(c, gone)
        random.seed(485)
        waits = ST.unfinished()
        T.PART = "floor"
        ST.S.disc("earth", ST.FLOOR, ST.C.radius(0) - ST.THICK + .03, .05)
        T.PART = "works"
        (ST.works_1 if stage == 1 else ST.works_2)()
        ST.R.placed(ST.CRANE, ST.S.crane)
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
