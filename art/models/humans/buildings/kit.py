"""Shapes of the Human buildings (T607). Plain numpy: a building is a list of pieces cut from the materials of textures.py.

Metres of the art, front -Y, up +Z, ground 0. A piece has a material, flat faces, a phase of the work and what it stands on.
Phases: base, wall (laid in courses), frame (rafters, gone at the end), roof (laid in rows), trim (set when the wall under it
stands), top (after the roof), ware (at the very end)."""
import math

import numpy as np

import textures

UP = np.array((0, 0, 1.0))
COURSE = .8  # height of what is laid at once


def vec(*v):
    return np.array(v, float)


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


class Face:
    """co [n][3]; uv in metres of the material, or 0 to 1 of a drawing; no: a normal for each corner, or None when flat."""
    __slots__ = ("co", "uv", "no")

    def __init__(self, co, uv, no=None):
        self.co, self.uv, self.no = np.asarray(co, float), np.asarray(uv, float), None if no is None else np.asarray(no, float)

    def normal(self):
        c = self.co - self.co.mean(0)
        return unit(np.cross(c, np.roll(c, -1, 0)).sum(0))

    def cut(self, value):
        """The part where value (one for each corner, linear on the face) is not negative."""
        value = np.asarray(value, float)
        if (value >= -1e-6).all():
            return self
        if (value <= 1e-6).all():
            return None
        out = []
        rows = [self.co, self.uv] + ([] if self.no is None else [self.no])
        n = len(value)
        for i in range(n):
            j = (i + 1) % n
            a, b = value[i], value[j]
            if a >= 0:
                out.append([r[i] for r in rows])
            if (a > 1e-9 and b < -1e-9) or (a < -1e-9 and b > 1e-9):
                t = a / (a - b)
                out.append([r[i] * (1 - t) + r[j] * t for r in rows])
        if len(out) < 3:
            return None
        return Face(*[np.array([o[k] for o in out]) for k in range(len(rows))])


class Piece:
    def __init__(self, mat, faces, phase="wall", solid=True, name=""):
        self.mat, self.faces, self.phase, self.solid, self.name = mat, faces, phase, solid, name

    def low(self):
        return min(f.co[:, 2].min() for f in self.faces)

    def high(self):
        return max(f.co[:, 2].max() for f in self.faces)

    def middle(self):
        p = np.concatenate([f.co for f in self.faces])
        return (p.min(0) + p.max(0)) / 2

    def moved(self, matrix, shift=(0, 0, 0)):
        m, s = np.asarray(matrix, float), np.asarray(shift, float)
        flip = np.linalg.det(m) < 0
        out = []
        for f in self.faces:
            co, uv, no = f.co @ m.T + s, f.uv, None if f.no is None else f.no @ np.linalg.inv(m)
            if no is not None:
                no = no / np.linalg.norm(no, axis=1, keepdims=True)
            if flip:
                co, uv, no = co[::-1], uv[::-1] * (1, 1), None if no is None else no[::-1]
            out.append(Face(co, uv, no))
        return Piece(self.mat, out, self.phase, self.solid, self.name)

    def slices(self, step=COURSE, first=0.0):
        """The solid cut in level layers, each closed; it has to be convex."""
        lo, hi = self.low(), self.high()
        if hi - lo < step * 1.4 or not self.solid:
            return [self]
        marks = [lo] + [z for z in np.arange(math.ceil((lo - first) / step) * step + first, hi, step) if lo + .2 < z < hi - .2] + [hi]
        out = []
        for a, b in zip(marks, marks[1:]):
            faces, ring = [], {a: [], b: []}
            for f in self.faces:
                g = f if a == lo else f.cut(f.co[:, 2] - a)
                g = g if g is None or b == hi else g.cut(b - g.co[:, 2])
                if g is None:
                    continue
                faces.append(g)
                for z in (a, b):
                    ring[z] += [p for p in g.co if abs(p[2] - z) < 1e-5]
            for z, sign in ((a, -1), (b, 1)):
                if (z == lo and sign < 0) or (z == hi and sign > 0) or len(ring[z]) < 3:
                    continue
                q = np.array(ring[z])
                c = q.mean(0)
                q = q[np.argsort(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]))][::sign]
                keep = [i for i in range(len(q)) if np.linalg.norm(q[i] - q[i - 1]) > 1e-4]
                if len(keep) > 2:
                    faces.append(Face(q[keep], q[keep][:, :2]))
            out.append(Piece(self.mat, faces, self.phase, True, self.name))
        return out

    def hollow(self, step=COURSE, thick=.4):
        """The courses of a house as walls round a room, for the work: open above, a floor in the lowest. Small things stay solid."""
        rows = self.slices(step)
        if len(rows) == 1 or not self.solid:
            return rows
        for i, r in enumerate(rows):
            lo, hi = r.low(), r.high()
            cap = [f for f in r.faces if f.normal()[2] > .98 and f.co[:, 2].min() > hi - 1e-4]
            foot = [f for f in r.faces if f.normal()[2] < -.98 and f.co[:, 2].max() < lo + 1e-4]
            if len(cap) != 1 or len(foot) != 1:
                continue
            top, low = inset(cap[0].co, thick), inset(foot[0].co[::-1], thick)
            if top is None or low is None or len(low) != len(top):
                continue
            n = len(top)
            k = int(np.argmin(np.linalg.norm(low - top[0] * (1, 1, 0) - UP * lo, axis=1)))
            low = np.roll(low, -k, 0)
            out = cap[0].co
            r.faces = [f for f in r.faces if f is not cap[0] and f is not foot[0]]
            for j in range(n):
                m = (j + 1) % n
                r.faces.append(polygon([out[j], out[m], top[m], top[j]]))
                r.faces.append(polygon([low[m], low[j], top[j], top[m]]))
            if i == 0:
                r.faces.append(polygon(low + UP * .05))
        return rows


def inset(ring, by):
    """A convex level ring (against the clock from above) moved inwards; None when too little is left."""
    p = np.asarray(ring, float)
    p = p[[i for i in range(len(p)) if np.linalg.norm(p[i] - p[i - 1]) > 1e-3]]
    n = len(p)
    out = []
    for i in range(n):
        a, b = unit(p[i] - p[i - 1])[:2], unit(p[(i + 1) % n] - p[i])[:2]
        na, nb = np.array((-a[1], a[0])), np.array((-b[1], b[0]))
        s = 1 + na @ nb
        if s < .2:
            return None
        out.append(np.r_[p[i, :2] + (na + nb) / s * by, p[i, 2]])
    out = np.array(out)
    for i in range(n):  # every edge still runs the same way and is long enough
        if (out[(i + 1) % n] - out[i]) @ (p[(i + 1) % n] - p[i]) <= 0:
            return None
    size = np.ptp(out[:, :2], 0).min()
    return out if size > 1.4 and n == len(ring) else None


def flat_uv(co, normal, along=None):
    """Metres along the face: u level (or along the grain), v up."""
    n = unit(normal)
    u = np.asarray(along, float) if along is not None else np.cross(UP, n)
    u = u - n * (u @ n)
    if np.linalg.norm(u) < 1e-3:
        u = np.cross(n, vec(0, 0, 1)) if abs(n[2]) < .9 else vec(1, 0, 0) - n * n[0]
    u = unit(u)
    v = np.cross(n, u)
    return np.stack([co @ u, co @ v], 1)


def polygon(co, along=None, whole=False):
    """One flat face. whole: a drawing used once, corners from the lower left, against the clock."""
    co = np.asarray(co, float)
    if whole:
        return Face(co, ((0, 0), (1, 0), (1, 1), (0, 1)))
    f = Face(co, np.zeros((len(co), 2)))
    f.uv = flat_uv(co, f.normal(), along)
    return f


class Building:
    """What a design fills."""

    def __init__(self, name):
        self.name, self.pieces, self.phase, self.scaffolds, self.hulls, self.crane = name, [], "wall", [], [], None
        self.lights = []

    def add(self, mat, faces, phase=None, solid=True, name=""):
        assert mat in textures.REGIONS, mat
        p = Piece(mat, faces, phase or self.phase, solid, name)
        self.pieces.append(p)
        return p

    # ---- solids
    def loft(self, mat, low, high, phase=None, along=None, **k):
        """Between two rings with the same number of corners, against the clock seen from the side `high` looks to."""
        a, b, n = np.asarray(low, float), np.asarray(high, float), len(low)
        faces = [polygon(a[::-1], along), polygon(b, along)] + [polygon([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], along) for i in range(n)]
        return self.add(mat, faces, phase, **k)

    def box(self, mat, x, y, z, phase=None, top=0.0, along=None, **k):
        """x, y, z: from and to. top: how much smaller its upper face is on each side (a number or a pair)."""
        (x0, x1), (y0, y1) = sorted(x), sorted(y)
        tx, ty = top if isinstance(top, tuple) else (top, top)
        return self.loft(mat, [(x0, y0, z[0]), (x1, y0, z[0]), (x1, y1, z[0]), (x0, y1, z[0])],
                         [(x0 + tx, y0 + ty, z[1]), (x1 - tx, y0 + ty, z[1]), (x1 - tx, y1 - ty, z[1]), (x0 + tx, y1 - ty, z[1])], phase, along, **k)

    def slab(self, mat, ring, thick, phase=None, along=None, **k):
        """A flat shape (against the clock seen from outside) made `thick` metres deep behind its face."""
        ring = np.asarray(ring, float)
        n = polygon(ring).normal()
        return self.loft(mat, ring - n * thick, ring, phase, along, **k)

    def beam(self, mat, a, b, w, t=None, across=None, phase=None, **k):
        """A squared timber: w wide along `across`, t the other way."""
        a, b, t = np.asarray(a, float), np.asarray(b, float), w if t is None else t
        d = unit(b - a)
        s = np.asarray(across, float) if across is not None else (np.cross(UP, d) if abs(d[2]) < .95 else vec(1, 0, 0))
        s = unit(s - d * (s @ d))
        u = np.cross(d, s)
        ring = [s * i * w / 2 + u * j * t / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return self.loft(mat, [a + r for r in ring], [b + r for r in ring], phase, tuple(d), **k)

    def turned(self, mat, centre, profile, n=12, phase=None, smooth=True, start=0.0, solid=None, axis=None, **k):
        """Turned round an upright axis (or `axis`): (height, radius) from the foot. n sides."""
        c, r = np.asarray(centre, float), np.array(profile, float)
        z = unit(axis) if axis is not None else UP
        x = unit(np.cross(z, vec(0, 1, 0)) if abs(z[1]) < .9 else np.cross(z, vec(1, 0, 0)))
        y = np.cross(z, x)
        ang = start + np.arange(n + 1) * 2 * math.pi / n
        ring = np.cos(ang)[:, None] * x + np.sin(ang)[:, None] * y
        wide, faces, along = r[:, 1].max(), [], 0.0
        for (h0, r0), (h1, r1) in zip(r, r[1:]):
            step = math.hypot(h1 - h0, r1 - r0)
            for i in range(n):
                co = [c + z * h + ring[j] * q for h, q, j in ((h0, r0, i), (h0, r0, i + 1), (h1, r1, i + 1), (h1, r1, i))]
                u0, u1 = (i * 2 * math.pi * wide / n, (i + 1) * 2 * math.pi * wide / n)
                uv = [(u0, along), (u1, along), (u1, along + step), (u0, along + step)]
                slope = unit((h1 - h0, r0 - r1))
                no = [ring[j] * slope[0] + z * slope[1] for j in (i, i + 1, i + 1, i)]
                keep = [0, 1, 2, 3] if min(r0, r1) > 1e-4 else [0, 1, 2] if r1 <= 1e-4 else [1, 2, 3]
                if smooth:
                    faces.append(Face(np.array(co)[keep], np.array(uv)[keep], np.array(no)[keep]))
                else:
                    faces.append(Face(np.array(co)[keep], np.array(uv)[keep]))
            along += step
        for (h, q), sign in ((r[0], -1), (r[-1], 1)):
            if q > 1e-4:
                faces.append(polygon([c + z * h + ring[j] * q for j in range(n)][::sign]))
        return self.add(mat, faces, phase, solid=(axis is None and len(profile) == 2) if solid is None else solid, **k)

    # ---- parts that come again and again
    def picture(self, mat, ring, phase="trim", thick=.06, back=None):
        """A drawing (door, window, banner) on a thin board: corners from the lower left, against the clock from outside."""
        ring = np.asarray(ring, float)
        n = polygon(ring).normal()
        deep = ring - n * thick
        faces = [polygon(ring, whole=True)] + [polygon([deep[i], deep[(i + 1) % 4], ring[(i + 1) % 4], ring[i]]) for i in range(4)]
        for f in faces[1:]:
            f.uv = np.clip(f.uv % 1, .02, .10)
        return self.add(mat, faces, phase, solid=False)

    def on_wall(self, mat, at, out, wide, high, phase="trim", stand=.05, thick=.08):
        """A drawing on an upright wall: `at` the middle of its foot, `out` where the wall looks."""
        n, at = unit(out), np.asarray(at, float)
        s = np.cross(UP, n)
        a = at + n * stand
        return self.picture(mat, [a - s * wide / 2, a + s * wide / 2, a + s * wide / 2 + UP * high, a - s * wide / 2 + UP * high], phase, thick)

    def window(self, at, out, wide=.8, high=1.1):
        self.on_wall("window", at, out, wide, high, stand=.07)
        n, s, at = unit(out), np.cross(UP, unit(out)), np.asarray(at, float)
        self.beam("marble", at - s * (wide / 2 + .1) + n * .08, at + s * (wide / 2 + .1) + n * .08, .16, .14, across=UP, phase="trim")

    def door(self, at, out, wide, high, frame="marble", bar=.28, arch=False, leaf=True):
        """Door leaf in a frame; arch: with a round head of n stones."""
        n, at = unit(out), np.asarray(at, float)
        s = np.cross(UP, n)
        if not arch:
            self.on_wall("door", at, out, wide, high, stand=.08)
            for e in (-1, 1):
                self.beam(frame, at + s * e * (wide / 2 + bar / 2) + n * .08, at + s * e * (wide / 2 + bar / 2) + n * .08 + UP * high, bar, .32, across=s, phase="trim")
            self.beam(frame, at - s * (wide / 2 + bar * 1.4) + UP * (high + bar / 2) + n * .1, at + s * (wide / 2 + bar * 1.4) + UP * (high + bar / 2) + n * .1, bar, .4, across=UP, phase="trim")
            return
        r = wide / 2
        base = high - r * arch
        k = 8
        head = [(math.cos(a) * r, base + math.sin(a) * r * arch) for a in np.linspace(0, math.pi, k + 1)]
        ring = [(-r, 0), (r, 0)] + head
        co = np.array([at + n * .1 + s * x + UP * z for x, z in ring])
        f = Face(co, [((x + r) / wide, z / high) for x, z in ring])
        if leaf:
            self.add("door", [f], "trim", solid=False)
        path = [(r, 0), *head, (-r, 0)]
        big = r + bar
        outer = [(big, 0)] + [(math.cos(a) * big, base + math.sin(a) * (r * arch + bar)) for a in np.linspace(0, math.pi, k + 1)] + [(-big, 0)]
        for (a, b), (c, d) in zip(zip(path, path[1:]), zip(outer, outer[1:])):
            quad = [at + n * .22 + s * x + UP * z for x, z in (a, c, d, b)]
            self.slab(frame, quad, .24 if leaf else .6, "trim")

    def gable(self, mat, a, b, z0, z1, thick, phase="wall", **k):
        """Triangle of wall over the line a to b (its outside at the right hand from a to b), from z0 up to z1 in the middle."""
        a, b = np.r_[a, z0], np.r_[b, z0]
        return self.slab(mat, [a, b, (a + b) / 2 * (1, 1, 0) + (0, 0, z1)], thick, phase, **k)

    def roof(self, mat, eave_a, eave_b, ridge_b, ridge_a, thick=.22, phase="roof", **k):
        """One slope: eave from the left to the right seen from outside, then the ridge back."""
        return self.slab(mat, [eave_a, eave_b, ridge_b, ridge_a], thick, phase, **k)

    def rafters(self, eave_a, eave_b, ridge_b, ridge_a, n, mat="fresh", size=.16, sink=.34):
        """Rafters under a slope and battens on them; they are inside once the roof is on."""
        a, b, c, d = (np.asarray(v, float) - (0, 0, sink) for v in (eave_a, eave_b, ridge_b, ridge_a))
        for i in range(n):
            t = (i + .5) / n
            self.beam(mat, a + (b - a) * t, d + (c - d) * t, size, size, phase="frame")

    def gabled(self, mat, x, y, z0, z1, ridge="x", over=.5, thick=.24, trim=None, wall=None, wall_thick=.35, gap=(True, True), bar=.18, hip=0.0):
        """A roof of two slopes on the house x, y (from, to): eaves at z0, ridge along `ridge` at z1. wall: material of the gables."""
        (x0, x1), (y0, y1) = x, y
        turn = (lambda p: p) if ridge == "x" else (lambda p: (-p[1], p[0], p[2]))
        if ridge == "x":
            u0, u1, v0, v1 = x0, x1, y0, y1
        else:
            u0, u1, v0, v1 = y0, y1, -x1, -x0
        half, mid = (v1 - v0) / 2, (v0 + v1) / 2
        drop = over * (z1 - z0) / half
        for sign in (-1, 1):
            e = mid + sign * (half + over)
            ring = [(u0 - over, e, z0 - drop), (u1 + over, e, z0 - drop), (u1 + over - hip, mid, z1), (u0 - over + hip, mid, z1)]
            ring = ring if sign < 0 else [ring[1], ring[0], ring[3], ring[2]]
            ring = [np.array(turn(p)) for p in ring]
            self.roof(mat, *ring, thick)
            self.rafters(*ring, max(3, int((u1 - u0) / 1.6)))
            if trim:
                n = polygon(ring).normal()
                self.beam(trim, ring[0] + n * .02, ring[1] + n * .02, bar, bar, phase="top")
                for a, b in ((ring[1], ring[2]), (ring[0], ring[3])):
                    self.beam(trim, a + n * .02, b + n * .02, bar, bar, phase="top")
        if trim:
            self.beam(trim, turn((u0 - over + hip, mid, z1 + .02)), turn((u1 + over - hip, mid, z1 + .02)), bar * 1.3, bar * 1.3, phase="top")
        if wall:
            for i, u in enumerate((u0, u1)):
                if gap[i]:
                    a, b = turn((u, v1 if i == 0 else v0, 0)), turn((u, v0 if i == 0 else v1, 0))
                    self.gable(wall, a[:2], b[:2], z0, z1 - .12, wall_thick)

    def pyramid(self, mat, x, y, z0, z1, thick=.22, trim=None, bar=.18, phase="roof", n=2):
        (x0, x1), (y0, y1) = x, y
        c = vec((x0 + x1) / 2, (y0 + y1) / 2, z1)
        ring = [vec(x0, y0, z0), vec(x1, y0, z0), vec(x1, y1, z0), vec(x0, y1, z0)]
        self.cone(mat, ring, c, thick, trim, bar, phase)

    def cone(self, mat, ring, tip, thick=.2, trim=None, bar=.18, phase="roof", curve=0.0, rows=1):
        """Flat slopes from a ring of eaves to a tip; curve: how far the slope bulges out (+) or sinks in (-)."""
        ring, tip, n = np.asarray(ring, float), np.asarray(tip, float), len(ring)
        def at(p, t):
            q = p + (tip - p) * t
            out = (p - tip) * (1, 1, 0)
            return q + unit(out) * curve * math.sin(math.pi * t) * .9 + UP * curve * math.sin(math.pi * t) * .35
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            for k in range(rows):
                t0, t1 = k / rows, (k + 1) / rows
                quad = [at(a, t0), at(b, t0), at(b, t1), at(a, t1)]
                self.slab(mat, quad[:3] if k == rows - 1 else quad, thick, phase)
                if trim:
                    self.beam(trim, at(a, t0), at(a, t1), bar, bar, phase="top")
            if trim:
                self.beam(trim, a, b, bar, bar, phase="top")

    def chimney(self, x, y, z0, z1, size=.8, mat="brick", cap="marble"):
        h = size / 2
        self.box(mat, (x - h, x + h), (y - h, y + h), (z0, z1), "top")
        if cap:
            self.box(cap, (x - h - .12, x + h + .12), (y - h - .12, y + h + .12), (z1, z1 + .28), "top", top=.05)
        self.box("void", (x - h + .2, x + h - .2), (y - h + .2, y + h - .2), (z1 + .2, z1 + (.33 if cap else .04)), "top")

    def dormer(self, at, out, wide, high, slope, trim="dark", mat="shingle"):
        """A small window house on a roof. at: foot of its front in the middle, on the roof; slope: metres the roof rises for each metre back."""
        n, at = unit(out), np.asarray(at, float)
        s, h = np.cross(UP, n), wide / 2
        side = high * .45  # height of its eaves
        front = [at - s * h - UP * .3, at + s * h - UP * .3, at + s * h + UP * side, at + UP * high, at - s * h + UP * side]
        self.loft("planks", [p - n * (high / slope) for p in front], front, "top", solid=False)
        self.on_wall("window", at + UP * .1, n, wide * .5, side + high * .12, "top", .02, .03)
        o, fall = .22, (high - side) / h
        for e in (-1, 1):
            eave, back = side - o * fall, (side - o * fall) / slope
            q = [at + s * e * (h + o) + UP * (eave + .1) + n * .3, at + s * e * (h + o) + UP * (eave + .1) - n * back, at + UP * (high + .1) - n * (high / slope + .1), at + UP * (high + .1) + n * .3]
            self.slab(mat, q if polygon(q).normal()[2] > 0 else q[::-1], .12, "top")
            self.beam(trim, q[0] + UP * .02, q[3] + UP * .02, .13, .16, phase="top")

    def finial(self, at, high=1.0, mat="gold"):
        """A turned knob with a spike."""
        s = high
        self.turned(mat, at, [(0, .20 * s), (.10 * s, .20 * s), (.16 * s, .08 * s), (.30 * s, .17 * s), (.42 * s, .08 * s), (.5 * s, .05 * s), (1.0 * s, .008)], 8, "top", solid=False)

    def buttress(self, x, y, out, high, wide=.9, deep=1.0, mat="rubble"):
        """A leaning block against a wall; `out`: +-x or +-y."""
        n = unit((*out, 0))
        s = np.cross(UP, n)
        c = vec(x, y, 0)
        low = [c - s * wide / 2 - n * .3, c - s * wide / 2 + n * deep, c + s * wide / 2 + n * deep, c + s * wide / 2 - n * .3]
        top = [c - s * wide * .36 - n * .3, c - s * wide * .36 + n * deep * .35, c + s * wide * .36 + n * deep * .35, c + s * wide * .36 - n * .3]
        self.loft(mat, low, [p + UP * high for p in top])

    def fence(self, pts, high=1.1, rails=2, step=1.6, mat="fresh", phase="ware"):
        for a, b in zip(pts, pts[1:]):
            a, b = np.r_[a, 0.0], np.r_[b, 0.0]
            n = max(1, round(np.linalg.norm(b - a) / step))
            for i in range(n + 1):
                p = a + (b - a) * i / n
                self.beam(mat, p, p + UP * high, .13, phase=phase)
            for r in range(rails):
                z = high * (.45 + .42 * r)
                self.beam(mat, a + UP * z, b + UP * z, .08, .10, phase=phase)

    def barrel(self, x, y, z=0.0, r=.42, h=1.0, phase="ware", mat="timber"):
        self.turned(mat, (x, y, z), [(0, r * .8), (h * .25, r * .97), (h * .5, r), (h * .75, r * .97), (h, r * .8)], 9, phase, solid=False)
        for t in (.2, .78):
            self.turned("iron", (x, y, z + h * t), [(0, r * .95), (.07, r * .95)], 9, phase, solid=False)

    def merlons(self, a, b, z, mat="blue", size=.62, high=.55, deep=.5, phase="trim"):
        """Blocks along the top of a wall."""
        a, b = np.r_[np.asarray(a, float)[:2], z], np.r_[np.asarray(b, float)[:2], z]
        long = np.linalg.norm(b - a)
        n = max(2, round((long + size * .55) / (size * 1.55)))
        for i in range(n):
            t = (size / 2 + (long - size) * i / (n - 1)) / long
            p = a + (b - a) * t
            d = unit(b - a)
            s = np.cross(UP, d)
            q = [p - d * size / 2 - s * deep / 2, p + d * size / 2 - s * deep / 2, p + d * size / 2 + s * deep / 2, p - d * size / 2 + s * deep / 2]
            m = p[None] + (np.array(q) - p) * .84
            self.loft(mat, q, m + UP * high, phase)

    def hull(self, x, y, z, top=0.0):
        """A simple shape for the mouse and the units."""
        (x0, x1), (y0, y1) = x, y
        tx, ty = top if isinstance(top, tuple) else (top, top)
        self.hulls.append([(x0, y0, z[0]), (x1, y0, z[0]), (x1, y1, z[0]), (x0, y1, z[0]), (x0 + tx, y0 + ty, z[1]), (x1 - tx, y0 + ty, z[1]), (x1 - tx, y1 - ty, z[1]), (x0 + tx, y1 - ty, z[1])])


# ---------------------------------------------------------------- from the pieces to the places on the picture
def on_picture(face, mat, most=3.0):
    """The face cut where the material begins again, and in parts of at most `most` metres (for the shade): faces with places from 0 to 1."""
    x, y, w, h, tile = textures.REGIONS[mat]
    S, P = textures.SIZE, textures.PAD
    ix, iy, iw, ih = x + P, y + P, w - 2 * P, h - 2 * P
    if tile is None:
        uv = np.clip(face.uv, 0, 1)
        return [Face(face.co, np.stack([(ix + uv[:, 0] * iw) / S, 1 - (iy + (1 - uv[:, 1]) * ih) / S], 1), face.no)]
    q = face.uv / tile
    size = np.ptp(q, 0)
    q = q - np.floor(q.min(0))  # a small face moves so that it needs no cut
    q = q - np.where((size <= 1) & (q.max(0) > 1), q.min(0) if False else 0, 0)
    for k in range(2) if mat not in getattr(textures, "RUNS_ON", ()) else ():  # a skin over many faces is cut instead, or it breaks at each
        if size[k] <= .98 and q[:, k].max() > 1:
            q[:, k] -= q[:, k].min() - .01
    todo = [Face(face.co, q, face.no)]
    parts = max(1, math.ceil(tile / most))
    for k in range(2):
        lo, hi = min((math.floor(f.uv[:, k].min() + 1e-6) for f in todo), default=0), max((math.ceil(f.uv[:, k].max() - 1e-6) for f in todo), default=0)
        for m in np.arange(lo * parts + 1, hi * parts) / parts:
            new = []
            for f in todo:
                for sign in (-1, 1):
                    g = f.cut(sign * (f.uv[:, k] - m))
                    if g is not None:
                        new.append(g)
            todo = new
    out = []
    for f in todo:
        c = np.floor(f.uv.mean(0))
        uv = np.clip(f.uv - c, 0, 1)
        out.append(Face(f.co, np.stack([(ix + uv[:, 0] * iw) / S, 1 - (iy + (1 - uv[:, 1]) * ih) / S], 1), f.no))
    return out


def corners_of(face):
    """Normals of a face: its own, or those of the turned shape."""
    return np.repeat(face.normal()[None], len(face.co), 0) if face.no is None else face.no
