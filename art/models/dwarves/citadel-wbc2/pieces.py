"""Every piece of the clay Dwarf Citadel at one of its five levels, detailed and light (T401).

`load(level)` runs the solid of the approved views (art/concepts/dwarves/citadel-wbc2/stages/stages.py) and makes
a light twin of every shape. The building itself is read from the finished objects: a turned wall is a grid, and the
twin keeps some of its rows and columns, on the mean surface, without the holes. Timber, bricks and rods come from
the wrappers of the Armory and the Tower (../armory/pieces.py). Level 1 also gives its two building stages.
A Piece has a group (wall, props, works, crane, stock) and a chart, its place on the picture; surfaces are drawn
rolled out, in metres (`flat`), so a wall cut at any height finds the place of the finished one.
What a level keeps from the one below comes out with the same points. Metres, front -Y, up +Z, ground 0.
"""
import functools
import hashlib
import importlib.util
import math
import os
import pickle
import random
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


armory = module("armory_pieces", HERE.parent / "armory/pieces.py")
Piece, ROOT, UPWARD, alive, put_away = armory.Piece, armory.ROOT, armory.UPWARD, armory.alive, armory.put_away
CONCEPT = ROOT / "art/concepts/dwarves/citadel-wbc2"
TEAM = ("paint", "cloth")  # blue as approved: the game dyes it
PROPS = ("ring-left", "ring-right", "path")
# The relief of the clay is deeper than a normal picture can shade: measured on the approved front.
CLAYS = {"body": (.56, .55, .54), "wing": (.56, .55, .54), "gate": (.56, .55, .54), "disc": (.70, .70, .70)}
ROWS = {"body": (0, .9, 2.0, 3.2, 4.4, 5.6, 6.8)}


def columns(r):
    return 64 if r > 3 else 40 if r > 2.2 else 32 if r > 1.5 else 24 if r > .9 else 20


class Grid:
    """The points of a turned mesh in the world: rows of the profile times seg + 1 columns, round a straight axis."""

    def __init__(self, o, co=None, keep=None):
        self.seg, self.keep = o["seg"], keep
        n = self.n = self.seg + 1
        if co is None:
            co = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", co)
        co = self.co = np.asarray(co, float).reshape(-1, n, 3)
        self.rows = len(co)
        self.z = np.median(co[:, :, 2], axis=1)
        a, b = (self.seg // 4, 3 * self.seg // 4) if kind(o) == "foot" else (0, self.seg // 2)  # that of the gate gives way to the door
        mid = (co[:, a, :2] + co[:, b, :2]) / 2
        self.centre = np.repeat(mid.mean(0)[None], self.rows, 0)
        if np.ptp(self.z) > 3:  # the wings of level 3 lean
            self.centre = np.stack([np.polyval(np.polyfit(self.z, mid[:, k], 1), self.z) for k in (0, 1)], 1)
        out = co[0, self.seg // 2, :2] - self.centre[0]
        self.turn = math.atan2(out[0], -out[1])  # path posts are turned at random
        self.rad = np.hypot(*(co[:, :, :2] - self.centre[:, None]).transpose(2, 0, 1))
        self.nominal = np.median(self.rad, axis=1)
        a = o.data.attributes.get("crease")
        hole = np.zeros(self.rad.shape)
        if a and len(a.data) == hole.size:
            v = np.empty(hole.size, np.float32)
            a.data.foreach_get("value", v)
            hole = v.reshape(hole.shape)
        self.good = hole < .5
        self.run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(self.nominal), np.diff(self.z)))])
        self.wide = self.nominal.max()

    def angle(self, i):
        return 2 * math.pi * i / self.seg - math.pi

    def at(self, j, i, k=1.0, soft=True):
        """Point of the light skin; `soft`: the mean of the layers around, as the picture draws them."""
        r = self.rad[j, i]
        if soft:
            js = np.clip(np.arange(j - 15, j + 16, 3), 0, self.rows - 1)[:, None]
            step = max(1, self.seg // 192)
            cols = (i + np.array([-step, 0, step])) % self.seg
            ok = self.good[js, cols]
            off = (self.rad[js, cols] - self.nominal[js])[ok]
            r = self.nominal[j] + (np.clip(off.mean(), -.06, .06) if off.size else 0)
        a = self.angle(i) + self.turn
        v = Vector((self.centre[j, 0] + math.sin(a) * r * k, self.centre[j, 1] - math.cos(a) * r * k, max(0, self.co[j, i, 2])))
        return self.keep(v) if self.keep else v

    def height(self, z):
        """Row (with a fraction) at the height z."""
        return float(np.interp(z, self.z, np.arange(self.rows)))

    def between(self, x, i, k=1.0, soft=True):
        j = min(self.rows - 2, int(x))
        f = x - j
        run = self.run[j] * (1 - f) + self.run[j + 1] * f
        if f < 1e-6:
            return self.at(j, i, k, soft), run
        return self.at(j, i, k, soft).lerp(self.at(j + 1, i, k, soft), f), run


def points(o):
    return [v.co.copy() for v in o.data.vertices]


def kind(o):
    return o.name.split(".")[0]


class Maker(armory.Maker):
    def __init__(self, ST, level):
        self.ST, self.A, self.C, self.S, self.Y, self.T, self.L = ST, ST.A, ST.C, ST.S, ST.Y, ST.T, ST.L
        self.site, self.depth, self.made, self.out, self.count, self.stage, self.level = vars(self.S), 0, [], [], {}, 3, level
        self.halves, self.cuts, self.grids = {}, {}, {}
        Y, real, turned = self.Y, self.Y.mesh, self.Y.turned

        def mesh(name, verts, faces, mat, *a, **k):
            o = real(name, verts, faces, mat, *a, **k)
            self.made.append(o)
            if not self.depth and name == "fresh":
                self.fresh(o, mat)
            return o

        def tagged(name, profile, mat, m=Matrix(), wobble=0.028, seg=256, *a, **k):
            o = turned(name, profile, mat, m, wobble, seg, *a, **k)
            o["seg"] = seg
            if len(profile) == 91:  # the wing domes of level 4 are cut open right after this
                o["half"] = True
                self.halves[len(self.halves)] = [tuple(v.co) for v in o.data.vertices]
                o["half_id"] = len(self.halves) - 1
            return o
        Y.mesh = self.T.mesh = self.C.Y.mesh = mesh
        Y.turned = tagged
        for name in ("brick", "plate", "rod"):
            self.wrap(vars(Y), name)
        for name in ("disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(self.site, name)
        for m in (self.A, ST):  # they keep names of their own for these two
            m.bar, m.pole = self.S.bar, self.S.pole
        cut = self.A.cut

        def known(o, seg, top, inner=None, floor=0.0, gap=None):
            src = o["src"]
            top, gap = functools.cache(top), functools.cache(gap) if gap else None  # asked for every point of the wall
            new = cut(o, seg, top, inner, floor, gap)
            new["cut"] = src
            self.cuts[src] = seg, top, inner, floor, gap
            return new
        self.A.cut = known
        trim = ST.trim

        def trimmed(o):
            trim(o)
            o["trim"] = True
        ST.trim = trimmed

    def add(self, *a, **k):
        p = super().add(*a, **k)
        if p and p.high:
            p.first = p.high[0].data.vertices[0].co.copy()  # to follow it when its points are moved
        return p

    # ------------------------------------------------------------ the building, from its finished objects
    def twin(self, o, hosts):
        """Light pieces of one object; hosts: finds the shapes that are only drawn on it."""
        name, part, before = kind(o), o["part"], len(self.out)
        self.T.PART = part
        mat = o["mat"] if "mat" in o else next(k for k, v in self.T.M.items() if v == o.data.materials[0])
        if "half" in o:
            self.half(o, name, mat)
        elif "seg" in o:
            self.turned(o, name, part, mat, [o, *hosts(o)])
        else:
            getattr(self, "of_" + name)(o, part, mat, [o, *hosts(o)])
        return self.out[before:]

    def grid(self, o):
        keep, part = None, o["part"]
        if self.level > 3 and part.startswith("wing"):  # [35] upright towards the roof
            s, edge, low = -1 if part.endswith("left") else 1, self.L.CUT - .10, self.L.FLOOR - .3

            def keep(v):
                if v.z > low and v.x * s < edge:
                    v.x = s * edge
                return v
        return Grid(o, None, keep)

    def turned(self, o, name, part, mat, high):
        g = self.grid(o)
        if name == "dome":
            return self.round(g, name, mat, high)
        r, count, soft = g.wide, columns(g.wide), False
        chart, k = (name, part), None
        if name in ("body", "wing", "tower"):
            soft = True
            low, top = g.z[0], g.z[-1]
            n = max(1, round((top - low) / 1.3))
            zs = ROWS.get(name) or [low + (top - low) * i / n for i in range(n + 1)]
            if g.keep:
                edge = self.L.FLOOR - .3
                zs = sorted([*(z for z in zs if abs(z - edge) > .3), edge - .02, edge + .02])
            rows = [g.height(z) for z in zs]
        elif name == "foot":
            rows, chart = [0, 3, 4], (name, round(r, 1))
        elif name == "rim":
            rows, chart = [1, 3, 5], (name, round(r, 2))
        elif name == "ring":
            rows, chart = [1, 10, 12, 20, 22], name
        elif name == "floor":
            return self.fan(g, 32, 0, 40, mat, high)
        elif name == "disc":
            self.sheet("disc-side", mat, g, self.cols(g, 40), [0, 1, 3], 1, high, False)
            return self.flat_rings(g, "disc", mat, 40, [3, 4, 6, 9, 12, 15], high)
        elif name == "neck":
            rows, count, chart = [1, 2], 6, self.sample("neck", n=2)
        elif name == "collar":
            rows, count, chart = [1, 2, 3], 10, name
        elif name == "drum":
            tall = g.rows > 9
            rows = [0, 10, 20, 30, 35, 45, 55, 65, 70, 80, 90, 100] if tall else [0, 2, 4, 5, 7, 8]
            rows, count, chart = [min(q, g.rows - 1) for q in rows], 9, (name, self.next(name, 3))
        elif name == "top":
            return self.cap(g, mat, high)
        else:
            raise KeyError(name)
        k = .5 * (1 + 1 / math.cos(math.pi / count))
        p = self.sheet(chart, mat, g, self.cols(g, count), rows, k, high, soft)
        if soft:
            self.grids[o["src"]] = g, p, self.cols(g, count), rows, k
        return p

    def next(self, key, n):
        return self.sample(key, n=n)[-1]

    def cols(self, g, count):
        return [round(i * g.seg / count) for i in range(count + 1)]

    def sheet(self, chart, mat, g, cols, spots, k, high, soft):
        """Columns of rows on the turned surface, drawn rolled out. spots: rows, or a list of them for each column."""
        if not isinstance(spots[0], (list, tuple)):
            spots = [spots] * len(cols)
        verts, flat, m = [], [], len(spots[0])
        for i, col in zip(cols, spots):
            for j in col:
                v, run = g.between(j, i, k, soft)
                verts.append(v)
                flat.append((g.angle(i) * g.wide, run))
        faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(cols) - 1) for j in range(m - 1)]
        c = Vector((*g.centre.mean(0), 0))
        return self.add(chart, mat, verts, faces, high, flat, away=lambda q: Vector((q.x - c.x, q.y - c.y, 0)))

    def fan(self, g, count, edge, middle, mat, high):
        cols = self.cols(g, count)[:-1]
        verts = [g.at(middle, 0, 1, False), *(g.at(edge, i, 1.005, False) for i in cols)]
        self.add("floor", mat, verts, [(0, 1 + i, 1 + (i + 1) % count) for i in range(count)], high, [(v.x, v.y) for v in verts], away=UPWARD)

    def flat_rings(self, g, chart, mat, count, rows, high):
        cols, verts = self.cols(g, count)[:-1], []
        for j in rows:
            verts += [g.at(j, i, 1, False) for i in cols]
        faces = [(a * count + i, a * count + (i + 1) % count, (a + 1) * count + (i + 1) % count, (a + 1) * count + i) for a in range(len(rows) - 1) for i in range(count)]
        self.add(chart, mat, verts, faces, high, [(v.x, v.y) for v in verts], away=UPWARD)

    def cap(self, g, mat, high):
        """Red top of a path post."""
        n = 9
        cols = self.cols(g, n)[:-1]
        verts = [g.at(4, 0, 1, False), *(g.at(3, i, 1, False) for i in cols), *(g.at(1, i, 1.03, False) for i in cols)]
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
        self.add(self.sample("top", n=2), mat, verts, faces, high, away=UPWARD)

    def round(self, g, name, mat, high, rows=None, inside=False, clip=None):
        """A dome, drawn from above."""
        r = g.wide
        count, n = (40, 9) if r > 1.4 else (28, 7) if r > .95 else (22, 6)
        fine, k = g.rows - 3, .5 * (1 + 1 / math.cos(math.pi / count))
        rows = [1, 2] + [2 + round(fine * i / n) for i in range(1, n)] if rows is None else rows(n)
        cols, total = self.cols(g, count)[:-1], g.run[-1]
        verts, flat = [g.at(g.rows - 1, 0, 1, False)], [(0, 0)]
        for j in rows:
            for i in cols:
                verts.append(g.at(j, i, k, False))
                far, a = total - g.run[j], g.angle(i)
                flat.append((far * math.sin(a), -far * math.cos(a)))
        at = lambda j, i: 1 + j * count + i % count  # noqa: E731
        faces = [(0, at(len(rows) - 1, i), at(len(rows) - 1, i + 1)) for i in range(count)]
        faces += [(at(j, i), at(j, i + 1), at(j + 1, i + 1), at(j + 1, i)) for j in range(len(rows) - 1) for i in range(count)]
        c = Vector((*g.centre[0], g.z[0]))
        s = -1 if inside else 1
        p = self.add((name, round(r, 2), *clip[:1]) if clip else (name, round(r, 2)), mat, verts, faces, high, flat, away=lambda q: s * (q - c))
        if inside:
            p.scale = .2  # only black
        if clip:
            self.clip(p, clip[1])
        return p

    def half(self, o, name, mat):
        """[35] A wing dome of level 4, open to the roof."""
        co = np.array(self.halves[o["half_id"]]) + np.array(self.C.PLACE)
        g, s = Grid(o, co), -1 if o["part"].endswith("left") else 1
        self.round(g, name + " half", mat, [o], lambda n: [round(90 * i / n) for i in range(n)], name == "inside", (s, lambda v: s * v.x - self.L.CUT))

    def pick(self, o, wide, rows, cols, close=False):
        """Some points of a mesh made of rows of `wide` points."""
        co, n = points(o), len(cols)
        verts = [co[j * wide + i] for j in rows for i in cols]
        m = n if close else n - 1
        return verts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(m)]

    def of_arch(self, o, part, mat, high):
        wide = len(o.data.vertices) // 81
        rows = [0, 8, 16, 24, 31, 36, 40, 44, 49, 56, 64, 72, 80]
        verts, faces = self.pick(o, wide, rows, [0, 2, 6, 8])
        a, b = (Vector(o.data.vertices[i].co) for i in (3, 80 * wide + 3))
        self.add(self.sample("arch", round((a - b).length, 1), n=2), mat, verts, faces, high, away=self.outside(o))

    def outside(self, o):
        """Where the front of a frame looks: away from its own back."""
        co, wide = points(o), len(o.data.vertices) // 81
        front = sum((co[i * wide + 4] - co[i * wide] / 2 - co[i * wide + 8] / 2 for i in range(81)), Vector()).normalized()
        o["out"] = front
        return lambda c: front

    def of_porch(self, o, part, mat, high):
        verts, faces = self.pick(o, 49, [0, 1], [0, 8, 14, 19, 24, 29, 34, 40, 48])
        c = sum(verts, Vector()) / len(verts)
        self.add("porch", mat, verts, faces, high, away=lambda q: Vector((q.x - c.x, 0, q.z - c.z + .8)))

    def of_ball(self, o, part, mat, high):
        co = points(o)
        r = (co[0] - co[20 * 28]).length / 2
        n = 10 if r > .2 else 7
        ring = [round(28 * i / n) for i in range(n)]
        rows = (4, 8, 12, 16) if r > .1 else (6, 14)
        verts = [co[0], *(co[j * 28 + i] for j in rows for i in ring), co[20 * 28]]
        m, last = len(rows), len(verts) - 1
        faces = [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
        faces += [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(last, 1 + (m - 1) * n + i, 1 + (m - 1) * n + (i + 1) % n) for i in range(n)]
        self.add(self.sample("ball", mat, round(r, 2), n=2), mat, verts, faces, high)

    def of_torus(self, o, part, mat, high):
        co = points(o)
        r = (co[0] - co[48 * 10]).length / 2
        n = 28 if r > 1 else 8
        verts = [co[round(96 * i / n) * 10 + j] for i in range(n) for j in (0, 3, 7)]
        faces = [(i * 3 + j, i * 3 + (j + 1) % 3, (i + 1) % n * 3 + (j + 1) % 3, (i + 1) % n * 3 + j) for i in range(n) for j in range(3)]
        self.add(self.sample("torus", round(r, 1), n=1), mat, verts, faces, high)

    def of_banner(self, o, part, mat, high):
        for h in high:
            h["out"] = (0, -1, 0)
        rows, cols = [0, 10, 20, 28, 36, 44, 50, 55, 58, 60], [0, 10, 20, 30, 40]
        verts, faces = self.pick(o, 41, rows, cols)
        flat = [(v.x - verts[2].x, v.z) for v in verts]
        self.add("banner", mat, verts, faces, high, flat, away=lambda c: Vector((0, -1, 0)))
        self.add("banner", mat, [v + Vector((0, .02, 0)) for v in verts], faces, high, flat, away=lambda c: Vector((0, 1, 0)))

    def aside(self, o, part):
        """Which side of its bridge a wall is on."""
        both = [q for q in self.scene if q["part"] == part and kind(q) in ("wall", "foot")]
        mean = lambda q: sum(points(q), Vector()) / len(q.data.vertices)  # noqa: E731
        out = mean(o) - sum((mean(q) for q in both), Vector()) / len(both)
        out.z = 0
        o["out"] = out.normalized()
        return lambda c: out

    def of_wall(self, o, part, mat, high):
        n = len(o.data.vertices) // 71
        rows, cols = [0, 35, 70], [round((n - 1) * i / 3) for i in range(4)]
        verts, faces = self.pick(o, n, rows, cols)
        a, far = points(o)[0], lambda v: math.hypot(v.x - verts[0].x, v.y - verts[0].y)
        out = self.aside(o, part)
        self.add(("bridge", part, self.next(("bridge", part), 2)), mat, verts, faces, high, [(far(v), v.z) for v in verts], away=out)
        del a

    def of_foot(self, o, part, mat, high):
        n = len(o.data.vertices) // 5
        verts, faces = self.pick(o, 5, [round((n - 1) * i / 3) for i in range(4)], [1, 3, 4])
        out = self.aside(o, part)
        self.add(("bridge foot", part.split("-")[1], self.next(("bridge foot", part), 2)), mat, verts, faces, high, away=lambda c: out(c) + Vector((0, 0, .2)))

    def of_edge(self, o, part, mat, high):
        verts, faces = self.pick(o, 6, [round(96 * i / 14) for i in range(15)], [0, 1, 4, 5])
        c = sum(verts, Vector()) / len(verts)
        s = -1 if part.endswith("left") else 1
        self.add("edge" + part[4:], mat, verts, faces, high, away=lambda q: (q - c) * Vector((0, 1, 1)).normalized().length * .2 + Vector((-s, 0, 0)))

    def of_sill(self, o, part, mat, high):
        o["out"] = (0, 0, 1)
        verts = points(o)[::4]
        self.add("sill" + part[4:], mat, verts, [tuple(range(len(verts)))], high, [(v.x, v.y) for v in verts], away=UPWARD)

    # ------------------------------------------------------------ cutting
    def clip(self, p, value):
        """Keep the part of a drawn piece where value(point) >= 0."""
        verts, flat, faces, cut = list(p.verts), list(p.flat), [], {}
        val = [value(v) for v in verts]

        def cross(a, b):
            key = min(a, b), max(a, b)
            if key not in cut:
                a, b = key
                f = val[a] / (val[a] - val[b])
                cut[key] = len(verts)
                verts.append(verts[a].lerp(verts[b], f))
                flat.append(tuple(x + (y - x) * f for x, y in zip(flat[a], flat[b])))
            return cut[key]
        for f in p.faces:
            g = []
            for a, b in zip(f, f[1:] + f[:1]):
                if val[a] >= 0:
                    g.append(a)
                if (val[a] >= 0) != (val[b] >= 0):
                    g.append(cross(a, b))
            g = [i for n, i in enumerate(g) if (verts[i] - verts[g[n - 1]]).length > 1e-4]
            if len(g) > 2:
                faces.append(tuple(g))
        used = sorted({i for f in faces for i in f})
        to = {v: i for i, v in enumerate(used)}
        p.verts, p.flat, p.faces = [verts[i] for i in used], [flat[i] for i in used], [tuple(to[i] for i in f) for f in faces]

    def lowered(self, new):
        """A round wall under work: the finished one up to its cut, same points and places."""
        src = new["cut"]
        seg, top, inner, floor, gap = self.cuts[src]
        grid, p, cols, rows, k = self.grids[src]
        part, stage, T = new["part"], self.stage, self.T
        T.PART, high = part, [new]
        c = Vector((*grid.centre[0], 0))
        cols = set(cols)
        tops = [top(i % seg) for i in range(seg + 1)]
        cols |= {j for i in range(seg) if abs(tops[i + 1] - tops[i]) > .08 for j in (i, i + 1)}
        low = lambda i: (gap(i % seg) if gap else None) or 0  # noqa: E731
        door = [i for i in range(seg) if low(i)]
        if door:
            a, b = door[0], door[-1]
            cols |= {round(a + (b - a) * f) for f in (0, .02, .06, .13, .22, .34, .5, .66, .78, .87, .94, .98, 1)} | {a - 1, b + 1}
        cols = sorted(cols)
        spots = []
        for i in cols:
            end, start = grid.height(tops[i] - .012), grid.height(low(i)) if low(i) else 0
            col = [min(end, max(start, float(j))) for j in rows]
            col[-1] = end
            spots.append(col)
        first = len(self.out)
        self.sheet(p.chart, p.mat, grid, cols, spots, k, high, True).like = p
        edge = [grid.between(col[-1], i, k)[0] for col, i in zip(spots, cols)]
        name = f"{part}-{stage}"
        bumpy = lambda v: v + Vector((0, 0, .05 * noise.noise(v * 4.5) + .03 * noise.noise(v * 12)))  # noqa: E731
        rings, inside, under, wide = [], [], [], grid.wide * .6
        for i, e in zip(cols, edge):
            a, t = grid.angle(i), tops[i]
            end = c + T.around(a, inner(t) + .035, t)
            mid = Vector((*e.lerp(end, .5)[:2], t))
            rings.append([e, bumpy(mid), bumpy(end)])
            base = min(low(i) or floor, t - .02)
            col = [(c + T.around(a, inner(z), z), (a * wide, z)) for z in (t, (t + base) / 2, base)]
            col[0] = (rings[-1][-1], col[0][1])
            inside.append(col)
            under.append([(col[-1][0], (a * 2, 0)), (grid.between(grid.height(low(i)), i, k)[0], (a * 2, .6))])
        steps = [n for n in range(len(cols) - 1) if cols[n + 1] - cols[n] == 1 and abs(rings[n][0].z - rings[n + 1][0].z) > .07]
        for n, i in enumerate(steps):  # the upright end of a layer, drawn from the side
            verts, up = [*rings[i], *rings[i + 1]], rings[i][0].z < rings[i + 1][0].z
            side = T.around(grid.angle(cols[i]) + (-math.pi / 2 if up else math.pi / 2), 1, 0)
            self.add(f"{name}-step-{n}", p.mat, verts, [(j, 3 + j, 4 + j, 1 + j) for j in range(2)], high, [((v - c).xy.length, v.z) for v in verts], away=lambda q, side=side: side)
        for n, (i, j) in enumerate(zip([0, *(s + 1 for s in steps)], [*(s + 1 for s in steps), len(cols)])):
            if j - i > 1:
                verts = [v for r in rings[i:j] for v in r]
                self.add(f"{name}-top-{n}", p.mat, verts, [(q * 3 + r, q * 3 + 3 + r, q * 3 + 4 + r, q * 3 + 1 + r) for q in range(j - i - 1) for r in range(2)], high, [(v.x, v.y) for v in verts], away=UPWARD)
        q = self.add(f"{name}-inside", p.mat, [v[0] for col in inside for v in col], [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(len(cols) - 1) for j in range(2)],
                     high, [v[1] for col in inside for v in col], away=lambda q: Vector((c.x - q.x, c.y - q.y, 0)))
        q.scale = .55
        if door:
            pick = [n for n, i in enumerate(cols) if low(i)]
            verts, flat = [v[0] for n in pick for v in under[n]], [v[1] for n in pick for v in under[n]]
            self.add(f"{name}-arch", p.mat, verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pick) - 1)], high, flat, away=lambda q: Vector((0, 0, -1)))
        return self.out[first:]

    def arc(self, o, ring):
        """A piece of the blue roof ring as it waits on the ground (stages.py, arcs); ring: grid of the finished one."""
        g, rows = ring, [1, 10, 12, 20, 22]
        mid = g.seg // 2
        cols = [mid + d for d in (-35, -23, -12, 0, 12, 23, 35)]
        self.T.PART = "stock"
        move = -Vector(self.C.PLACE)
        p = self.sheet("ring", "paint", g, cols, rows, 1.0, [o], False)
        ends = [p.verts[:5], p.verts[-5:]]
        under = [p.verts[i * 5 + j] for i in range(len(cols)) for j in (4, 0)]
        self.add("arc under", "paint", under, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(cols) - 1)], [o], away=lambda c: Vector((0, 0, -1)))
        c = sum(p.verts, Vector()) / len(p.verts)
        for n, e in enumerate(ends):
            self.add(("arc end", n), "paint", e, [(0, 1, 2, 3, 4)], [o], away=lambda q: Vector((q.x - c.x, 0, 0)))
        for q in self.out[-4:]:  # the four just made
            q.verts = [v + move for v in q.verts]


def concept(level=1, stage=3, media=""):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(level), str(stage), "none", "none", str(media), "1"]
    ST = module("citadel_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    return ST


def keep(store, objects, rows):
    """Written beside and renamed, the pickle last: the light and the high model of a level may run together."""
    for suffix, write in ((".blend", lambda p: bpy.data.libraries.write(str(p), set(objects), fake_user=True)), (".pickle", lambda p: p.write_bytes(pickle.dumps(rows)))):
        own = store.with_name(f"{store.name}-{os.getpid()}{suffix}")
        write(own)
        own.replace(store.with_suffix(suffix))


def stored(name, *more):
    """Where a result is kept, by the scripts it comes from: old ones are never used by mistake."""
    code = b"".join(p.read_bytes() for d in ("citadel-wbc2", "armory", "tower-dwarf") for p in sorted((ROOT / "art/concepts/dwarves" / d).rglob("*.py")))
    code += b"".join(p.read_bytes() for p in (HERE.parent / "armory/pieces.py", HERE.parent / "tower-dwarf/pieces.py", *more))
    path = Path.home() / ".cache/warlords-citadel-solid" / f"{name}-{hashlib.sha256(code).hexdigest()[:12]}"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def solid(ST, m, level):
    """Build the finished level, or take it from the last run: the same solid serves every step (a minute each time)."""
    scene, T, store = bpy.context.scene, ST.T, stored(level)
    if store.with_suffix(".pickle").exists():
        T.M["silver"] = T.Graph("silver").finish((0.62, 0.61, 0.60), 0.55, metal=0.2)  # as build() makes it
        with bpy.data.libraries.load(str(store.with_suffix(".blend"))) as (_, to):
            to.objects = _.objects
        whole = sorted(to.objects, key=lambda o: o["src"])
        for o in whole:
            scene.collection.objects.link(o)
            o.data.materials[0] = T.M[o["mat"]]
        saved = pickle.loads(store.with_suffix(".pickle").read_bytes())
        m.halves, m.count = saved["halves"], saved["count"]
        for q in saved["pieces"]:
            p = Piece(q["chart"], q["mat"], q["verts"], q["faces"], [whole[i] for i in q["high"]], q["flat"], q["smooth"])
            p.part, p.first = q["part"], Vector(q["first"])
            m.out.append(p)
        return whole
    ST.L.build()
    whole = [o for o in scene.objects if o.type == "MESH"]
    for n, o in enumerate(whole):
        o["src"], o["mat"] = n, next(k for k, v in T.M.items() if v == o.data.materials[0])
    rows = [{"chart": p.chart, "mat": p.mat, "verts": [tuple(v) for v in p.verts], "faces": p.faces, "high": [o["src"] for o in p.high], "flat": p.flat,
             "smooth": p.smooth, "part": p.part, "first": tuple(p.first)} for p in m.out]
    keep(store, whole, {"halves": m.halves, "count": m.count, "pieces": rows})
    return whole


def look_out(o):
    if kind(o) == "disc":
        o["out"] = (0, 0, 1)
    armory.look_out(o)


def load(level=1, site=True):
    """As make(), which works once for each state of the scripts: baking starts from its result."""
    store = stored(f"pieces-{level}{'-site' if site and level == 1 else ''}", Path(__file__))
    if store.with_suffix(".pickle").exists():
        ST = concept(level)
        ready(ST)
        with bpy.data.libraries.load(str(store.with_suffix(".blend"))) as (have, to):
            to.objects = have.objects
        objects = {o["at"]: o for o in to.objects}
        for o in objects.values():
            bpy.context.scene.collection.objects.link(o)
            o.data.materials[0] = ST.T.M[o["mat"]]
        stages = {}
        for stage, rows in pickle.loads(store.with_suffix(".pickle").read_bytes()).items():
            stages[stage] = []
            for q in rows:
                p = Piece(q["chart"], q["mat"], q["verts"], q["faces"], [objects[i] for i in q["high"]], q["flat"], q["smooth"])
                p.part, p.group, p.matrix_world = q["part"], q["group"], Matrix(q["matrix"])
                if q["scale"]:
                    p.scale = q["scale"]
                stages[stage].append(p)
        return stages, ST.T.M
    stages, M = make(level, site)
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    names = {v: k for k, v in M.items()}
    for n, o in enumerate(objects):
        o["at"], o["mat"] = n, names[o.data.materials[0]]
    rows = {stage: [{"chart": p.chart, "mat": p.mat, "verts": [tuple(v) for v in p.verts], "faces": p.faces, "high": [o["at"] for o in p.high], "flat": p.flat, "smooth": p.smooth,
                     "part": p.part, "group": p.group, "matrix": [tuple(v) for v in p.matrix_world], "scale": getattr(p, "scale", None)} for p in pieces] for stage, pieces in stages.items()}
    keep(store, objects, rows)
    return stages, M


def ready(ST):
    """Materials for the bake, after the solid is built: the clays are copies of each other."""
    M = ST.T.M
    if "silver" not in M:
        M["silver"] = ST.T.Graph("silver").finish((0.62, 0.61, 0.60), 0.55, metal=0.2)  # as build() makes it
    for name, tint in CLAYS.items():
        ST.Y.over(M[name], "MULTIPLY", tint)
    # A black metal gives back no light at all: the slot of a window stays black without a second material.
    next(n for n in M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1


def make(level=1, site=True):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces (1 and 2 only at level 1, with `site`), and the materials."""
    ST = concept(level)
    T, C, scene = ST.T, ST.C, bpy.context.scene
    place = Vector(C.PLACE)
    m = Maker(ST, level)
    whole = m.scene = solid(ST, m, level)
    ready(ST)
    for p in m.out:  # made before the building was moved to its place
        p.verts = [v + place for v in p.verts]
        p.first = p.first + place
    done = {p.high[0]["src"] for p in m.out}
    middle = lambda o: sum((v.co.xy for v in o.data.vertices), Vector((0, 0))) / len(o.data.vertices)  # noqa: E731
    drawn = [o for o in whole if kind(o) in ("inside", "emblem", "band") and "half" not in o]
    where = {o: middle(o) for o in drawn if kind(o) == "band"}

    def hosts(o):
        k = kind(o)
        if k in ("body", "wing", "tower"):
            return [q for q in drawn if kind(q) == "inside" and q["part"] == o["part"]]
        if k == "banner":
            return [q for q in drawn if kind(q) == "emblem" and q["part"] == o["part"]]
        if k == "drum" and where:
            c = middle(o)
            return [q for q, w in where.items() if (w - c).length < .3]
        return []
    ring = None
    for o in whole:
        if o["src"] not in done and o not in drawn:
            m.twin(o, hosts)
            if kind(o) == "ring":
                ring = m.grid(o)
    print(f"LEVEL {level} ready, {time.process_time():.0f} s of work", flush=True)
    finished = m.out
    for p in finished:
        for v in p.verts:
            v.z = max(v.z, 0)
    stages, hidden = {3: finished}, list(whole)
    start = [o.data.vertices[0].co.copy() for o in whole]
    of = {}
    for p in finished:
        of.setdefault(p.high[0]["src"], []).append(p)
    for stage in (1, 2) if level == 1 and site else ():
        ST.STAGE = ST.A.STAGE = ST.S.STAGE = m.stage = stage
        m.out, m.cuts = [], {}
        put_away(scene)
        for o in whole:
            c = o.copy()
            c.data = o.data.copy()  # stages.py moves and cuts them
            scene.collection.objects.link(c)
        copies = set(scene.objects)
        random.seed(392)
        waits = ST.unfinished()
        T.PART = "works"
        (ST.works_1 if stage == 1 else ST.works_2)()
        lying = {o for group in waits.values() for o in group}
        for o in scene.objects:
            if o not in lying:
                ST.shift(o, place)
        ST.crane()
        ST.stock(waits)
        for p in m.out:  # timber and the like: follow what stages.py did with them
            if p.high and alive(p.high[0]):
                o = p.high[0]
                move = o.data.vertices[0].co - p.first
                p.verts = [v + move for v in p.verts]
                p.matrix_world, p.part = o.matrix_world.copy(), o["part"]
        m.out = [p for p in m.out if alive(p.high[0])]
        made = {p.high[0].name for p in m.out}
        for o in [o for o in scene.objects if o.type == "MESH" and o.name not in made]:
            if "cut" in o:
                new = m.lowered(o)
            elif kind(o) == "ring" and o["part"] == "stock":
                before = len(m.out)
                m.arc(o, ring)
                new = m.out[before:]
            elif "src" in o:
                new, move = [], Vector() if "trim" in o else o.data.vertices[0].co - start[o["src"]]  # cut ones stay, and may have lost their first point
                for p in of.get(o["src"], ()):
                    q = Piece(p.chart, p.mat, [v + move for v in p.verts], p.faces, p.high, p.flat, p.smooth)
                    q.part = o["part"]
                    new.append(q)
                m.out += new
            elif "seg" in o:  # domes that wait on the ground
                new = m.twin(o, lambda o: [])
            else:
                continue
            for p in new:
                p.matrix_world, p.part = o.matrix_world.copy(), o["part"]
                if "trim" in o:  # nothing of wings and gate stands inside the main wall
                    top = ST.WALL[2] - .05 if stage == 2 else 99
                    m.clip(p, lambda v: max((v - place).xy.length - C.body_r(v.z) + .32, v.z - top))
        m.out = [p for p in m.out if p.faces]
        hidden += [o for o in scene.objects if o not in copies]
        for c in copies:
            if alive(c):
                bpy.data.objects.remove(c)
        for me in [me for me in bpy.data.meshes if not me.users]:
            bpy.data.meshes.remove(me)
        print(f"STAGE {stage} ready, {time.process_time():.0f} s of work", flush=True)
        stages[stage] = m.out
    put_away(scene)
    for o in hidden:
        scene.collection.objects.link(o)
        look_out(o)
    for pieces in stages.values():
        for p in pieces:
            p.group = p.part if p.part in ("works", "crane", "stock") else "props" if p.part in PROPS else "wall"
    return stages, T.M
