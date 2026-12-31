"""Pieces of the High Elf buildings (T704), on top of those of the Humans (`art/models/humans/buildings/kit.py`): walls laid in courses on any plan, golden crowns,
pointed arches, twisted spires, tubes that bend, balls and leaves. Metres of the art, front -Y, ground 0."""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

_f = Path(__file__).resolve().parents[3] / "humans/buildings/kit.py"
_s = importlib.util.spec_from_file_location("kit_humans", _f)
_h = importlib.util.module_from_spec(_s)
sys.modules["kit_humans"] = _h
_s.loader.exec_module(_h)
from kit_humans import COURSE, UP, Face, Piece, corners_of, flat_uv, on_picture, polygon, unit, vec  # noqa: E402,F401

STEP = .95                                                      # height of one course of a wall


def circle(r, n=24, start=0.0):
    a = start + np.arange(n) * math.tau / n
    return np.stack([np.cos(a), np.sin(a)], 1) * r


def lobes(r, count=8, deep=.10, each=4, start=0.0):
    """A plan of round lobes side by side, as a flower."""
    n = count * each
    t = np.arange(n) / each
    q = np.abs(np.sin(math.pi * t)) ** .62
    a = start + t * math.tau / count
    return np.stack([np.cos(a), np.sin(a)], 1) * (r * (1 - deep + deep * q))[:, None]


def pointed(wide, high, spring=.42, k=6):
    """The outline of a pointed arch from the lower right over the tip to the lower left: (x, z). spring: where it begins to bend."""
    w = wide / 2
    z0 = min(high * spring, high - w * 1.02)
    c = ((high - z0) ** 2 - w * w) / (2 * w)                    # each side is part of a circle round a point beyond the middle
    end = math.atan2(high - z0, c)
    side = [((w + c) * math.cos(a) - c, z0 + (w + c) * math.sin(a)) for a in np.linspace(0, end, k + 1)]
    side[-1] = (0, high)
    return [(w, 0)] + side + [(-x, z) for x, z in side[-2::-1]] + [(-w, 0)]


def outward(piece):
    """Every face of a solid without hollows turned to the outside."""
    c = np.concatenate([f.co for f in piece.faces]).mean(0)
    for i, f in enumerate(piece.faces):
        if f.normal() @ (f.co.mean(0) - c) < 0:
            piece.faces[i] = polygon(f.co[::-1])
    return piece


class Building(_h.Building):
    def turned(self, *a, lids=True, **k):
        """lids: closed at both ends; without them for a rim with something in it."""
        p = super().turned(*a, **k)
        if not lids:
            p.faces[:] = [f for f in p.faces if len(f.co) < 5]
        return p

    def courses(self, mat, ring, z0, z1, centre=(0, 0), step=STEP, thick=.5, phase="wall", foot=None, smooth=True, skip=None, cap=True):
        """A wall round `centre`, in level courses that are open inside. ring(z): its plan there, against the clock. foot: material of the lowest 2.9 m."""
        c = np.array((*centre, 0.0))
        rows = max(1, round((z1 - z0) / step))
        marks = np.linspace(z0, z1, rows + 1)
        if foot and z0 < 2.9 < z1:
            marks = np.concatenate([np.linspace(z0, z0 + 2.9, 4), np.linspace(z0 + 2.9, z1, max(1, round((z1 - z0 - 2.9) / step)) + 1)[1:]])
        long = np.r_[0, np.cumsum(np.linalg.norm(np.roll(ring((z0 + z1) / 2), -1, 0) - ring((z0 + z1) / 2), axis=1))]
        new = []
        for i, (a, b) in enumerate(zip(marks, marks[1:])):
            low, high = (np.column_stack([ring(z), np.full(len(ring(z)), z)]) + c for z in (a, b))
            n, faces = len(low), []
            def out(p):
                d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
                return np.stack([d[:, 1], -d[:, 0], np.zeros(n)], 1) / np.linalg.norm(d, axis=1, keepdims=True)
            lean = (np.linalg.norm(low[:, :2] - c[:2], axis=1) - np.linalg.norm(high[:, :2] - c[:2], axis=1)) / (b - a)
            na, nb = (np.array([unit(v + UP * s) for v, s in zip(out(p), lean)]) for p in (low, high))
            for j in range(n):
                k = (j + 1) % n
                if skip and skip(((low[j] + low[k]) / 2 + (high[j] + high[k]) / 2) / 2):
                    continue
                co = [low[j], low[k], high[k], high[j]]
                uv = [(long[j], a - z0), (long[j + 1], a - z0), (long[j + 1], b - z0), (long[j], b - z0)]
                faces.append(Face(co, uv, [na[j], na[k], nb[k], nb[j]]) if smooth else Face(co, uv))
            inner_low, inner_high = low - out(low) * thick, high - out(high) * thick
            for j in range(n):
                k = (j + 1) % n
                faces.append(polygon([high[j], high[k], inner_high[k], inner_high[j]]))
                faces.append(polygon([inner_low[k], inner_low[j], inner_high[j], inner_high[k]]))
            new.append(self.add(foot if foot and a < z0 + 2.8 else mat, faces, phase, solid=False))
        return new

    def disc(self, mat, ring, z, centre=(0, 0), phase="trim", along=None):
        p = np.column_stack([ring, np.full(len(ring), z)]) + (*centre, 0)
        c = p.mean(0)                                           # in slices from the middle, all in one direction of the tile
        flat = lambda q: Face(q, [(v[0], v[1]) for v in q], np.tile(UP, (3, 1)))  # noqa: E731
        return self.add(mat, [flat(np.array([c, a, b])) for a, b in zip(p, np.roll(p, -1, 0))], phase, solid=False)

    def hoop(self, mat, z0, z1, ring, out=.12, deep=.4, centre=(0, 0), phase="trim", flare=0.0, smooth=True):
        """A band round a wall. ring: the plan of the wall; out: metres it stands before it, flare: more at its upper edge."""
        c = np.array((*centre, 0.0))
        d = np.roll(ring, -1, 0) - np.roll(ring, 1, 0)
        o = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)
        at = lambda by, z: np.column_stack([ring + o * by, np.full(len(ring), z)]) + c  # noqa: E731
        a, b, e, f = at(out, z0), at(out + flare, z1), at(-deep, z1), at(-deep, z0)
        side = np.column_stack([o, np.zeros(len(o))])
        long, n, faces = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1) / 2)], len(ring), []
        for j in range(n):
            k = (j + 1) % n
            uv = [(long[j], 0), (long[j + 1], 0), (long[j + 1], z1 - z0), (long[j], z1 - z0)]
            faces.append(Face([a[j], a[k], b[k], b[j]], uv, [side[j], side[k], side[k], side[j]]) if smooth else Face([a[j], a[k], b[k], b[j]], uv))
            faces += [polygon([b[j], b[k], e[k], e[j]]), polygon([f[j], f[k], a[k], a[j]]), polygon([e[j], e[k], f[k], f[j]])]
        return self.add(mat, faces, phase, solid=False)

    def surface(self, mat, grid, phase="top", ends=True, name="", closed=True, tile=1.0):
        """A smooth skin over rows of rings, grid[row][corner][3]; seen from outside each ring runs against the clock round the way of the rows."""
        g = np.asarray(grid, float)
        n = g.shape[1]
        du = np.roll(g, -1, 1) - np.roll(g, 1, 1)
        if not closed:
            du[:, 0], du[:, -1] = g[:, 1] - g[:, 0], g[:, -1] - g[:, -2]
        dv = np.gradient(g, axis=0)
        no = np.cross(du, dv)
        size = np.linalg.norm(no, axis=2, keepdims=True)
        way = np.gradient(g.mean(1), axis=0)[:, None]
        no = np.where(size > 1e-9, no / np.maximum(size, 1e-9), way / np.maximum(np.linalg.norm(way, axis=2, keepdims=True), 1e-9))
        around = np.linalg.norm(np.roll(g, -1, 1) - g, axis=2).max(0)
        u, v = np.r_[0, np.cumsum(around)] * tile, np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=2).max(1))] * tile
        faces = []
        for i in range(len(g) - 1):
            for j in range(n if closed else n - 1):
                k = (j + 1) % n
                co = np.array([g[i, j], g[i, k], g[i + 1, k], g[i + 1, j]])
                uv = np.array([(u[j], v[i]), (u[j + 1], v[i]), (u[j + 1], v[i + 1]), (u[j], v[i + 1])])
                nn = np.array([no[i, j], no[i, k], no[i + 1, k], no[i + 1, j]])
                keep = [m for m in range(4) if np.linalg.norm(co[m] - co[m - 1]) > 1e-4]
                if len(keep) > 2:
                    faces.append(Face(co[keep], uv[keep], nn[keep]))
        if ends:
            for ring, turn in ((g[0], -1), (g[-1], 1)):
                if np.ptp(ring, 0).max() > .02:
                    faces.append(polygon(ring[::turn]))
        return self.add(mat, faces, phase, solid=False, name=name)

    def tube(self, mat, path, radii, n=7, phase="top", flat=1.0, side=None, name="", wave=None, tile=1.0):
        """A round bar along a path; radii: one for each point. flat: thinner across `side`. wave(i, angle): the radius times this."""
        p, r = np.asarray(path, float), np.broadcast_to(np.asarray(radii, float), len(path))
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        s = np.asarray(side, float) if side is not None else np.cross(t[0], vec(0, 0, 1) if abs(t[0][2]) < .9 else vec(1, 0, 0))
        rows = []
        for i in range(len(p)):
            s = unit(s - t[i] * (s @ t[i]))
            q = np.cross(t[i], s)
            a = np.arange(n) * math.tau / n
            k = np.array([wave(i, x) for x in a]) if wave else np.ones(n)
            rows.append(p[i] + (np.cos(a)[:, None] * s * flat + np.sin(a)[:, None] * q) * (r[i] * k)[:, None])
        return self.surface(mat, rows, phase, name=name, tile=tile)

    def ball(self, at, r, mat="gold", phase="top", n=10, rows=6, tall=1.0, low=-1.0):
        """A ball, `at` its middle; low: from where on it is there (-1 all of it, 0 the upper half)."""
        a = np.linspace(math.asin(max(low, -.999)), math.pi / 2 - 1e-3, rows)
        return self.turned(mat, at, [(math.sin(x) * r * tall, max(math.cos(x) * r, .0001 if x > 1.5 else 0)) for x in a], n, phase, solid=False)

    def spire(self, at, high, r, phase="top", turns=2.6, base=True, n=10):
        """The twisted golden point on every roof."""
        c = np.asarray(at, float)
        if base:
            self.turned("gold", c, [(-.05, r * 1.5), (r * .5, r * 1.5), (r * .75, r * 1.0)], n, phase, solid=False)
            c = c + UP * r * .6
        rows, m = [], 17
        for i in range(m):
            t = i / (m - 1)
            a = np.arange(n) * math.tau / n
            size = r * ((1 - t) ** .8 * (.92 + .35 * math.sin(math.pi * min(1, t * 2.2))) + .02)
            turn = t * turns * math.tau
            k = 1 + .24 * np.cos(2 * (a - turn))
            off = .10 * size * np.array((math.cos(turn), math.sin(turn), 0))
            rows.append(c + UP * (high * t) + off + np.stack([np.cos(a), np.sin(a), 0 * a], 1) * (size * k)[:, None])
        return self.surface("gold", rows, phase)

    def crown(self, z, r, high=1.5, count=14, centre=(0, 0), ball=.20, n=28, mat="gold", under=True, top=True, thick=.34, teeth=.5, phase="trim", late="top"):
        """The golden battlements: ring, merlons, and below them balls on brackets. r: the wall under it; z: foot of the ring."""
        c = np.array((*centre, 0.0))
        out = r + .42 * high / 1.5
        body = high * (1 - teeth) if top else high
        self.hoop(mat, z, z + body, circle(out - .1, n), .1, thick, centre, phase, flare=.05 * high)
        for i in range(count if top else 0):
            a = (i + .5) * math.tau / count
            w = math.pi * out / count * .58
            f, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
            ring = lambda o, i_, z_, k: [c + f * i_ - s * w * k + UP * z_, c + f * o - s * w * k + UP * z_, c + f * o + s * w * k + UP * z_, c + f * i_ + s * w * k + UP * z_]  # noqa: E731
            self.loft(mat, ring(out + .05 * high, out - thick - .08, z + body - .03, 1), ring(out + .10 * high, out - thick + .02, z + high, .96), late, solid=False)
        if under:
            m = count * 2 if count < 16 else round(count * 1.5)
            for i in range(m):
                a = i * math.tau / m
                f = vec(math.cos(a), math.sin(a), 0)
                self.ball(c + f * (r + ball * 1.05) + UP * (z - ball * 1.25), ball, mat, phase, 6, 4)
                if i % 2 == 0:
                    self.beam(mat, c + f * (r + ball * .6) + UP * (z - ball * 3.4), c + f * (r + ball * .8) + UP * z, ball * 1.2, ball * 1.3, across=vec(-f[1], f[0], 0), phase=phase)
        return out

    def arch(self, at, out, wide, high, leaf="archdoor", frame="blue", bar=.5, stand=.35, deep=1.2, phase="trim", spring=.42, k=6, point=0.0, lean=0.0):
        """A pointed doorway: `at` the middle of its foot on the wall, `out` where it looks. leaf: a drawing, or "void"."""
        n, at = unit(out), np.asarray(at, float)
        s = np.cross(UP, n)
        place = lambda x, z, d: at + s * x + UP * z + n * (d - lean * z)  # noqa: E731
        inner, outer = pointed(wide, high, spring, k), pointed(wide + 2 * bar, high + bar * 1.25 + point, spring * high / (high + bar), k)
        co = np.array([place(x, z, stand * .35) for x, z in inner])
        f = Face(co, [((x + wide / 2) / wide, z / high) for x, z in inner])
        half = len(inner) // 2                                  # two halves, each convex enough to be cut in fans
        self.add(leaf, [Face(co[:half + 1].tolist() + [place(0, 0, stand * .35)], f.uv[:half + 1].tolist() + [(.5, 0)]), Face([place(0, 0, stand * .35)] + co[half:].tolist(), [(.5, 0)] + f.uv[half:].tolist())], phase, solid=False)
        for (a, b), (c, d) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
            front = [place(*a, stand), place(*c, stand), place(*d, stand), place(*b, stand)]
            back = [p - n * deep for p in front]
            faces = [polygon(front), polygon([front[1], back[1], back[2], front[2]]), polygon([front[3], back[3], back[0], front[0]])]
            if a[1] < 1e-6 or b[1] < 1e-6:
                pass
            self.add(frame, faces, phase, solid=False)

    def opening(self, at, out, wide, high, frame="gold", bar=.16, stand=.16, deep=.5, mat="void", phase="trim", spring=.5):
        """A small pointed window."""
        self.arch(at, out, wide, high, mat, frame, bar, stand, deep, phase, spring, 4)

    def square(self, at, out, wide, high, mat="window", phase="trim", deep=.5, stand=.12):
        """A window of wood in a rough wall."""
        self.on_wall(mat, np.asarray(at, float), out, wide, high, phase, stand, deep)

    def pier(self, angle, steps, wide, centre=(0, 0), mat="marble", phase="wall", inner=0.0, narrow=None):
        """A buttress away from `centre`: steps of (height, metres from the centre), a block between each two; wide: its breadth, narrow: at the top."""
        f = vec(math.cos(angle), math.sin(angle), 0)
        s, c, top = vec(-f[1], f[0], 0), np.array((*centre, 0.0)), steps[-1][0]
        w = lambda z: (wide + ((narrow or wide) - wide) * z / top) / 2  # noqa: E731
        ring = lambda z, d: [c + f * inner - s * w(z) + UP * z, c + f * d - s * w(z) + UP * z, c + f * d + s * w(z) + UP * z, c + f * inner + s * w(z) + UP * z]  # noqa: E731
        for (za, da), (zb, db) in zip(steps, steps[1:]):
            self.loft(mat, ring(za, da), ring(zb, db), phase, solid=False)
        return lambda d, z: c + f * d + UP * z

    def tiled(self, z0, z1, r0, r1, centre=(0, 0), n=8, trim=None, bar=.16, thick=.18, cap=.5, spire=2.2, phase="roof", start=None, sag=0.0):
        """A pointed roof of shingles with a golden cap and spire."""
        c = np.array((*centre, 0.0))
        start = math.pi / n if start is None else start
        rows = 3 if sag else 1
        at = lambda t, i: c + np.r_[circle(r0 + (r1 - r0) * t - sag * math.sin(math.pi * t), n, start)[i % n], z0 + (z1 - z0) * t]  # noqa: E731
        slope = unit((z1 - z0, r0 - r1))
        for i in range(n):
            for k in range(rows):
                a, b = k / rows, (k + 1) / rows
                self.slab("shingle", [at(a, i), at(a, i + 1), at(b, i + 1), at(b, i)], thick, phase)
            if trim:
                o = vec(*(at(0, i) - c)[:2], 0)
                self.beam(trim, at(0, i) + UP * .02, at(1, i) + UP * .02, bar, bar * .8, across=np.cross(UP, unit(o)), phase="top")
                self.beam(trim, at(0, i), at(0, i + 1), bar * 1.2, bar * 1.2, phase="top")
        self.turned("gold", c + UP * z1, [(-.10, r1 * 1.18), (cap * .25, r1 * 1.18), (cap, r1 * .45)], n, "top", smooth=False, start=start + math.pi / 2, solid=False)
        self.spire(c + UP * (z1 + cap), spire, max(.16, r1 * .42))

    def steps(self, y, r, z, count=3, mat="pave", wide=.42, x=0.0, edge="marble"):
        """Round steps before a door; the uppermost is z high and r wide."""
        for i in range(count):
            q = r + wide * (count - 1 - i)
            a, b = z * i / count, z * (i + 1) / count
            ring = [(x + math.cos(t) * q, y + math.sin(t) * q * .92) for t in np.linspace(-math.pi, 0, 13)]
            low, high = ([(*p, v) for p in ring] for v in (a, b))
            self.add(edge, [polygon([low[j], low[j + 1], high[j + 1], high[j]]) for j in range(12)], "base", solid=False)
            self.add(mat, [polygon(high)], "base", solid=False)

    def leaves(self, at, way, up, size, count=7, mat="leaf", phase="top", droop=.25, rnd=None):
        """A twig with leaves on both sides, each a folded blade."""
        at, d, u = np.asarray(at, float), unit(way), unit(up)
        s = unit(np.cross(u, d))
        u = np.cross(d, s)
        faces = []
        for i in range(count):
            t = (i // 2) / max(1, count // 2)
            side = 0 if i == count - 1 else (-1 if i % 2 else 1)
            a = side * (1.15 - .45 * t)
            foot = at + d * size * 1.25 * t - u * droop * size * t * t
            w = unit(d * math.cos(a) + s * math.sin(a) - u * (droop + (rnd.uniform(-.2, .35) if rnd is not None else 0)))
            long = size * (.95 if side else 1.1) * (1 - .22 * t)
            n = unit(u + w * .2 + (s * rnd.uniform(-.35, .35) if rnd is not None else 0))
            across = unit(np.cross(n, w)) * long * .27
            tip, mid = foot + w * long, foot + w * long * .40
            e, f = mid + across + n * long * .07, mid - across + n * long * .07
            q = Face([foot, f, tip, e], [(.5, 0), (1, .45), (.5, 1), (0, .45)])
            if q.normal() @ u < 0:
                q = Face(q.co[::-1], q.uv[::-1])
            q.no = np.array([unit(v) for v in (u * .7 + w * .1, u * .7 + across * 1.2, u * .6 + w * .6, u * .7 - across * 1.2)])
            faces.append(q)
        return self.add(mat, faces, phase, solid=False)

    def rampart(self, mat, path, wide, high, phase="wall", top=None, outer=None, cut=0.0):
        """A low wall along a path (x, y), a block for each stretch. top: material of its upper face; outer: a golden edge that wide on its outer side (the right of the path); cut: a gap between the blocks."""
        p = np.asarray(path, float)
        d = np.diff(p, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        n = np.stack([d[:, 1], -d[:, 0]], 1)
        m = np.concatenate([n[:1], (n[1:] + n[:-1]) / (1 + (n[1:] * n[:-1]).sum(1, keepdims=True)), n[-1:]])
        a, b, z = p + m * wide / 2, p - m * wide / 2, np.array((0, 0, high))
        three = lambda q, h=0.0: np.array((*q, h))  # noqa: E731
        for i in range(len(p) - 1):
            low = [three(q) for q in (b[i], a[i], a[i + 1], b[i + 1])]
            up = [q + z for q in low]
            sides = [polygon([low[0], low[1], up[1], up[0]]), polygon([low[1], low[2], up[2], up[1]]), polygon([low[2], low[3], up[3], up[2]]), polygon([low[3], low[0], up[0], up[3]])]
            self.add(mat, sides + ([] if top else [polygon(up)]), phase, solid=False)
            if top:
                self.add(top, [polygon(up)], phase, solid=False)
            if outer:
                e = [three(b[i] + (a[i] - b[i]) * (1 - outer / wide), high), three(a[i] + m[i] * .05, high), three(a[i + 1] + m[i + 1] * .05, high), three(b[i + 1] + (a[i + 1] - b[i + 1]) * (1 - outer / wide), high)]
                self.loft("gold", [q - UP * .12 for q in e], [q + UP * .06 for q in e], "trim", solid=False)

    def torus(self, mat, at, r, thick, n=28, m=7, phase="trim", axis=(0, 0, 1), oval=1.0, flat=1.0):
        """A ring of round bar; oval: longer along Z when it stands."""
        ax = unit(axis)
        x = unit(np.cross(UP, ax)) if abs(ax[2]) < .9 else vec(1, 0, 0)
        y = np.cross(ax, x)
        rows = []
        for t in np.linspace(0, math.tau, n + 1):
            o = x * math.cos(t) + y * math.sin(t) * oval
            q = unit(x * math.cos(t) * oval + y * math.sin(t))
            a = np.arange(m) * math.tau / m
            rows.append(np.asarray(at, float) + o * r + (np.cos(a)[:, None] * q - np.sin(a)[:, None] * ax * flat) * thick)
        return self.surface(mat, rows, phase, ends=False)

    def pearls(self, centre, z, r, rows=2, count=10, size=.17, phase="top"):
        """The collar of pearls between golden rings."""
        c = np.array((*centre, 0.0))
        self.turned("gold", c + UP * z, [(-.10, r * .98), (0, r * 1.12), (.10, r)], 14, phase, solid=False)
        for k in range(rows):
            for i in range(count):
                a = (i + k * .5) * math.tau / count
                self.ball(c + vec(math.cos(a), math.sin(a), 0) * r + UP * (z + .10 + size * (1 + 1.85 * k)), size, "pearl", phase, 7, 5)
        h = .10 + size * 1.95 * rows
        self.turned("gold", c + UP * z, [(.02, r * .94), (h, r * .94)], 12, phase, solid=False)
        self.turned("gold", c + UP * (z + h), [(-.02, r), (.09, r * 1.12), (.18, r * .95)], 14, phase, solid=False)
        return z + h + .18

    def claws(self, centre, z, r, out, low, count=6, thick=.17, start=0.0, bulge=.5, phase="top"):
        """Golden claws that come from the collar, bend out and hold what is under it. out, low: where a tip ends."""
        c = np.array((*centre, 0.0))
        for i in range(count):
            a = start + i * math.tau / count
            f = vec(math.cos(a), math.sin(a), 0)
            t = np.linspace(0, 1, 8)
            path = [c + f * (r + (out - r) * k + bulge * math.sin(math.pi * k ** .8) ** 1.0) + UP * (z + .22 * math.sin(math.pi * min(1, k * 2)) + (low - z) * k ** 1.7) for k in t]
            self.tube("gold", path, thick * np.array([1.0, 1.15, 1.12, 1.0, .85, .66, .42, .10]), 6, phase)

    def crescent(self, at, big, thick, mat="gold", phase="top", gap=.42, waist=.62, n=22, round_=False, lean=0.0):
        """A moon open above. gap: half of its opening as an angle; waist: breadth of its lowest part for its radius. round_: horns of round bar and not a plate."""
        at = np.asarray(at, float)
        t = np.linspace(-math.pi / 2 - (math.pi - gap), -math.pi / 2 + (math.pi - gap), n)
        wide = big * waist * np.maximum(np.cos((t + math.pi / 2) / (math.pi - gap) * math.pi / 2), 0) ** .72 + .015
        place = lambda r, a, y: at + vec(math.cos(a) * r, y + lean * (math.sin(a) * r), math.sin(a) * r)  # noqa: E731
        rows = []
        for a, w in zip(t, wide):
            o, i, m = big, big - w, big - w / 2
            if round_:
                q = np.arange(8) * math.tau / 8
                rows.append([place(m + math.cos(x) * w / 2, a, -math.sin(x) * min(w / 2, thick / 2) * 1.0) for x in q])
            else:
                e = min(.10, w * .3)
                h = thick / 2 * min(1, w / big * 3 + .15)
                rows.append([place(o, a, -h * .55), place(o - e, a, -h), place(i + e, a, -h), place(i, a, -h * .55), place(i, a, h * .55), place(i + e, a, h), place(o - e, a, h), place(o, a, h * .55)])
        rows = [np.array(q)[::-1] for q in rows]
        if round_:
            return self.surface(mat, rows, phase)
        g, faces, long = np.array(rows), [], np.r_[0, np.cumsum(np.diff(t) * big)]
        for i in range(len(g) - 1):
            for j in range(8):
                k = (j + 1) % 8
                faces.append(polygon([g[i, j], g[i, k], g[i + 1, k], g[i + 1, j]]))
        faces += [polygon(g[0][::-1]), polygon(g[-1])]
        return self.add(mat, faces, phase, solid=False)
