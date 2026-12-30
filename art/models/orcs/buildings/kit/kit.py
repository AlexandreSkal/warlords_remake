"""Shapes of the buildings of the Orcs (T667): the kit of the Humans (`art/models/humans/buildings/kit.py`) with raw logs, rope, hides,
horns, boulders, shields and skulls. Plain numpy. Metres of the art, front -Y, up +Z, ground 0.

A face may carry its own material (`mat`), so a post with its rope and its pale tip is one piece and comes in one go. A piece may say when
it comes (`at`, 0 to 1); without it the phase decides. Everything uneven is drawn from the place of the piece, so a part that two levels
share comes out the same in both."""
import importlib.util
import math
import zlib
from pathlib import Path

import numpy as np

import textures

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("human_kit", HERE.parents[2] / "humans/buildings/kit.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
UP, COURSE, vec, unit, Piece, polygon, flat_uv, corners_of, inset = (getattr(base, k) for k in ("UP", "COURSE", "vec", "unit", "Piece", "polygon", "flat_uv", "corners_of", "inset"))


class Face(base.Face):
    __slots__ = ("mat", "tint", "stay")          # tint: how bright its picture is, 1 as it comes; stay: never left out as unseen

    def __init__(self, co, uv, no=None, mat=None, tint=1.0):
        super().__init__(co, uv, no)
        self.mat, self.tint, self.stay = mat, tint, False

    def cut(self, value):
        value = np.asarray(value, float)
        f = _cut(self, np.where(np.abs(value) < 1e-6, 0, value))    # a corner a hair off the line was lost, and its triangle with it
        if f is not None and f is not self:
            f.mat, f.tint, f.stay = self.mat, self.tint, self.stay
        return f


_cut = base.Face.cut
base.Face = Face
_on = base.on_picture


def on_picture(face, mat, most=3.0):
    parts = _on(face, getattr(face, "mat", None) or mat, most)
    for f in parts:
        f.tint, f.stay = getattr(face, "tint", 1.0), getattr(face, "stay", False)
    return parts


def tinted(piece, tint, mat=None):
    """The piece darker or brighter; mat: only its faces of this material."""
    for f in piece.faces:
        if mat is None or (f.mat or piece.mat) == mat:
            f.tint = tint
    return piece


def rnd(*key):
    """Numbers that depend only on the place."""
    return np.random.default_rng(zlib.crc32(repr([round(float(k), 2) for k in key]).encode()))


def frame(d):
    """Two directions across d."""
    d = unit(d)
    x = unit(np.cross(d, UP) if abs(d[2]) < .9 else np.cross(d, (0, 1.0, 0)))
    return x, np.cross(d, x)


def tube(path, radius, n, mat, tile_v=None, u0=0.0, cap=None, cap_mat="logend", start=0.0):
    """Rings of n corners along path with a radius each: smooth faces. tile_v: length of the whole on the material, or its own."""
    p, r = np.asarray(path, float), np.asarray(radius, float)
    d = np.gradient(p, axis=0)
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    x, y = frame(p[-1] - p[0])
    rings, normals = [], []
    for i in range(len(p)):
        e = unit(d[i])
        a, b = unit(x - e * (x @ e)), None
        b = np.cross(e, a)
        ang = start + np.arange(n + 1) * math.tau / n
        out = np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b
        k = min(max(i, 1), len(p) - 1)
        slope = (r[k - 1] - r[k]) / max(long[k] - long[k - 1], 1e-6)
        rings.append(p[i] + out * r[i])
        no = out + e * slope
        normals.append(no / np.linalg.norm(no, axis=1, keepdims=True))
    wide = math.tau * r.max()
    v = long * (1 if tile_v is None else tile_v / max(long[-1], 1e-6))
    faces = []
    for i in range(len(p) - 1):
        for j in range(n):
            co = [rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]]
            no = [normals[i][j], normals[i][j + 1], normals[i + 1][j + 1], normals[i + 1][j]]
            uv = [(u0 + wide * j / n, v[i]), (u0 + wide * (j + 1) / n, v[i]), (u0 + wide * (j + 1) / n, v[i + 1]), (u0 + wide * j / n, v[i + 1])]
            keep = [0, 1, 2, 3] if r[i + 1] > 1e-3 else [0, 1, 2]
            faces.append(Face(np.array(co)[keep], np.array(uv)[keep], np.array(no)[keep], mat))
    if cap:
        ang = np.arange(n) * math.tau / n
        circle = np.stack([.5 + .47 * np.cos(ang), .5 + .47 * np.sin(ang)], 1)
        if "a" in cap and r[0] > 1e-3:
            faces.append(Face(rings[0][:n][::-1], circle[::-1], None, cap_mat))
        if "b" in cap and r[-1] > 1e-3:
            faces.append(Face(rings[-1][:n], circle, None, cap_mat))
    return faces


def halves(f):
    """A bent face as two flat ones, so that its shade and its culling are true."""
    if len(f.co) != 4:
        return [f]
    a = 0 if np.linalg.norm(f.co[0] - f.co[2]) <= np.linalg.norm(f.co[1] - f.co[3]) else 1
    return [Face(f.co[k], f.uv[k], None if f.no is None else f.no[k], f.mat, f.tint) for k in ([a, a + 1, a + 2], [a, a + 2, (a + 3) % 4])]


class Building(base.Building):
    def put(self, mat, faces, phase=None, at=None, name=""):
        p = self.add(mat, faces, phase, solid=False, name=name)
        p.at = at
        return p

    def beam(self, mat, a, b, w, t=None, across=None, phase=None, **k):
        """Scaffold, crane and stock: raw poles in place of squared timber; flat boards stay flat."""
        if mat in ("timber", "fresh") and (t is None or .5 < t / w < 2):
            a, b = np.asarray(a, float), np.asarray(b, float)
            r = w * .56
            return self.add(mat, tube([a, b], [r, r * .9], 5, mat, min(2.9, np.linalg.norm(b - a)), cap="ab", cap_mat="cut"), phase, solid=False)
        return super().beam(mat, a, b, w, t, across, phase, **k)

    # ---- wood and rope
    def log(self, a, b, r, tip=0.0, ropes=(), phase=None, mat="log", n=8, cap="ab", at=None, thin=.9, wobble=.05, more=()):
        """A raw log from a to b; tip: metres of pale point beyond b. ropes: (metres from a, turns) of windings."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        g, long, d = rnd(*a, *b, r), np.linalg.norm(b - a), unit(b - a)
        k = max(2, min(5, round(long / 2.2) + 1))
        t = np.linspace(0, 1, k)
        rad = r * (1 + (thin - 1) * t) * (1 + g.uniform(-wobble, wobble, k))
        x, y = frame(d)
        side = g.uniform(-1, 1, (k, 2)) * r * wobble * 1.5
        side[0] = side[-1] = 0
        path = a + d * (t * long)[:, None] + side[:, :1] * x + side[:, 1:] * y
        u0 = g.uniform(0, 3)
        faces = tube(path, rad, n, mat, min(2.9, long), u0, cap=cap if not tip else cap.replace("b", ""))
        if tip:
            bend = b + d * tip + x * g.uniform(-.06, .06) * tip
            faces += tube([b, b + d * tip * .55, bend], [rad[-1], rad[-1] * .52, .012], n, "pole", min(1.9, tip))
        for z, turns in ropes:
            faces += self.rope(a + d * z, d, np.interp(z / long, t, rad), turns)
        if mat == "coal":                                   # burnt through, no fresh wood at its ends
            for f in faces:
                f.mat = "coal"
        return self.put(mat, faces + list(more), phase, at)

    def rope(self, c, d, r, turns=3, thick=.17, n=8):
        """Windings of rope round a log: faces to add to it."""
        d, high, g = unit(d), turns * thick, rnd(*c, r)
        x, y = frame(d)
        d = unit(d + x * g.uniform(-.07, .07) + y * g.uniform(-.07, .07))
        z = np.array((-.5, -.36, .36, .5)) * high
        out = thick * .62
        faces = tube([np.asarray(c) + d * v for v in z], [r * .96, r + out, r + out, r * .96], n, "rope")
        scale = .12 / thick
        for f in faces:
            f.uv = f.uv * scale
            f.uv[:, 0] = np.round(f.uv[:, 0] / .0001) * .0001
        return faces

    # ---- bone
    def horn(self, a, b, r, bend=(0, 0, 0), n=6, k=5, phase="top", at=None, sink=0.0, full=.75, root=False, blunt=0.0, close=1.0):
        """A curved horn from its root a to its tip b; close: above 1 its rings stand closer towards the tip; bend: how far the middle leaves the line; full: the smaller, the longer it stays thick;
        root: closed at its thick end, for one that lies about; blunt: a worn round tip, this part of its root.
        n even: its picture is mirrored half way round, on an edge."""
        a, b, bend = (np.asarray(v, float) for v in (a, b, bend))
        t = 1 - (1 - np.linspace(0, 1, k + 1)) ** close
        if blunt:
            t = np.concatenate([np.linspace(0, .92, k - 2), (.96, .987, 1)])
        path = a * ((1 - t) ** 2)[:, None] + ((a + b) / 2 + bend * 2) * (2 * t * (1 - t))[:, None] + b * (t ** 2)[:, None]
        rad = r * (1 - t) ** full * (1 + .06 * np.cos(t * 9))
        if blunt:
            rad = r * (1 - (1 - blunt) * t) * np.sqrt(np.maximum(1e-4, 1 - np.maximum(0, (t - .95) / .05) ** 2))
        rad[-1] = 0                      # closed: a ring left a dark dot when seen from its end
        faces = tube(path, rad, n, "horn")
        long = sum(np.linalg.norm(np.diff(path, axis=0), axis=1))
        for f in faces:
            u = (f.uv[:, 0] / (math.tau * rad.max())) * 2
            f.uv = np.stack([np.clip(1 - np.abs(1 - u), 0, 1), np.clip(sink + (1 - sink) * f.uv[:, 1] / long, 0, 1)], 1)
        if root:
            faces.append(Face(np.array([f.co[0] for f in faces[:n]])[::-1], np.stack([.5 + .3 * np.cos(np.arange(n) * math.tau / n), .5 + .3 * np.sin(np.arange(n) * math.tau / n)], 1)[::-1], None, "bone", .55))
        return self.put("horn", faces, phase, at)

    def antlers(self, c, size=1.0, turn=0.0, phase="top", at=None):
        """The bundle of pale horns at the end of a ridge."""
        c, p = np.asarray(c, float), []
        for lean, out, long, r in ((-.42, .10, 2.2, .24), (-.05, -.10, 3.2, .30), (.40, .12, 2.6, .26), (-.85, .0, 1.25, .20), (.88, -.05, 1.45, .21)):
            x = vec(math.cos(turn), math.sin(turn), 0)
            y = np.cross(UP, x)
            tip = c + (x * lean * long + y * out * long + UP * long * math.cos(lean * .9)) * size
            h = self.horn(c + x * lean * .3 * size - UP * .15, tip, r * size, x * lean * .22 * size, 6, 3, phase, at)
            p.append(h)
        root = self.stone(c - UP * .25 * size, (.55 * size, .5 * size, .55 * size), "bone", phase, at)
        return p + [root]

    # ---- iron
    def chain(self, p, q, sag=.4, step=.50, phase="ware", at=None, long=.64, wide=.40, rod=.078):
        """A heavy chain that hangs from p to q, in one piece. Its link is that of the Minotaur's flail (T653): 8 steps of 4 corners, every
        second one turned."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        t = np.linspace(0, 1, 60)
        way = p + (q - p) * t[:, None] - UP * (sag * 4 * t * (1 - t))[:, None]
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
        count, faces = max(2, round(far[-1] / step)), []
        place = lambda v: np.array([np.interp(v * far[-1], far, way[:, c]) for c in range(3)])  # noqa: E731
        r, straight = (wide / 2 - rod) * 1.04, (long - wide) / 2
        for i in range(count):
            a, c = place(i / count), place((i + 1) / count)
            d, m = unit(c - a), (a + c) / 2
            x = unit(np.cross(d, UP))
            turn = .4 + i % 2 * math.pi / 2
            s = x * math.cos(turn) + np.cross(x, d) * math.sin(turn)
            u, rows = np.cross(s, d), []
            for k in range(9):
                v = math.pi / 4 * (k + .5)
                o = s * math.cos(v) + d * math.sin(v)
                mid = m + o * r + d * math.copysign(straight, math.sin(v))
                rows.append([(mid + e * rod * 1.28, e) for e in (o * math.cos(w) + u * math.sin(w) for w in (math.pi / 4 + math.pi / 2 * j for j in range(5)))])
            for k in range(8):
                for j in range(4):
                    f = [rows[k][j], rows[k + 1][j], rows[k + 1][j + 1], rows[k][j + 1]]
                    f = Face([v[0] for v in f], [(k * .2, j * .12), (k * .2 + .2, j * .12), (k * .2 + .2, j * .12 + .12), (k * .2, j * .12 + .12)], [v[1] for v in f], "iron")
                    if f.normal() @ f.no.mean(0) < 0:
                        f = Face(f.co[::-1], f.uv[::-1], f.no[::-1], "iron")
                    faces += halves(f)
        return self.put("iron", faces, phase, at)

    # ---- stone and earth
    def stone(self, c, size, mat="stone", phase="base", at=None, n=6, turn=None):
        """A boulder: c the middle of its foot, size half its width and depth, and its height."""
        c, s, g = np.asarray(c, float), np.asarray(size, float), rnd(*c, *size)
        turn = g.uniform(0, math.tau) if turn is None else turn
        rings = []
        for z, r in ((-.08, .86), (.42, 1.02), (.84, .66)):
            a = turn + (np.arange(n) + g.uniform(-.28, .28, n)) * math.tau / n
            q = r * g.uniform(.84, 1.14, n)
            rings.append(np.stack([c[0] + np.cos(a) * q * s[0], c[1] + np.sin(a) * q * s[1], c[2] + (z + g.uniform(-.07, .07, n)) * s[2]], 1))
        top = c + vec(g.uniform(-.2, .2) * s[0], g.uniform(-.2, .2) * s[1], s[2])
        faces = []
        def face(co):
            f = polygon(co)
            m = f.co.mean(0) - (c + UP * s[2] * .4)
            q = f.co - (c + UP * s[2] * .4)
            q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
            no = f.normal() * .72 + q * .28
            faces.append(Face(f.co, f.uv + g.uniform(0, 4, 2), no / np.linalg.norm(no, axis=1, keepdims=True), mat))
        for lo, hi in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                if i % 2:
                    face([lo[i], lo[j], hi[j]]); face([lo[i], hi[j], hi[i]])
                else:
                    face([lo[i], lo[j], hi[i]]); face([lo[j], hi[j], hi[i]])
        for i in range(n):
            face([rings[-1][i], rings[-1][(i + 1) % n], top])
        return self.put(mat, faces, phase, at)

    def stones(self, a, b, step=1.1, size=(.45, .85), out=.25, phase="base", at=None, skip=()):
        """Boulders along the foot of a wall from a to b (x, y)."""
        a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
        g, long, d = rnd(*a, *b), np.linalg.norm(b - a), unit(b - a)
        x = 0.0
        while x < long:
            s = g.uniform(*size)
            p = a + d * x + np.array((d[1], -d[0])) * g.uniform(-out, out)
            if not any(lo < x < hi for lo, hi in skip):
                self.stone((*p, 0), (s * g.uniform(.85, 1.1), s * g.uniform(.8, 1.0), s * g.uniform(1.0, 1.45)), "stone", phase, at)
            x += step * s / np.mean(size) * g.uniform(.85, 1.15)

    def heap(self, ring, high, lean=1.0, mat="mound", floor="earth", phase="base", rough=.22, hours=(.06, .12, .18, .32)):
        """A raised floor of trodden earth: ring its foot (x, y, against the clock), leaning inwards by `lean`. Heaped up in whole level layers,
        each at its hour, out of the one below: parts of a layer look like a broken shape when the work stands still."""
        ring = np.asarray(ring, float)
        pts = []
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            n = max(1, round(np.linalg.norm(b - a) / 1.7))
            pts += [a + (b - a) * i / n for i in range(n)]
        pts = np.array(pts)
        n, c = len(pts), pts.mean(0)
        g = rnd(*c, high, n)
        step = len(hours)
        shell = []
        for k in range(step + 1):
            t = k / step
            q = pts + unit_rows(c - pts) * (lean * t ** 1.4) + (g.uniform(-rough, rough, (n, 2)) if k < step else g.uniform(-rough, rough, (n, 2)) * .5)
            shell.append(np.column_stack([q, high * t + (g.uniform(-.1, .1, n) if 0 < k < step else 0 * q[:, 0])]))
        mid = [np.array((*c, high * k / step)) for k in range(step + 1)]
        def smooth_normal(k, i):
            a = shell[k][(i + 1) % n] - shell[k][i - 1]
            b = shell[min(k + 1, step)][i] - shell[max(k - 1, 0)][i]
            return unit(np.cross(a, b))
        around = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1))])
        for k, hour in enumerate(hours):
            k1, faces = k + 1, []
            for i in range(n):
                j = (i + 1) % n
                co = [shell[k][i], shell[k][j], shell[k + 1][j], shell[k + 1][i]]
                no = [unit(smooth_normal(*q) + np.cross(co[1] - co[0], co[3] - co[0]) * .3) for q in ((k, i), (k, j), (k + 1, j), (k + 1, i))]
                uv = [(around[i], co[0][2] * 1.15), (around[i + 1], co[1][2] * 1.15), (around[i + 1], co[2][2] * 1.15), (around[i], co[3][2] * 1.15)]
                faces.append(Face(co, uv, no, mat))
                rim, half = [shell[k1][i], shell[k1][j]], []
                for q in (.55,):
                    half = [rim[1] * (1 - q) + mid[k1] * q, rim[0] * (1 - q) + mid[k1] * q]
                for co in ([rim[0], rim[1], half[0], half[1]], [half[1], half[0], mid[k1]]):
                    co = np.array(co)
                    faces.append(Face(co, co[:, :2], None, floor))
            p = self.put(mat, [h for f in faces for h in halves(f)], phase, hour)
            p.rise = high / step + .1
        return shell[-1]

    # ---- hides and straw
    def hides(self, surface, u, v, rows=3, cols=1, nu=5, nv=2, mat="hide", phase="roof", thick=.05, ragged=.28, lap=.16, at=None, long=None):
        """A roof of large hides on surface(u, v) -> place: u along the ridge in metres, v from the eave (0) to the ridge (1). Rows from below."""
        (u0, u1), (v0, v1) = u, v
        probe = np.linalg.norm(surface((u0 + u1) / 2, v1) - surface((u0 + u1) / 2, v0))
        sign = 1 if np.cross(surface(u0 + .1, v0) - surface(u0, v0), surface(u0, v0 + .05) - surface(u0, v0))[2] > 0 else -1
        skin = rnd(*surface(u0, v0), *surface(u1, v1)).uniform(0, 9, 2)   # one skin over the whole slope: marks and stitches run on
        def normal(a, b):
            e = 1e-3
            q = np.cross(surface(a + e, b) - surface(a - e, b), surface(a, b + e) - surface(a, b - e))
            return unit(q) * sign
        for r in range(rows):
            for c in range(cols):
                a0, a1 = u0 + (u1 - u0) * c / cols, u0 + (u1 - u0) * (c + 1) / cols
                b0, b1 = v0 + (v1 - v0) * r / rows, v0 + (v1 - v0) * (r + 1) / rows
                g = rnd(*surface(a0, b0), *surface(a1, b1))
                over = lap if r else 0
                k = nu * 2
                U = np.linspace(a0 - (.15 if c else 0), a1, k + 1)
                T = np.linspace(0, 1, nv + 1)
                low = -over - np.abs(g.uniform(0, ragged, k + 1)) / probe * (np.arange(k + 1) % 2 * .8 + .2)
                top, no = np.zeros((nv + 1, k + 1, 3)), np.zeros((nv + 1, k + 1, 3))
                uv = np.zeros((nv + 1, k + 1, 2))
                end = g.uniform(-.12, .12, (nv + 1, 2))
                for i, t in enumerate(T):
                    for j, x in enumerate(U):
                        w = b0 + low[j] + (b1 - b0 - low[j]) * t
                        x = x + (end[i, 0] if j == 0 and c == 0 else end[i, 1] if j == k and c == cols - 1 else 0)
                        q = normal(x, min(max(w, .002), .998))
                        lift = (.08 if r else .03) * (1 - t) + .03 + .02 * c
                        top[i, j], no[i, j] = surface(x, w) + q * lift, q
                        uv[i, j] = skin + (x, w * probe)
                faces = []
                under = top - no * thick
                for i in range(nv):
                    for j in range(k):
                        s = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                        s = s if sign > 0 else s[::-1]
                        faces.append(Face([top[q] for q in s], [uv[q] for q in s], [no[q] for q in s], mat))
                for i, j in ((i, j) for i in range(nv) for j in range(k)):   # its underside, cut like the top: a coarser one comes through where the roof sags
                    s = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                    s = s if sign < 0 else s[::-1]
                    faces.append(Face([under[q] for q in s], [uv[q] for q in s], [-no[q] for q in s], mat))
                edge = [(0, j) for j in range(k + 1)] + [(i, k) for i in range(1, nv + 1)] + [(nv, j) for j in range(k - 1, -1, -1)] + [(i, 0) for i in range(nv - 1, 0, -1)]
                edge = edge if sign > 0 else edge[::-1]
                for p, q in zip(edge, edge[1:] + edge[:1]):
                    if p[0] == q[0] == nv:
                        continue
                    faces.append(Face([under[p], under[q], top[q], top[p]], [uv[p], uv[q], uv[q] + .08, uv[p] + .08], None, mat))
                    side = p[1] == q[1] and (p[1] == 0 and c == 0 or p[1] == k and c == cols - 1)
                    if (p[0] == q[0] == 0 and r == 0) or side:           # the frayed edge: strands that hang, seen from both sides
                        a, z = top[p], top[q]
                        long, s = np.linalg.norm(z - a), 0
                        while s < 1:                                        # torn: narrow and broad, short and long, never the same twice
                            wide = g.uniform(.12, .42) / max(long, .12)
                            w, f0 = min(1, s + wide), a + (z - a) * s
                            f1 = a + (z - a) * w
                            fall = (f0 + f1) / 2 - UP * g.uniform(.08, .22 + .5 * g.random() ** 2) + no[p] * .03 + (surface(U[p[1]], v0) - surface(U[p[1]], v0 + .05)) * (0 if side else .25) + unit(z - a) * g.uniform(-.16, .16)
                            t0, t1 = uv[p] + (uv[q] - uv[p]) * s, uv[p] + (uv[q] - uv[p]) * w
                            tri, on = [f0, f1, fall], [t0, t1, (t0 + t1) / 2 + (0, .3)]
                            faces += [Face(tri, on, None, mat), Face(tri[::-1], on[::-1], None, mat)]
                            s += wide * g.uniform(.75, 1.15)
                self.put(mat, [h for f in faces for h in halves(f)], phase, at)

    def straw_cone(self, c, r, z0, z1, rows=4, n=12, phase="roof", at=None):
        """A bee hive of straw in rings with ragged lower edges, a horn grows out of its top."""
        c = np.asarray(c, float)
        g = rnd(*c, r, z0)
        bulge = lambda t: r * (1 - t) ** .72  # noqa: E731
        for k in range(rows):
            t0, t1 = k / rows, (k + 1) / rows
            faces = []
            ang = np.arange(n * 2 + 1) * math.tau / (n * 2)
            drop = g.uniform(.05, .30, n * 2 + 1) * (np.arange(n * 2 + 1) % 2 * .8 + .3)
            drop[-1] = drop[0]
            h = z1 - z0
            lo = np.stack([c[0] + np.cos(ang) * (bulge(t0) + .16), c[1] + np.sin(ang) * (bulge(t0) + .16), z0 + h * t0 - drop], 1)
            hi = np.stack([c[0] + np.cos(ang) * max(bulge(t1), .16), c[1] + np.sin(ang) * max(bulge(t1), .16), np.full(len(ang), z0 + h * t1 + .04)], 1)
            inn = lo * (1, 1, 1) - np.stack([np.cos(ang) * .3, np.sin(ang) * .3, np.full(len(ang), -.10)], 1)
            for i in range(n * 2):
                f = np.array([lo[i], lo[i + 1], hi[i + 1], hi[i]])
                slope = unit(np.cross(f[1] - f[0], f[3] - f[0]))
                no = [unit(np.array((math.cos(a), math.sin(a), 0)) * np.linalg.norm(slope[:2]) + UP * slope[2]) for a in (ang[i], ang[i + 1], ang[i + 1], ang[i])]
                u = ang[[i, i + 1, i + 1, i]] * r
                faces.append(Face(f, np.stack([u, [.02, .02, 1.15, 1.15]], 1), no, "straw"))
                faces.append(Face([inn[i], inn[i + 1], lo[i + 1], lo[i]], np.stack([u, [.0, .0, .12, .12]], 1), None, "straw"))
            self.put("straw", faces, phase, at)

    def rafter(self, surface, u, r=.13, under=.26, phase="wall", at=None, points=(.02, .35, .7, .97)):
        """A pole that follows the roof from inside."""
        path = [surface(u, v) - UP * (under + r) for v in points]
        return self.put("pole", tube(path, list(np.linspace(r, r * .9, len(path))), 5, "pole", 2.9, cap="ab", cap_mat="logend"), phase, at)

    # ---- the small things
    def shield(self, c, out, r=.95, phase="ware", at=None, n=12):
        """The round shield with the sign of the horde."""
        o, c = unit(out), np.asarray(c, float)
        s = unit(np.cross(UP, o)) if abs(o[2]) < .9 else vec(1, 0, 0)
        u = np.cross(o, s)
        a = np.arange(n) * math.tau / n
        ring = c + np.cos(a)[:, None] * s * r + np.sin(a)[:, None] * u * r
        uv = np.stack([.5 + .49 * np.cos(a), .5 + .49 * np.sin(a)], 1)
        boss = c + o * r * .16
        faces = []
        for i in range(n):
            j = (i + 1) % n
            no = [unit(o + .25 * unit(ring[i] - c)), unit(o + .25 * unit(ring[j] - c)), o]
            faces.append(Face([ring[i] + o * .06, ring[j] + o * .06, boss], [uv[i], uv[j], (.5, .5)], no, "shield"))
            faces.append(Face([ring[i] - o * .05, ring[j] - o * .05, ring[j] + o * .06, ring[i] + o * .06], [(.2 * i, 0), (.2 * i + .2, 0), (.2 * i + .2, .1), (.2 * i, .1)], None, "iron"))
        back = (ring - o * .05)[::-1]                          # raw boards behind, or the sign shows through from there
        faces.append(Face(back, np.stack([(back - c) @ s, (back - c) @ u], 1), None, "darklog"))
        return self.put("shield", faces, phase, at)

    def skull(self, c, out, size=1.0, phase="ware", at=None, soot=False, ox=False, ogre=False, lit=True):
        """The beast skull (make_skull.py); c: its middle between the eyes, size: 1.2 of it is the whole height; soot: a burnt mark.
        ox: the longer head with a broad brow and no horns, 1.44 of size high (T686).
        ogre: a humanlike skull with a pointed chin and embers in its eyes, size: its whole height, c: the middle of its crown at the height of the chin; lit: with the embers (T691)."""
        file = HERE / ("ogre_skull.npz" if ogre else "ox_skull.npz" if ox else "skull.npz")
        f = np.load(file) if file.exists() else None
        o = unit(out)
        s = np.cross(UP, o)
        m = np.stack([s, -o, UP], 1)  # the skull looks to -Y
        c = np.asarray(c, float)
        if f is None:
            q = self.box("bone", (c[0] - .4 * size, c[0] + .4 * size), (c[1] - .4 * size, c[1] + .4 * size), (c[2] - .5 * size, c[2] + .5 * size), phase, solid=False)
            q.at = at
            return q
        skin = "ogreskull" if ogre else "oxskull" if ox else "burntskull" if soot else "skull"
        faces = [Face(t[:, :3] * size @ m.T + c, t[:, 6:8], t[:, 3:6] @ m.T, skin) for t in f["t"].astype(float)]
        if ogre and not lit:             # the embers have the top of the picture
            faces = [f for f in faces if f.uv[:, 1].min() < .935]
        return self.put("skull", faces, phase, at)

    def rail(self, pts, z, high=1.7, step=2.6, r=.24, phase="ware", at=None, ends=(True, True)):
        """Pointed posts with two poles and rope between them, along pts (x, y) at height z."""
        for e, (a, b) in enumerate(zip(pts, pts[1:])):
            a, b = np.array((*a, z), float), np.array((*b, z), float)
            n = max(1, round(np.linalg.norm(b - a) / step))
            for i in range(n + 1):
                if (i == 0 and (e > 0 or not ends[0])) or (i == n and e == len(pts) - 2 and not ends[1]):
                    continue
                p = a + (b - a) * i / n
                self.log(p - UP * .3, p + UP * high * .82, r, high * .42, ((high * .47 + .3, 2), (high * .72 + .3, 2)), phase, n=6, at=at)
            for t in (.42, .72):
                self.log(a + UP * high * t - unit(b - a) * .12, b + UP * high * t + unit(b - a) * .12, r * .52, phase=phase, n=5, at=at)

    def masonry(self, a, c, low, top, bump=.16, mat="brick", step=1.05, high=1.35, thick=.45, phase="wall", marks=()):
        """A hand made wall from a to c (x, y), seen from the right hand of that way, in rows that come one after the other. low, top: height, or
        a function of the metres along it. Its face swells and sinks by `bump`; marks: more places along it with a corner."""
        a, c = np.asarray(a, float), np.asarray(c, float)
        long, d = np.linalg.norm(c - a), unit(c - a)
        n = np.array((d[1], -d[0]))
        lo, hi = (f if callable(f) else (lambda s, f=f: f) for f in (low, top))
        S = np.unique(np.round(np.concatenate([np.linspace(0, long, max(1, round(long / step)) + 1), list(marks)]), 3))
        base_z = math.floor(min(lo(s) for s in S) / high + 1e-6) * high
        more = []                                          # (row, metres along): a corner where the roof crosses a row, or a notch stays open there
        for s, e in zip(S, S[1:]):
            for z in np.arange(math.ceil(min(hi(s), hi(e)) / high), math.floor(max(hi(s), hi(e)) / high) + 1) * high:
                l, r = s, e
                for _ in range(20):
                    m = (l + r) / 2
                    l, r = (m, r) if (hi(m) < z) == (hi(s) < z) else (l, m)
                more.append((round(z / high), l))
        def place(s, z, deep=None):
            p = a + d * s
            if deep is None:
                edge = min(1, min(s, long - s) / .9)
                deep = -bump * edge * (.5 + .5 * math.sin(p[0] * 1.3 + p[1] * 1.7 + z * 1.9) * math.cos(z * 1.1 - p[0] * .7 + p[1] * .5) + .35 * math.sin(p[0] * 3.1 + p[1] * 2.3 + z * 4.3))
            return np.array((*(p - n * deep), z))
        k, faces, k0 = 0, None, round(base_z / high)
        out, up = np.array((*n, 0)), max(hi(s) for s in S)
        while base_z + k * high < up:
            z0, z1, faces = base_z + k * high, base_z + (k + 1) * high, []
            row = np.unique(np.round([*S, *(m for r, m in more if r in (k0 + k, k0 + k + 1))], 3))   # only in its own rows: the others stay from level to level
            for s, e in zip(row, row[1:]):
                hs, he = hi(s), hi(e)
                if max(hs, he) < z0 + .03:
                    continue
                if min(hs, he) < z0:                       # the roof crosses this row: only the part under it
                    m = s + (e - s) * (hs - z0) / (hs - he)
                    s, e = (m, e) if hs < he else (s, m)
                q = [max(z0, lo(s)), max(z0, lo(e)), min(z1, max(z0, hi(e))), min(z1, max(z0, hi(s)))]
                if q[2] - q[1] < .02 and q[3] - q[0] < .02:
                    continue
                q[2], q[3] = max(q[2], q[1] + .01), max(q[3], q[0] + .01)
                front = np.array([place(s, q[0]), place(e, q[1]), place(e, q[2]), place(s, q[3])])
                back = np.array([place(s, q[0], thick), place(e, q[1], thick), place(e, q[2], thick), place(s, q[3], thick)])
                uv = np.array([(s, q[0]), (e, q[1]), (e, q[2]), (s, q[3])])
                own = Face(front, uv).normal()
                faces += halves(Face(front, uv, [unit(own + out * .6)] * 4, mat))
                faces.append(Face(back[::-1], uv[::-1], None, mat))
                faces.append(Face([front[3], front[2], back[2], back[3]], [(s, 0), (e, 0), (e, thick), (s, thick)], None, mat))
                if callable(low):
                    faces.append(Face([back[0], back[1], front[1], front[0]], [(s, 0), (e, 0), (e, thick), (s, thick)], None, mat))
                for at_, i, j in ((s, 0, 3), (e, 1, 2)):
                    if at_ in (S[0], S[-1]):
                        f = [back[i], front[i], front[j], back[j]]
                        faces.append(Face(f if at_ == S[0] else f[::-1], [(0, f[0][2]), (thick, f[1][2]), (thick, f[2][2]), (0, f[3][2])], None, mat))
            if faces:
                self.put(mat, faces, phase)
            k += 1

    def loose_bricks(self, a, c, z, n, seed=0, mat="brick", roof=None, clear=()):
        """Bricks that stand out of a wall from a to c between the heights z; none over the windows in clear: (centre, half wide, half high)."""
        a, c = np.asarray(a, float), np.asarray(c, float)
        d, g = unit(c - a), rnd(*a, *c, seed)
        o = np.array((d[1], -d[0], 0))
        for _ in range(n):
            p = np.array((*(a + (c - a) * g.uniform(.04, .96)), g.uniform(*z)))
            w = g.uniform(.3, .55)
            if roof and p[2] > min(roof(*(p[:2] + d * e)) for e in (-w, w) if np.linalg.norm(c - a) > 0) - .55:
                continue
            if any(abs(np.dot(p[:2] - np.asarray(q)[:2], d)) < e + w and abs(p[2] - q[2]) < h for q, e, h in clear):
                continue
            t = np.array((*d, 0)) + UP * g.uniform(-.05, .05)
            self.add(mat, base.Building.beam(base.Building("x"), mat, p - t * w + o * .10, p + t * w + o * .10, .34, g.uniform(.26, .36), across=o).faces, "trim", solid=False)

    def opening(self, at_, out, wide, high, phase="trim", stand=0.0, bars=0):
        """A small square window: a dark hole with a heavy lintel."""
        n, p = unit(out), np.asarray(at_, float)
        s = np.cross(UP, n)
        a = p + n * (stand * .62 if stand else .03)
        if stand:                       # deep in the wall: a frame of rough bricks stands before the hole
            for e in (-1, 1):
                j = a + s * e * (wide / 2 + .13)
                super().beam("brick", j - UP * .05, j + UP * (high + .05), .30, stand * 2, across=s, phase=phase, solid=False)
            super().beam("brick", a - s * (wide / 2 + .34) - UP * .12, a + s * (wide / 2 + .34) - UP * .10, stand * 2.5, .26, across=n, phase=phase, solid=False)
            p = p + n * stand * .7
        q = self.put("void", [Face(polygon([a - s * wide / 2, a + s * wide / 2, a + s * wide / 2 + UP * high, a - s * wide / 2 + UP * high]).co, [(0, 0), (.9, 0), (.9, .9), (0, .9)], None, "void")], phase)
        self.log(p + UP * (high + .1) - s * (wide / 2 + .22) + n * .02, p + UP * (high + .1) + s * (wide / 2 + .22) + n * .02, .13, phase=phase, n=5)
        for i in range(bars):
            x = (i + 1) / (bars + 1) - .5
            self.log(a + s * wide * x, a + s * wide * x + UP * high, .05, phase=phase, n=4, cap="", mat="iron")
        return q

    def leaf(self, mat, at_, out, wide, high, phase="trim", arch=False, stand=.12, n=8):
        """A door leaf from its drawing; arch: with a round head."""
        o, p = unit(out), np.asarray(at_, float) + unit(out) * stand
        s = np.cross(UP, o)
        r = wide / 2
        ring = [(-r, 0), (r, 0)] + ([(math.cos(a) * r, high - r + math.sin(a) * r) for a in np.linspace(0, math.pi, n + 1)] if arch else [(r, high), (-r, high)])
        co = np.array([p + s * x + UP * z for x, z in ring])
        return self.put(mat, [Face(co, [((x + r) / wide, z / high) for x, z in ring], None, mat)], phase)


def unit_rows(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
