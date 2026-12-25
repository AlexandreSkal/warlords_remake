"""The light Citadel for the game, level 1, and its two construction stages (T318). Metres, front -Y, up +Z.

Places and sizes come from high_shape.py. Every surface has a chart, its place on the one picture that
light_bake.py fills from the high model; repeated parts share a chart. The walls of the stages are the
walls of the finished building, cut at a course of stones, so they line up. Plain numpy.

    finished()    the building
    stage(1|2)    foundation, half built, with crane, scaffolding and stock
    bake_parts()  what is drawn on the picture: each chart once, walls complete
"""
import math
import os
from contextlib import contextmanager

import numpy as np

import high_shape as high
from high_shape import DRUM, EAST, FORGE, GATES, HOLES, HOME, KEEP, KY, PORCH, TOP, EAVE, WEST

SIZE = int(os.environ.get("LIGHT_SIZE", 4096))  # 2048 for a quick try.
MARGIN = 6  # Pixels round each chart.
CHARTS = {}


class Chart:
    def __init__(self, name, w, h, group, k):
        self.name, self.w, self.h, self.group, self.k = name, w, h, group, k
        self.x = self.y = self.scale = 0


def chart(name, w, h, group, k=1.0):
    if name not in CHARTS:
        CHARTS[name] = Chart(name, w, h, group, k)
    return name


class Mesh:
    def __init__(self, bake=False):
        self.bake, self.first = bake, True
        self.co, self.no, self.st, self.ch, self.tone, self.kind = [], [], [], [], [], []

    def quads(self, ch, co, no, st, tone=1.0, kind=None):
        """Quads [n][4][3]. The faces are turned to look the way of their normals."""
        if self.bake and not self.first:
            return
        co, st = np.asarray(co, float), np.asarray(st, float)
        no = np.broadcast_to(np.asarray(no, float), co.shape).copy()
        no /= np.maximum(np.linalg.norm(no, axis=-1, keepdims=True), 1e-9)
        g = np.cross(co[:, 2] - co[:, 0], co[:, 3] - co[:, 1])
        use = np.linalg.norm(g, axis=1) > 2e-6
        flip = (g * no.mean(1)).sum(1) < 0
        for a in (co, no, st):
            a[flip] = a[flip][:, ::-1]
        self.co.append(co[use])
        self.no.append(no[use])
        self.st.append(st[use])
        n = int(use.sum())
        self.ch += [ch] * n
        self.tone += [tone] * n
        self.kind += [kind] * n

    def sheet(self, ch, P, N, S, T, skip=None, **k):
        P = np.asarray(P, float)
        r, c = P.shape[:2]
        N = np.broadcast_to(np.asarray(N, float), P.shape)
        st = np.stack(np.broadcast_arrays(np.asarray(S, float), np.asarray(T, float)), -1)
        st = np.broadcast_to(st, (r, c, 2))
        pick = lambda a: np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], 2).reshape(-1, 4, a.shape[-1])
        use = np.ones((r - 1) * (c - 1), bool) if skip is None else ~np.asarray(skip).ravel()
        self.quads(ch, pick(P)[use], pick(N)[use], pick(st)[use], **k)

    @contextmanager
    def copy(self, i):
        """Copies of a part share the chart; only the first one is drawn on the picture."""
        old, self.first = self.first, self.first and i == 0
        yield
        self.first = old

    def arrays(self):
        co, no, st = (np.concatenate(a) for a in (self.co, self.no, self.st))
        uv = np.empty_like(st)
        for i, name in enumerate(self.ch):
            c = CHARTS[name]
            uv[i] = np.clip(st[i], 0, (c.w, c.h)) * c.scale + (c.x, c.y)
        return co, no, uv / SIZE, np.array(self.tone, float), np.array([CHARTS[n].group for n in self.ch]), self.kind


# ---------------------------------------------------------------- shapes
def box(m, name, o, ax, size, group, faces="ftlr", k=1.0, tone=1.0, kind=None, taper=0.0):
    """A box; ax: right, up, out. Front and back share a face of the chart, so do left and right."""
    ax, (w, h, d) = np.asarray(ax, float), size
    ch = chart(name, w + d + .02, h + d + .02, group, k)
    o = np.asarray(o, float)
    at = lambda x, y, z: o + x * ax[0] + y * ax[1] + z * ax[2]
    a, b, c = w / 2, h / 2, d / 2
    e = w + .02
    t = a * (1 - taper)
    sides = {
        "f": ([(-a, -b, c), (a, -b, c), (t, b, c), (-t, b, c)], ax[2], [(0, 0), (w, 0), (w, h), (0, h)], 0),
        "b": ([(a, -b, -c), (-a, -b, -c), (-t, b, -c), (t, b, -c)], -ax[2], [(0, 0), (w, 0), (w, h), (0, h)], 1),
        "t": ([(-t, b, c), (t, b, c), (t, b, -c), (-t, b, -c)], ax[1], [(0, h + .02), (w, h + .02), (w, h + .02 + d), (0, h + .02 + d)], 0),
        "u": ([(-a, -b, -c), (a, -b, -c), (a, -b, c), (-a, -b, c)], -ax[1], [(0, h + .02), (w, h + .02), (w, h + .02 + d), (0, h + .02 + d)], 1),
        "r": ([(a, -b, c), (a, -b, -c), (t, b, -c), (t, b, c)], ax[0], [(e, 0), (e + d, 0), (e + d, h), (e, h)], 0),
        "l": ([(-a, -b, -c), (-a, -b, c), (-t, b, c), (-t, b, -c)], -ax[0], [(e, 0), (e + d, 0), (e + d, h), (e, h)], "r" in faces),
    }
    for f in faces:
        p, n, st, again = sides[f]
        with m.copy(1 if again else 0):
            m.quads(name, [[at(*q) for q in p]], n, [st], tone, kind)


def turned(m, name, x, y, profile, n, group, k=1.0, smooth=False, start=0.0, wide=None, kind=None):
    """Turn a profile [(radius, height)], from the lower outside upwards."""
    p = np.asarray(profile, float)
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    a = np.linspace(0, 2 * np.pi, n + 1) + math.radians(start)
    wide = wide or 2 * np.pi * p[:, 0].max()
    ch = chart(name, wide, l[-1], group, k)
    d = np.diff(p, axis=0)
    out = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    knot = out[np.minimum(np.arange(len(p)), len(d) - 1)]
    if smooth and len(d) > 1:
        knot = np.concatenate([out[:1], out[:-1] + out[1:], out[-1:]])
    for i in range(len(d)):
        q, nr = p[i:i + 2], knot[i:i + 2] if smooth else out[[i, i]]
        P = np.stack([x + q[:, :1] * np.sin(a), y - q[:, :1] * np.cos(a), q[:, 1:] + 0 * a], -1)
        N = np.stack([nr[:, :1] * np.sin(a), -nr[:, :1] * np.cos(a), nr[:, 1:] + 0 * a], -1)
        m.sheet(ch, P, N, np.linspace(0, wide, n + 1)[None], l[i:i + 2, None], kind=kind)


def dome(m, name, x, y, z, r, squash, n, rows, rim=.16, crown=0.0, brackets=0, k=1.15, at=None, kind="dome"):
    """An iron dome on a round chart, with its rim and brackets. Ribs, seams and rivets are on the picture."""
    f = np.linspace(.02, np.pi / 2, rows + 1)
    a = np.linspace(0, 2 * np.pi, n + 1)
    fine = np.linspace(0, np.pi / 2, 200)
    run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(np.cos(fine)), squash * np.diff(np.sin(fine))))]) * r
    L = run[-1]
    c = L + .02
    name = chart(name, 2 * c, 2 * c, "iron", k)
    rho = (L - np.interp(f, fine, run))[:, None]
    lift = np.where(np.sin(f) > .93, crown, 0)[:, None]
    P = np.stack([x + r * np.cos(f)[:, None] * np.sin(a), y - r * np.cos(f)[:, None] * np.cos(a), z + lift + r * squash * np.sin(f)[:, None] + 0 * a], -1)
    N = np.stack([squash * np.cos(f)[:, None] * np.sin(a), -squash * np.cos(f)[:, None] * np.cos(a), np.sin(f)[:, None] + 0 * a], -1)
    m.sheet(name, P, N, c + rho * np.sin(a), c - rho * np.cos(a), kind=kind)
    turned(m, name + " rim", x, y, [(r + .05, z - rim * .7), (r + .07, z + rim * .3), (r - .01, z + rim * .3 + .02)], n, "iron", 1.3, kind=kind)
    for i in range(brackets):
        b = 2 * np.pi * i / brackets
        d, s = np.array((math.sin(b), -math.cos(b), 0)), np.array((math.cos(b), math.sin(b), 0))
        with m.copy(i):
            box(m, "bracket", np.array((x, y, z - rim - .12)) + d * (r - .06), (s, (0, 0, 1), d), (.11, .26, .2), "iron", "flr", 2, kind=kind)


# ---------------------------------------------------------------- round walls
class Wall:
    """A round wall on a chart as wide as its middle circle. The columns bend round a door."""

    def __init__(self, body, n, rows, seam, door=None, group="walls"):
        self.body, self.door = body, door
        self.rows = [r if isinstance(r, tuple) else (r, .008) for r in rows]
        self.mean = float(body.r(sum(h for h, _ in self.rows) / len(self.rows)))
        self.base = np.linspace(seam, seam + 360, n + 1)
        if door:  # The hole is the last column.
            edge = math.degrees(door[2] / float(body.r(door[1])))
            self.base = np.concatenate([np.linspace(door[0] + edge, door[0] + 360 - edge, n), [door[0] + 360 + edge]])
            lines = [np.interp(t, (0, 1), (door[3], door[4])) for t in (.35, .65, .88)]
            keep = [r for r in self.rows if not door[1] < r[0] < door[4] + .15 or abs(r[0] - door[1]) < .02]
            own = [(h, float(np.interp(h, *zip(*self.rows)))) for h in (*([door[1]] if door[1] > .15 else []), door[3], *lines, door[4])]
            self.rows = sorted({round(h, 4): (h, o) for h, o in keep + own}.values())
        self.low = self.rows[0][0]
        self.h = np.array([h for h, _ in self.rows])
        pts = np.array([body.at(0, h, o) for h, o in self.rows])
        self.len = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        self.name = chart(body.name, 2 * np.pi * self.mean + (.5 if door else 0), self.len[-1], group)

    def angles(self, h):
        a = self.base.copy()
        if self.door:
            c, low, half, spring, top = self.door
            w = half if h <= spring else high.half_width(self.door, min(h, top)) if h < top else 0
            w = math.degrees(w / float(self.body.r(h)))
            a[0], a[-2], a[-1] = c + w, c + 360 - w, c + 360 + w
        return a

    def ring(self, h):
        """Points, normals and chart places of all columns at a height, on the facets of the finished wall."""
        i = int(np.clip(np.searchsorted(self.h, h, "right") - 1, 0, len(self.h) - 2))
        f = (h - self.h[i]) / (self.h[i + 1] - self.h[i])
        a0, a1 = self.angles(self.h[i]), self.angles(self.h[i + 1])
        a = a0 * (1 - f) + a1 * f
        P = self.body.at(a0, *self.rows[i]) * (1 - f) + self.body.at(a1, *self.rows[i + 1]) * f
        dr = (self.body.r(h + .02) - self.body.r(max(h - .02, 0))) / (h + .02 - max(h - .02, 0))
        N = np.stack([np.sin(np.radians(a)), -np.cos(np.radians(a)), np.full(len(a), -float(dr))], -1)
        return P, N, np.radians(a - self.base[0]) * self.mean + (.2 if self.door else 0), self.len[i] * (1 - f) + self.len[i + 1] * f

    def hole(self, h):
        return bool(self.door and self.door[1] - .01 <= h < self.door[4])

    def finished(self, m):
        for h0, h1 in zip(self.h, self.h[1:]):
            (p0, n0, s0, t0), (p1, n1, s1, t1) = self.ring(h0), self.ring(h1)
            skip = np.zeros(len(self.base) - 1, bool)
            skip[-1] = self.hole((h0 + h1) / 2) if self.door else False
            m.sheet(self.name, [p0, p1], [n0, n1], [s0, s1], [[t0], [t1]], skip, kind="wall")

    def cut(self, m, tops, thick, drop=None, floor=0.0):
        """The wall up to a height for each column, with its inner face, its top and its raw ends."""
        n = len(self.base) - 1
        tops = np.asarray(tops, float).copy()
        if self.door and tops[-1] <= self.door[4] + .05:
            tops[-1] = self.door[1] if self.door[1] > .15 else 0
        gone = np.zeros(n, bool) if drop is None else np.asarray(drop)
        tops[gone] = 0
        rin = float(self.body.r(tops.max())) - thick
        centre = np.array((self.body.x, self.body.y, 0))

        def inner(h):
            P, N, s, t = self.ring(h)
            d = (P - centre) * (1, 1, 0)
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            return centre + d * rin + (0, 0, h), -d, s, t
        for j in range(n):
            if tops[j] <= floor + .02:
                continue
            levels = [h for h in self.h if h < tops[j] - .02] + [tops[j]]
            for h0, h1 in zip(levels, levels[1:]):
                if j == n - 1 and self.hole((h0 + h1) / 2):
                    continue
                pick = lambda r: [v[j:j + 2] for v in r[:3]] + [r[3]]
                (p0, n0, s0, t0), (p1, n1, s1, t1) = pick(self.ring(h0)), pick(self.ring(h1))
                m.sheet(self.name, [p0, p1], [n0, n1], [s0, s1], [[t0], [t1]], kind="wall")
            whole = [(levels[0], levels[-1])]
            if j == n - 1 and self.door and tops[j] > self.door[4]:  # Over the door only, from inside.
                whole = [(self.door[4], levels[-1])]
            for h0, h1 in whole:
                (p0, n0, s0, t0), (p1, n1, s1, t1) = pick2(inner(h0), j), pick2(inner(h1), j)
                if j == n - 1 and self.door:  # The columns at the door meet at the top of the arch: take the jambs.
                    b = self.base[-2:]
                    d = np.stack([np.sin(np.radians(b)), -np.cos(np.radians(b)), 0 * b], -1)
                    p0, p1, n0, n1 = centre + d * rin + (0, 0, h0), centre + d * rin + (0, 0, h1), -d, -d
                m.sheet(self.name, [p0, p1], [n0, n1], [s0, s1], [[t0], [t1]], tone=.86, kind="wall")
            po, _, s, _ = self.ring(tops[j])
            pi = inner(tops[j])[0]
            u = (s[j] * 1.0) % (TOPS - 1.4)
            m.sheet(tops_chart(), [po[j:j + 2], pi[j:j + 2]], (0, 0, 1), [[u, u + s[j + 1] - s[j]]] * 2, [[.015], [.985]], kind="wall")
            for q, side in (((j - 1) % n, 0), ((j + 1) % n, 1)):  # Raw ends, where the next column is lower.
                lo = tops[q]
                if lo >= tops[j] - .02 or (gone[q] and drop is not None):
                    continue
                hs = [max(lo, floor), *[h for h in self.h if lo + .02 < h < tops[j] - .02], tops[j]]
                out = np.array([self.ring(h)[0][j + side] for h in hs])
                ins = np.array([inner(h)[0][j + side] for h in hs])
                way = np.cross((0, 0, 1), out[-1] - ins[-1]) * (1 if side else -1)
                t = np.array(hs) - hs[0]
                m.sheet(self.name, np.stack([out, ins], 1), way, [[1.0, 1.0 + thick]] * len(hs), (t + self.len[0] + .5 * (lo > 1))[:, None], kind="wall")


def pick2(r, j):
    return [v[j:j + 2] for v in r[:3]] + [r[3]]


TOPS = 8.0


def tops_chart():
    return chart("wall tops", TOPS, 1.0, "walls")


WALLS = {}


def walls():
    if not WALLS:
        door = lambda b: HOLES[b.name][0]
        WALLS.update({
            "keep": Wall(KEEP, 48, (0, .45, 1.0, 1.8, 2.8, 4.1, 5.7), -105),
            "west tower": Wall(WEST, 26, (0, .45, 1.1, 2.1, 3.7, 5.6), 105),
            "east tower": Wall(EAST, 26, (0, .45, 1.1, 2.0, 3.3, 4.9), -105),
            "gate tower": Wall(PORCH, 20, (0, .5, 2.3, 3.3, 5.0), 180, door(PORCH)),
            "forge": Wall(FORGE, 24, ((0, .085), (.49, .075), (.55, .01), (1.0, .01), (2.35, .008)), 0, door(FORGE)),
            "quarters": Wall(HOME, 24, (0, .4, 1.0, 2.15), 0, door(HOME)),
            "gatehouse -1": Wall(GATES[0], 22, (0, .5, 1.3, 2.3, 3.5), 100),
            "gatehouse 1": Wall(GATES[1], 22, (0, .5, 1.3, 2.3, 3.5), -100),
            "drum": Wall(DRUM, 36, (7.95, 9.36), 180),
        })
    return WALLS


# The ring wall: its two faces and the iron cap.
R = 11.3
RING_N = 60
FACE = [(.865, 0), (.835, .73), (.655, .775), (.61, 2.12)]  # Out from the middle of the wall, height.
CAP = [(.765, 2.06), (.755, 2.295), (0, 2.355), (-.755, 2.295), (-.765, 2.06)]


def ring_angles():
    return np.linspace(math.radians(high.EDGE), math.radians(360 - high.EDGE), RING_N + 1)


def ring_point(a, d, h):
    return np.stack(np.broadcast_arrays((R + d) * np.sin(a), -(R + d) * np.cos(a), h), -1)


def ring_strip(m, name, sign, line, group, a=None, k=1.0, top=None, cap=False):
    """Strips along the ring, on two charts, since one is longer than the picture."""
    a = ring_angles() if a is None else a
    full = ring_angles()
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(line), axis=0).T))])
    half = (full[-1] - full[0]) / 2
    for part in (0, 1):
        ch = chart(f"{name} {part}", half * R, l[-1], group, k)
        lo = full[0] + part * half
        for a0, a1 in zip(a, a[1:]):
            if not lo - 1e-6 <= (a0 + a1) / 2 < lo + half:
                continue
            b = np.array((a0, a1))
            for i in range(len(line) - 1):
                (d0, h0), (d1, h1) = line[i], line[i + 1]
                g = np.array((h1 - h0, d0 - d1)) * (1 if cap else sign)
                g = g if cap else np.array(((h1 - h0) * sign, abs(d1 - d0)))
                N = np.stack([g[0] * np.sin(b), -g[0] * np.cos(b), g[1] + 0 * b], -1)
                P = [ring_point(b, (1 if cap else sign) * d, h) for d, h in ((d0, h0), (d1, h1))]
                m.sheet(ch, P, [N, N], [(b - lo) * R], [[l[i]], [l[i + 1]]], kind="wall" if not cap else "cap")


def ring_finished(m):
    ring_strip(m, "ring out", 1, FACE, "walls")
    ring_strip(m, "ring in", -1, FACE, "walls")
    ring_strip(m, "ring cap", 1, CAP, "iron", k=.9, cap=True)
    big = small = 0
    for i in range(40):
        b = math.radians(high.EDGE + (360 - 2 * high.EDGE) * i / 40)
        if i == 0:
            continue  # Inside the gate tower.
        d, s = np.array((math.sin(b), -math.cos(b), 0)), np.array((math.cos(b), math.sin(b), 0))
        if i % 4 == 0:
            with m.copy(big):
                strap(m, "strap", d, s, .36, .075, kind="cap")
                for e, side in enumerate((1, -1)):
                    with m.copy(e):
                        box(m, "strap foot", d * (R + side * .84) + (0, 0, 1.17), (s * side, (0, 0, 1), d * side), (.36, 2.38, .34), "iron", "flr", 1.6, kind="cap")
            big += 1
        else:
            with m.copy(small):
                strap(m, "thin strap", d, s, .13, .025, (.80, 2.02), kind="cap")
            small += 1


def strap(m, name, d, s, w, up, ends=None, kind=None):
    line = [(e, h + up) for e, h in CAP[1:4]]
    if ends:
        line = [ends, (ends[0] + .01, 2.30 + up), line[1], (-ends[0] - .01, 2.30 + up), (-ends[0], ends[1])]
    P = np.array([d * (R + e) + (0, 0, h) for e, h in line])
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    ch = chart(name, w, l[-1], "iron", 1.6)
    for i in range(len(P) - 1):
        n = np.cross(P[i + 1] - P[i], s)
        mid = (P[i] + P[i + 1]) / 2
        n = n if n @ (mid - (d * R + (0, 0, 2.0))) > 0 else -n
        m.sheet(ch, [P[i] + np.outer((-w / 2, w / 2), s), P[i + 1] + np.outer((-w / 2, w / 2), s)], n, [[0, w]], [[l[i]], [l[i + 1]]], kind=kind)


# ---------------------------------------------------------------- openings
def opening(m, body, hole, wide, sill=True, door=None, name=None, upto=None, full=True):
    """The dressed frame, which stands out of the wall, and its dark inside, door or fire."""
    a, low, half, spring, top = hole
    ax, mid = high.frame_axes(body, a, (low + top) / 2), body.at(a, (low + top) / 2)
    off = (low + top) / 2
    local = lambda x, y, z: mid + np.multiply.outer(np.asarray(x, float), ax[0]) + np.multiply.outer(np.asarray(y, float), ax[1]) + np.multiply.outer(np.asarray(z, float), ax[2])
    name = name or body.name + " frame"
    arch = high.arch_line(hole, 0, 6 if half < .3 else 8) + (0, spring - off)
    fat = high.arch_line(hole, wide * 1.12, 6 if half < .3 else 8) + (0, spring - off)
    foot = low - off
    ins = np.concatenate([[(half, foot)], arch, [(-half, foot)]])
    out = np.concatenate([[(half + wide * 1.12, foot)], fat, [(-half - wide * 1.12, foot)]])
    front, back = .09, .035 if door is None else -.20
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((ins + out) / 2, axis=0), axis=1))])
    w = [0, .10, .10 + wide * 1.12, .10 + wide * 1.12 + front - back]
    ch = chart(name, l[-1], w[-1], "pale", 2.0)
    side = lambda p, z: local(p[:, 0], p[:, 1], np.full(len(p), z))
    t = np.gradient((ins + out) / 2, axis=0)
    n2 = np.stack([t[:, 1], -t[:, 0]], 1)
    n2 *= np.sign((n2 * ((ins + out) / 2 - (0, foot))).sum(1))[:, None]
    n3 = n2 @ ax[:2]
    skip = None
    if upto is not None:  # Only the jambs are laid.
        skip = np.ones(len(l) - 1, bool)
        skip[[0, -1]] = False
    m.sheet(ch, [side(out, front - .10), side(out, front)], n3, [l], [[w[0]], [w[1]]], skip, kind="opening")
    m.sheet(ch, [side(out, front), side(ins, front)], ax[2], [l], [[w[1]], [w[2]]], skip, kind="opening")
    m.sheet(ch, [side(ins, front), side(ins, back)], -n3, [l], [[w[2]], [w[3]]], skip, kind="opening")
    if upto is not None:  # The jambs end in their own stone.
        for i in (1, len(l) - 2):
            p = np.array([local(*q, z) for q, z in ((out[i], front), (ins[i], front), (ins[i], -.2), (out[i], -.2))])
            m.quads(tops_chart(), [p], ax[1], [[(1, 0), (1.3, 0), (1.3, .4), (1, .4)]], kind="opening")
    if sill:
        box(m, name + " sill", local(0, foot - .06, -.04), ax, (2 * half + 2.6 * wide, .13, .36), "pale", "ftlr", 2.0, kind="opening")
    if not full:
        return local, ax
    path = np.concatenate([[(half, foot)], arch])
    path = path[:len(arch) // 2 + 2]  # Right half, from the foot to the top.
    ys = path[:, 1]
    leaf = -.085 if door == "wood" else back + .004  # The planks of a door are nearer than the fire.
    P = np.stack([local(-path[:, 0], ys, np.full(len(ys), leaf)), local(path[:, 0], ys, np.full(len(ys), leaf))], 1)
    S, T = np.stack([half - path[:, 0], half + path[:, 0]], 1), (ys - foot)[:, None]
    if door is None:
        m.sheet(dark(), P, ax[2], .05, .05, kind="light")
    else:
        m.sheet(chart(body.name + " door", 2 * half, top - low, door, 1.6), P, ax[2], S, T, kind="door")
    return local, ax


def dark():
    return chart("dark", .1, .1, "dark")


def windows(m, only=None):
    n = {}
    for b, wide in ((KEEP, .12), (WEST, .12), (EAST, .12), (PORCH, .11), (GATES[0], .12), (GATES[1], .12), (DRUM, .065)):
        for h in HOLES[b.name][1 if b is PORCH else 0:]:
            if b is not DRUM and any(o is not b and o.inside(b.at(h[0], h[3], .1)) for o in high.YARD):
                continue
            name = "gatehouse frame" if b in GATES else b.name + " frame"
            with m.copy(n.get(name, 0)):
                opening(m, b, h, wide, b is not DRUM, None, name)
            n[name] = n.get(name, 0) + 1


def doors(m, leaf=True, upto=None):
    opening(m, PORCH, HOLES["gate tower"][0], .19, False, "wood", "tall door", upto, leaf)
    opening(m, HOME, HOLES["quarters"][0], .18, False, "wood", "low door", upto, leaf)


def hearth(m, fire=True, upto=None):
    hole = HOLES["forge"][0]
    local, ax = opening(m, FORGE, hole, .22, False, "fire", "hearth", upto, fire)
    box(m, "hearth stone", local(0, -.68, .2), ax, (2.3, .2, .75), "pale", "ftlr", 1.4, kind="opening")
    if fire:
        P = [[local(x, y, z) for x in (-.76, .76)] for y, z in ((-.50, .19), (-.38, .02), (-.30, -.19))]
        m.sheet(chart("embers", 1.52, .5, "fire", 1.6), P, ax[2] + ax[1], [[0, 1.52]], [[0], [.25], [.5]], kind="light")


# ---------------------------------------------------------------- roof and gallery
def roof(m):
    (r0, z0), (r1, z1) = EAVE, TOP
    half = math.pi / high.SIDES
    flat, centre, rows = math.cos(half), np.array((0, KY, 0)), 9
    wide = lambda t: 2 * math.sin(half) * (r0 + (r1 - r0) * t)
    for f in range(high.SIDES):
        a = 2 * half * (f + .5)
        d, side = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        up = d * (r1 - r0) * flat + (0, 0, z1 - z0)
        slope = np.linalg.norm(up)
        up /= slope
        no = np.cross(side, up)
        foot = centre + d * r0 * flat + (0, 0, z0)
        ch = chart(f"slates {f % 4}", wide(0), slope + .1, "slate", 1.0)
        with m.copy(f // 4):
            for k in range(rows):
                t0, t1 = k / rows, (k + 1) / rows
                e = [np.array((-.5, .5)) * wide(t) for t in (t0, t1)]
                hi, lo = .094, .056
                row = lambda e, t, o: foot + np.outer(e, side) + up * t * slope + no * o
                s = [e[0] + wide(0) / 2, e[1] + wide(0) / 2]
                m.sheet(ch, [row(e[0], t0, hi), row(e[1], t1, lo)], no, s, [[t0 * slope + .1], [t1 * slope + .1]], kind="roof")
                m.sheet(ch, [row(e[0], t0, lo - .02), row(e[0], t0, hi)], -up, [s[0]], [[max(0, t0 * slope + .06)], [t0 * slope + .1]], kind="roof")
        with m.copy(f):
            box(m, "eave", foot + d * .03 + (0, 0, -.03), (side, (0, 0, 1), d), (wide(0) + .03, .2, .09), "iron", "fu", 1.4, kind="roof")
        q = np.array([centre + e * 2 * math.sin(half) * r * side + r * flat * d + (0, 0, z0 - .12) for r, e in ((r0, -.5), (r0, .5), (4.2, .5), (4.2, -.5))])
        m.quads(chart("soffit", 1.0, .4, "timber"), [q], (0, 0, -1), [[(0, 0), (1, 0), (1, .2), (0, .2)]], .4, kind="roof")
        a = 2 * half * f
        d, side = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        with m.copy(f):
            p, q = (centre + d * (r0 + (r1 - r0) * t) + (0, 0, z0 + (z1 - z0) * t) for t in (-.02, 1))
            t = (q - p) / np.linalg.norm(q - p)
            n = np.cross(side, t)
            n = n * np.sign(n[2])
            box(m, "roof beam", (p + q) / 2 + n * .10, (side, t, n), (.2, np.linalg.norm(q - p), .11), "iron", "flr", 1.6, kind="roof")
            box(m, "beam end", centre + d * (r0 + .06) + (0, 0, z0 - .06), (side, (0, 0, 1), d), (.21, .42, .16), "iron", "ftlru", 1.8, kind="roof")
    turned(m, "roof hoop", 0, KY, [(r1 + .12, z1 - .07), (r1 + .12, z1 + .11), (r1 - .02, z1 + .11)], 36, "iron", 1.3, kind="roof")


def gallery(m):
    r, low, mid, top, n = 4.5, 5.42, 5.98, EAVE[1] - .1, 24
    turned(m, "breastwork", 0, KY, [(r + .05, low), (r + .05, mid)], n, "wood", 1.1, kind="gallery")
    turned(m, "gallery hoop", 0, KY, [(r + .09, low - .025), (r + .09, low + .145)], n, "iron", 1.2, kind="gallery")
    turned(m, "gallery rail", 0, KY, [(r + .08, mid - .065), (r + .08, mid + .065), (r - .28, mid + .065)], n, "iron", 1.2, kind="gallery")
    for prof, t in (([(r - .28, mid - .1), (r - .28, top + .1)], 1), ):
        a = np.linspace(0, 2 * np.pi, n + 1)
        P = [np.stack([q * np.sin(a), KY - q * np.cos(a), z + 0 * a], -1) for q, z in prof]
        m.sheet(dark(), P, np.stack([np.sin(a), -np.cos(a), 0 * a], -1), .05, .05, kind="gallery")
        P = [np.stack([q * np.sin(a), KY - q * np.cos(a), low + 0 * a], -1) for q in (r - .5, r + .05)]
        m.sheet(chart("soffit", 1.0, .4, "timber"), P, (0, 0, -1), [np.linspace(0, 1, n + 1)], [[0], [.3]], tone=.4, kind="gallery")
    for i in range(24):
        a = 2 * math.pi * i / 24
        s, d, z = np.array((math.cos(a), math.sin(a), 0)), np.array((math.sin(a), -math.cos(a), 0)), (0, 0, 1)
        at = lambda q, h: np.array((0, KY, h)) + d * q
        with m.copy(i):
            box(m, "gallery post", at(r + .08, (low + top) / 2), (s, z, d), (.15, top - low, .13), "iron", "flr", 1.8, kind="gallery")
            box(m, "gallery bracket", at(r - .08, low - .1), (s, z, d), (.17, .2, .5), "iron", "flr", 1.8, kind="gallery")
            box(m, "gallery foot", at(r - .2, low - .27), (s, z, d), (.14, .2, .26), "iron", "flr", 1.8, kind="gallery")


def chimney(m, name, x, y, z, r, tall, lip, n):
    turned(m, name, x, y, [(r * 1.35, z - .1), (r * 1.12, z + .12), (r, z + .3), (r * .82, z + tall)], n, "iron", 1.0, True, kind="chimney")
    t, q = z + tall, r * .82 + lip
    turned(m, name + " lip", x, y, [(r * .8, t - .02), (q, t + .02), (q, t + .15), (q - .03, t + .19), (r * .72, t + .19), (r * .66, t + .15), (r * .66, t - .35)], n, "iron", 1.3, kind="chimney")
    a = np.linspace(0, 2 * np.pi, n // 2 + 1)
    P = [np.stack([x + q * np.sin(a), y - q * np.cos(a), t - .34 + 0 * a], -1) for q in (r * .7, .001)]
    m.sheet(dark(), P, (0, 0, 1), .05, .05, kind="chimney")


def tops(m):
    dome(m, "great dome", 0, KY, 9.4, 2.46, .57, 36, 7, .2, .03, k=1.0)
    dome(m, "west dome", -5.0, 3.6, 5.62, 1.82, .82, 28, 6, brackets=12)
    dome(m, "east dome", 5.0, 3.6, 4.92, 1.82, .82, 28, 6, brackets=12)
    dome(m, "gate dome", 0, -2.7, 5.02, 1.3, .8, 24, 5, brackets=10)
    dome(m, "forge dome", -6.6, -1.5, 2.36, 2.35, .72, 30, 6, .18, brackets=14)
    dome(m, "quarters dome", 6.6, -1.5, 2.16, 2.25, .64, 30, 6, .18, brackets=14)
    for s in (-1, 1):
        dome(m, f"gatehouse dome {s}", s * 2.7, -11.0, 3.5, 1.44, .56, 24, 5, brackets=10)
    chimney(m, "forge chimney", -6.6, -1.5, 3.95, .78, 2.2, .1, 20)
    chimney(m, "small chimney", 6.9, -1.2, 3.45, .29, .75, .05, 10)


def hoops(m):
    for b, z, n in ((GATES[0], 1.62, 22), (GATES[1], 1.62, 22), (WEST, 3.0, 26), (EAST, 2.6, 26)):
        r = float(b.r(z)) + .1
        turned(m, b.name + " hoop", b.x, b.y, [(r, z - .08), (r, z + .08), (r - .11, z + .08)], n, "iron", 1.3, kind="hoop")


# ---------------------------------------------------------------- gatehouse, banners, yard
def gatehouse(m):
    Q, zc, yf, yb, half, spring = 1.72, 1.66, -12.12, -9.95, 1.2, 1.42
    f = np.linspace(0, math.pi, 13)
    for e, (y, s) in enumerate(((yf + .16, 1), (yb - .16, -1))):
        n = np.array((0, -s, 0))
        ins = np.array([(half, 0), (half, spring * .5)] + [(half * math.cos(t), spring + half * math.sin(t)) for t in f] + [(-half, spring * .5), (-half, 0)])
        out = np.array([(Q - .02, 0), (Q - .02, spring * .5)] + [((Q - .02) * math.cos(t), zc + (Q - .02) * math.sin(t)) for t in f] + [(-Q + .02, spring * .5), (-Q + .02, 0)])
        put = lambda p, d: np.stack([s * p[:, 0], np.full(len(p), y - s * d), p[:, 1]], -1)
        with m.copy(e):
            m.sheet(chart("gate wall", 3.5, 3.5, "walls", .9), [put(ins, .0), put(out, .0)], n, [ins[:, 0] + 1.75, out[:, 0] + 1.75], [ins[:, 1], out[:, 1]], kind="gate")
            a, b = half - .01, half + .31
            line = lambda r: np.array([(r, 0), (r, spring * .5)] + [(r * math.cos(t), spring + r * math.sin(t)) for t in f] + [(-r, spring * .5), (-r, 0)])
            ins, out = line(a), line(b)
            l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((ins + out) / 2, axis=0), axis=1))])
            nn = np.array([(1, 0), (1, 0)] + [(math.cos(t), math.sin(t)) for t in f] + [(-1, 0), (-1, 0)])
            nn = np.stack([s * nn[:, 0], 0 * nn[:, 0], nn[:, 1]], -1)
            ch = chart("gate arch", l[-1], .25 + .32 + .45, "pale", 1.5)
            m.sheet(ch, [put(out, 0), put(out, .23)], nn, [l], [[0], [.25]], kind="gate")
            m.sheet(ch, [put(out, .23), put(ins, .23)], n, [l], [[.25], [.57]], kind="gate")
            m.sheet(ch, [put(ins, .23), put(ins, -.22)], -nn, [l], [[.57], [1.02]], kind="gate")
    p = np.array([(half, 0)] + [(half * math.cos(t), spring + half * math.sin(t)) for t in f] + [(-half, 0)])
    nn = np.array([(-1, 0)] + [(-math.cos(t), -math.sin(t)) for t in f] + [(1, 0)])
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    m.sheet(tops_chart(), [np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], -1) for y in (yf + .3, yb - .3)],
            np.stack([nn[:, 0], 0 * nn[:, 0], nn[:, 1]], -1), [l], [[0], [1]], tone=.6, kind="gate")
    f = np.linspace(-.12, math.pi + .12, 15)
    arc = lambda r, y: np.stack([-r * np.cos(f), np.full(len(f), y), zc + r * np.sin(f)], -1)
    N = np.stack([-np.cos(f), 0 * f, np.sin(f)], -1)
    r = Q + .06
    m.sheet(chart("hood", r * (f[-1] - f[0]), yb - yf + .2, "iron"), [arc(r, yf - .1), arc(r, yb + .1)], N, [(f - f[0]) * r], [[0], [yb - yf + .2]], kind="gate")
    for i, y in enumerate(np.linspace(yf - .04, yb + .04, 4)):
        with m.copy(i):
            ch, s = chart("hood rib", r * (f[-1] - f[0]), .25, "iron", 1.6), [(f - f[0]) * r]
            m.sheet(ch, [arc(r + .05, y - .075), arc(r + .05, y + .075)], N, s, [[.05], [.20]], kind="gate")
            m.sheet(ch, [arc(r, y - .075), arc(r + .05, y - .075)], (0, -1, 0), s, [[0], [.05]], kind="gate")
            m.sheet(ch, [arc(r, y + .075), arc(r + .05, y + .075)], (0, 1, 0), s, [[.25], [.20]], kind="gate")
    for i, (y, n) in enumerate(((yf - .1, -1), (yb + .1, 1))):
        with m.copy(i):
            m.sheet(chart("hood edge", r * (f[-1] - f[0]), .24, "iron", 1.4), [arc(Q - .16, y), arc(r, y)], (0, n, 0), [(f - f[0]) * r], [[0], [.24]], kind="gate")
    y = yf + .75
    for i, x in enumerate(np.linspace(-1.05, 1.05, 8)):
        top = spring + math.sqrt(max(0, half ** 2 - x ** 2))
        with m.copy(i - 3 if i > 2 else 1):
            box(m, "gate bar", (x, y, (.04 + top) / 2), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (.075, top - .04, .07), "iron", "flrb", 1.8, kind="gate")
    for i, z in enumerate(np.arange(.5, 2.6, .3)):
        w = half if z < spring else math.sqrt(max(0, half ** 2 - (z - spring) ** 2))
        with m.copy(i):
            box(m, "gate rail", (0, y - .03, z), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (2 * w, .07, .05), "iron", "ftb", 1.8, kind="gate")


def banners(m):
    for i, (b, a, top, low, w) in enumerate(((GATES[0], 0, 1.72, .5, .95), (GATES[1], 0, 1.72, .5, .95), (KEEP, 48, 5.05, 2.75, 1.05))):
        p, q = b.at(a, top, .14), b.at(a, low, .16)
        ax = high.frame_axes(b, a, top)
        tall = float(np.linalg.norm(p - q))
        ax[1] = (p - q) / tall
        ax[2] = np.cross(ax[0], ax[1])
        s, t = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 5))
        fold = .035 * np.sin(s * 9 + 1) * (1 - .6 * t) + .02 * np.sin(t * 7 + s * 3)
        P = p + ((s - .5) * w)[..., None] * ax[0] + ((t - 1) * tall)[..., None] * ax[1] + (fold + .012)[..., None] * ax[2]
        name = "long banner" if i == 2 else "banner"
        with m.copy(0 if i != 1 else 1):
            m.sheet(chart(name, w, tall, "cloth", 1.6), P, ax[2], s * w, t * tall, kind="banner")
        with m.copy(i):
            box(m, "banner rod", p + .03 * ax[1], ax, (w + .22, .07, .07), "iron", "ftu", 1.8, kind="banner")


def turn(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))


def lay(m, name, p, d, size, group, faces="ftlrb", **k):
    """A box on the ground, turned; size: along, across, high."""
    t = turn(d)
    box(m, name, p, (t[0], t[2], -t[1]), (size[0], size[2], size[1]), group, faces, **k)


def yard(m):
    for i, (x, y, d) in enumerate(((-3.6, -6.6, 20), (-5.6, -7.2, -30))):
        with m.copy(i):
            p, t = np.array((x, y, 0)), turn(d)
            lay(m, "anvil stump", p + (0, 0, .22), d, (.62, .5, .44), "wood", k=1.6, kind="yard")
            lay(m, "anvil foot", p + (0, 0, .52), d, (.42, .3, .18), "iron", "flrb", k=1.6, kind="yard")
            lay(m, "anvil", p + (0, 0, .70), d, (.92, .3, .2), "iron", k=1.8, kind="yard")
            lay(m, "anvil horn", p + (0, 0, .72) + t[0] * .55, d, (.4, .16, .13), "iron", k=1.8, kind="yard")
    a, r = np.linspace(0, 2 * np.pi, 13), np.array((.86, .5, .02))[:, None]
    z = np.array((.03, .34, .50))[:, None] + .05 * np.sin(a * 3) * (r > .4)
    P = np.stack([-3.35 + r * np.cos(a), -3.9 + r * np.sin(a) * .8, z], -1)
    N = np.stack([np.cos(a) + 0 * r, np.sin(a) + 0 * r, 1.4 + 0 * r * a], -1)
    m.sheet(chart("coal", 1.8, 1.8, "coal", 1.4), P, N, .9 + r * np.cos(a), .9 + r * np.sin(a), kind="yard")
    for i, (x, y, z, s, d) in enumerate(((-2.35, -4.4, 0, .6, 8), (-2.3, -5.05, 0, .5, 30), (2.0, -4.75, 0, .6, 15), (8.9, -3.2, 0, .6, -20), (8.95, -3.9, 0, .5, 10), (-7.4, -5.3, 0, .55, 35), (-6.8, -5.0, 0, .5, 5))):
        crate(m, i, x, y, s, d)
    t = turn(8)
    for row, n in ((0, 6), (1, 5), (2, 3)):
        c = np.array((2.95 + (n - 1) * .085 + row * .085, -4.35, .09 + row * .15))
        lay(m, f"iron bars {row}", c, 8, (n * .17 - .03, 1.25, .14), "iron", k=1.5, kind="yard")
    for i, (x, y, z, d) in enumerate(((-6.2, -5.9, 0, 10), (-6.85, -6.1, 0, -15), (8.0, -5.3, 0, 12), (8.65, -5.2, 0, -8), (8.3, -5.9, 0, 5), (8.3, -5.35, .36, 20))):
        cut_stone(m, i, (x, y, z), d)


def crate(m, i, x, y, s, d, z=0.0):
    with m.copy(i):  # All crates use the picture of the first; its size is .6.
        t = turn(d)
        ch = chart("crate", 1.24, 1.24, "wood", 1.6)
        c, h = np.array((x, y, z + s / 2)), s * .52
        for j, (u, v, n) in enumerate(((t[0], t[2], -t[1]), (t[1], t[2], t[0]), (t[0], t[1], t[2]), (-t[1], t[2], -t[0]), (-t[0], t[2], t[1]))):
            with m.copy(max(0, j - 2)):
                o = [(0, 0), (.62, 0), (0, .62), (.62, 0), (0, 0)][j]
                m.quads(ch, [[c + n * h + a * u * h + b * v * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], n, [[(o[0] + a, o[1] + b) for a, b in ((0, 0), (.61, 0), (.61, .61), (0, .61))]], kind="yard")


def cut_stone(m, i, p, d, size=1.0, tone=1.0, kind="yard"):
    with m.copy(i):
        t = turn(d)
        box_scaled(m, "cut stone", np.array(p, float) + (0, 0, .18 * size), (t[0], t[2], -t[1]), (.56, .35, .42), size, "pale", tone, kind)


def box_scaled(m, name, o, ax, size, k, group, tone, kind):
    """A bigger or smaller copy of a box with the same picture."""
    if k == 1.0:
        return box(m, name, o, ax, size, group, "ftlrb", 1.5, tone, kind)
    s = Mesh()
    box(s, name, (0, 0, 0), np.eye(3), size, group, "ftlrb", 1.5)
    co, no = np.concatenate(s.co), np.concatenate(s.no)
    if not m.bake:
        m.quads(name, co * k @ np.asarray(ax, float) + o, no @ np.asarray(ax, float), np.concatenate(s.st), tone, kind)


def ground(m, n=36):
    a = np.linspace(0, 2 * np.pi, n + 1)
    r = np.array((10.8, 9.7, 7.4, 4.6, .01))[:, None]
    P = np.stack([r * np.sin(a), -r * np.cos(a), .02 + 0 * r * a], -1)
    m.sheet(chart("ground", 21.6, 21.6, "mud", .42), P, (0, 0, 1), 10.8 + P[..., 0], 10.8 + P[..., 1], kind="ground")
    x, y = np.meshgrid((-1.35, 1.35), (-12.15, -9.9))
    m.sheet(chart("gate path", 2.7, 2.3, "mud", .8), np.stack([x, y, .025 + 0 * x], -1), (0, 0, 1), x + 1.35, y + 12.15, kind="ground")
    lay(m, "door step", (0, -4.62, .06), 0, (1.7, .7, .14), "pale", "ftlr", k=1.4, kind="ground")


# ---------------------------------------------------------------- what is hidden
def seen(m):
    """Faces inside a closed body are never seen."""
    co = np.concatenate(m.co)
    inside = np.zeros(co.shape[:2], bool)
    use = np.ones(len(co), bool)
    deep = np.isin(m.kind, ("door", "light", "opening"))  # Set into the wall, and seen through its holes.
    whole = np.concatenate([co, co.mean(1, keepdims=True)], 1)
    for b in [*high.YARD, *GATES]:
        q = np.hypot(whole[..., 0] - b.x, whole[..., 1] - b.y) < b.r(whole[..., 2]) - .06
        use &= ~(q & (whole[..., 2] < b.high + .02)).all(1)
    use &= ~((np.hypot(whole[..., 0], whole[..., 1] - KY) < 4.05) & (whole[..., 2] < 5.0)).all(1)
    return use | deep


def drop_hidden(m):
    use = seen(m)
    m.co, m.no, m.st = [np.concatenate(m.co)[use]], [np.concatenate(m.no)[use]], [np.concatenate(m.st)[use]]
    for k in ("ch", "tone", "kind"):
        setattr(m, k, [v for v, u in zip(getattr(m, k), use) if u])


def building(m):
    for w in walls().values():
        w.finished(m)
    ring_finished(m)
    for part in (windows, doors, hearth, roof, gallery, tops, hoops, gatehouse, banners, yard, ground):
        part(m)


def finished():
    pack()
    m = Mesh()
    building(m)
    drop_hidden(m)
    return m


# ---------------------------------------------------------------- the building site
FAR = np.array((60.0, 60.0, 0))  # Where the high pieces for the site stand, away from the building.
BOARDS = 5


def high_patches():
    """High pieces the finished building has not: the raw top of a wall, sawn beams, an iron plate."""
    flat = lambda u, h, o: np.stack(np.broadcast_arrays(FAR[0] + np.asarray(u, float), FAR[1] + np.asarray(h, float), np.asarray(o, float)), -1)
    hs = np.array((0, .50, 1.0))
    lines = high.bed_lines(hs)
    for i in (0, 1):
        high.lay_course(flat, high.split(TOPS, .62), lines[i], lines[i + 1], lambda: high.weather(1.5, 9) * 1.06)
    u, h = np.meshgrid(np.linspace(0, TOPS, 9), (0, 1))
    high.grid("mortar", flat(u, h, -high.JOINT * .75), np.stack([u, h], -1), (1.15, 1.17, 1.05))
    for i in range(BOARDS):
        tone = np.array((1.28, 1.16, 1.0)) * high.rng.uniform(.86, 1.02)
        high.block("wood", FAR + (2, 3 + i * .5, -.1), np.eye(3), (4.0, .24, .2), .022, tone, 9, .004)
    high.block("iron", FAR + (.7, 7, -.05), np.eye(3), (1.4, 1.1, .1), .02, (.9, .9, .92), 6)
    for y in (6.5, 7.5):
        high.block("band", FAR + (.7, y, 0), np.eye(3), (1.4, .1, .03), .01, (1, 1, 1), 6)
        for x in np.linspace(.1, 1.3, 6):
            high.rivet(FAR + (x, y, .012), (0, 0, 1), .03)


    x, y = np.meshgrid(np.linspace(-.3, 6.3, 23), np.linspace(-.3, 6.3, 23))  # Trodden earth inside the unfinished walls.
    p = np.stack([x, y + 9, .01 + .012 * np.sin(x * 4 + np.sin(y * 3)) * np.sin(y * 5)], -1) + FAR
    high.grid("mud", p, p[..., :2] / 3, (.80, .74, .67))


def patches(m):
    flat = lambda ch, x, y, w, h: m.quads(ch, [[FAR + (x, y, .01), FAR + (x + w, y, .01), FAR + (x + w, y + h, .01), FAR + (x, y + h, .01)]], (0, 0, 1), [[(0, 0), (w, 0), (w, h), (0, h)]])
    flat(tops_chart(), 0, 0, TOPS, 1.0)
    for i in range(BOARDS):
        flat(chart(f"board {i}", 4.0, .24, "wood", 1.6), 0, 2.88 + i * .5, 4.0, .24)
    flat(chart("plate", 1.4, 1.1, "iron", 1.2), 0, 6.45, 1.4, 1.1)
    flat(chart("floor", 6.0, 6.0, "mud", .5), 0, 9, 6.0, 6.0)
    chart("rope", .1, .1, "rope")
    chart("mortar mix", .1, .1, "mix")
    dark()
    chart("soffit", 1.0, .4, "timber")


def beam(m, a, b, w=.2, d=None, up=(0, 0, 1), ends=True, board=0, tone=1.0, kind="wood", ch=None):
    """A sawn timber from a to b."""
    a, b, d = np.asarray(a, float), np.asarray(b, float), d or w
    t = b - a
    long = np.linalg.norm(t)
    t /= long
    up = np.asarray(up, float) if abs(t @ up) < .95 else np.array((0, 1.0, 0))
    s = np.cross(t, up)
    s /= np.linalg.norm(s)
    u = np.cross(s, t)
    corner = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    P = [[p + x * s * w / 2 + y * u * d / 2 for x, y in corner] for p in (a, b)]
    use = min(4.0, max(1.0, long))
    off = (board * 1.37) % (4.0 - use + 1e-6)
    for i in range(4):
        j = (i + 1) % 4
        n = np.cross(t, np.asarray(P[0][j]) - P[0][i])
        c = ch or f"board {(board + i) % BOARDS}"
        st = [(.05, .05)] * 4 if ch else [(off, .01), (off + use, .01), (off + use, .23), (off, .23)]
        m.quads(c, [[P[0][i], P[1][i], P[1][j], P[0][j]]], n, [st], tone, kind)
    if ends:
        for p, n in ((P[0], -t), (P[1], t)):
            m.quads(ch or f"board {board % BOARDS}", [p], n, [[(.02, .02), (.02, .2), (.2, .2), (.2, .02)]], tone * 1.05, kind)


def iron(m, p, t, w, long=.12):
    """A forged band round a timber."""
    p, t = np.asarray(p, float), np.asarray(t, float) / np.linalg.norm(t)
    q = Mesh()
    beam(q, p - t * long / 2, p + t * long / 2, w, ends=False)
    co = np.concatenate(q.co)
    m.quads("plate", co, np.concatenate(q.no), [[(.1, 0), (.5, 0), (.5, .1), (.1, .1)]] * len(co), 1.0, "wood")


def scaffold(m, outer, inner, levels, top, low=0.0):
    """Posts along a line, planks to the wall and handrails. One line of posts a bay."""
    n = len(outer)
    for i, p in enumerate(outer):
        beam(m, (*p, low), (*p, top), .19, board=i)
        for k, z in enumerate(levels):
            q = inner[k][i]
            beam(m, (*p, z - .13), (*q, z - .13), .13, board=i + k, ends=False)
    for i in range(n - 1):
        for k, z in enumerate(levels):
            a, b, c, d = (np.array((*q, z)) for q in (outer[i], outer[i + 1], inner[k][i + 1], inner[k][i]))
            for j in range(3):  # Three planks a bay.
                f, g = j / 3 + .012, (j + 1) / 3 - .012
                e0, e1, e2, e3 = a + (d - a) * f, b + (c - b) * f, b + (c - b) * g, a + (d - a) * g
                bd = f"board {(i * 2 + j + k) % BOARDS}"
                tone = .9 + .16 * ((i * 7 + j * 5 + k * 3) % 4) / 3
                m.quads(bd, [[e0, e1, e2, e3]], (0, 0, 1), [[(.2, .01), (2.6, .01), (2.6, .23), (.2, .23)]], tone, "wood")
                if j == 0:
                    m.quads(bd, [[e0 - (0, 0, .09), e1 - (0, 0, .09), e1, e0]], (*(e0 - e3)[:2], 0), [[(0, 0), (2.4, 0), (2.4, .1), (0, .1)]], tone * .9, "wood")
            for up in (.5, .98):
                beam(m, a + (0, 0, up), b + (0, 0, up), .085, board=i + 2, ends=False)


def ladder(m, foot, head, wide=.5, rungs=8):
    foot, head = np.asarray(foot, float), np.asarray(head, float)
    for e in (-1, 1):
        beam(m, foot + (e * wide / 2, 0, 0), head + (e * wide / 2, 0, 0), .09, board=1)
    for i in range(1, rungs + 1):
        c = foot + (head - foot) * i / (rungs + 1)
        beam(m, c - (wide / 2, 0, 0), c + (wide / 2, 0, 0), .06, ends=False, board=i)


MAST, TALL = np.array((3.2, -6.6, 0)), 8.2
TIP, TAIL = MAST + (-1.6, 3.4, TALL + 1.0), MAST + (.85, -1.8, TALL - .5)
WHEEL = MAST + (1.75, .1, 1.72)


def crane(m, load):
    """The one treadwheel crane, in the yard at the right of the way to the door, as in the approved stages."""
    for part in (crane_mast, crane_jib, crane_wheel, crane_axle):
        part(m)
    crane_rope(m, load)
    crane_load(m, load)
    cut_stone(m, 1, (TIP[0], TIP[1], load), 0, 1.5, 1.02, "wood")


def crane_mast(m):
    b, tall = MAST, TALL
    for i, (x, y) in enumerate(((-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2))):
        beam(m, b + (x, y, .16), b + (x * .06, y * .06, 3.4), .22, board=i)
        cut_stone(m, 1, b + (x, y, 0), 45, .7, kind="wood")
    for d in ((1.35, 1.35), (1.35, -1.35)):
        beam(m, b + (-d[0], -d[1], .26), b + (d[0], d[1], .26), .26, board=2)
    beam(m, b, b + (0, 0, tall), .42, board=3)
    for z in (3.4, 5.4, 7.6):
        iron(m, b + (0, 0, z), (0, 0, 1), .47, .2)


def crane_jib(m):
    """What swings on the mast."""
    beam(m, TAIL, TIP, .32, board=1)
    beam(m, MAST + (0, 0, TALL - 2.2), MAST + (-.75, 1.6, TALL + .3), .2, board=4, ends=False)
    for f in (.1, .45, .93):
        iron(m, TAIL + (TIP - TAIL) * f, TIP - TAIL, .37, .16)
    beam(m, TIP, MAST + (0, 0, TALL + .25), .05, ch="rope", ends=False)


def crane_wheel(m):
    """The wheel, turning on Y: men walk inside it."""
    w, r, n = WHEEL, 1.5, 12
    at = lambda a, q, y: w + np.array((q * math.cos(a), y, q * math.sin(a)))
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for y in (-.5, .5):
            beam(m, at(a0, r, y), at(a1, r, y), .1, .2, up=at((a0 + a1) / 2, 1, 0) - w, board=i, ends=False)
        for q, s in ((r + .04, 1), (r - .04, -1)):
            nrm = (at((a0 + a1) / 2, 1, 0) - w) * s
            m.quads(f"board {i % BOARDS}", [[at(a0, q, -.5), at(a1, q, -.5), at(a1, q, .5), at(a0, q, .5)]], nrm, [[(0, .01), (0, .23), (1.2, .23), (1.2, .01)]], .92, "wood")
        if i % 2 == 0:
            for y in (-.5, .5):
                beam(m, w + (0, y, 0), at(a0, r, y), .09, up=(0, 1, 0), board=i, ends=False)


def crane_axle(m):
    w = WHEEL
    beam(m, w - (0, .95, 0), w + (0, .95, 0), .2, board=2)
    for y in (-.8, .8):
        for x in (-.7, .7):
            beam(m, (w[0] + x, w[1] + y, 0), w + (0, y, 0), .16, board=3)
    beam(m, MAST + (0, 0, TALL + .25), w + (0, 0, .1), .05, ch="rope", ends=False)


def crane_rope(m, load):
    beam(m, (TIP[0], TIP[1], load + 1.35), TIP - (0, 0, .1), .055, ch="rope", ends=False)


def crane_load(m, load):
    c = np.array((TIP[0], TIP[1], load))
    hook = c + (0, 0, 1.35)
    for x, y in ((-.36, -.28), (.36, -.28), (.36, .28), (-.36, .28)):
        beam(m, c + (x, y, .5), hook, .035, ch="rope", ends=False)


def pallet(m, x, y, w, d, z=0.0):
    for i, e in enumerate((-.38, .38)):
        beam(m, (x - w / 2, y + e * d, z + .06), (x + w / 2, y + e * d, z + .06), .12, board=i)
    for i, e in enumerate((-.36, 0, .36)):
        beam(m, (x + e * w, y - d / 2, z + .15), (x + e * w, y + d / 2, z + .15), .26, .06, board=i + 2)


def stock(m, stage):
    for j in range(2 if stage == 1 else 1):  # Cut stone in rows, on pallets.
        for i in range(4):
            x, y = -12.6 + i * 1.5, -11.0 - j * 1.5
            pallet(m, x, y, 1.2, 1.1)
            for a in (-.29, .29):
                for b in (-.24, .24):
                    for k in range(2):
                        cut_stone(m, 1, (x + a, y + b, .18 + k * .37), 0, 1.02, .9 + .12 * ((i + k + int(a > 0) * 2 + j) % 3) / 2, "wood")
    for k in range(4 if stage == 1 else 3):  # One straight pile of timber.
        for i in range(5):
            beam(m, (7.0, -13.2 + i * .29, .32 + k * .27), (11.0, -13.2 + i * .29, .32 + k * .27), .245, board=i + 2 * k, tone=.70 + .12 * ((i * 3 + k * 2) % 4))
    for x in (7.6, 10.4):
        beam(m, (x, -13.45, .09), (x, -11.8, .09), .18)
    # Mortar: sand, a tub and a trough, by the way to the gate.
    a, r = np.linspace(0, 2 * np.pi, 13), np.array((.95, .5, .02))[:, None]
    P = np.stack([-2.9 + r * np.cos(a), -7.4 + .8 * r * np.sin(a), np.array((.0, .33, .48))[:, None] + 0 * a], -1)
    m.sheet("mortar mix", P, np.stack([np.cos(a) + 0 * r, np.sin(a) + 0 * r, 1.6 + 0 * r * a], -1), .05, .05, tone=1.0, kind="wood")
    a = np.linspace(0, 2 * np.pi, 13)
    for x, y, q, h in ((-1.55, -7.7, .42, .42), (-1.45, -8.65, .24, .34)):
        for i in range(12):
            e = a[i:i + 2]
            P = lambda s, z: np.stack([x + s * np.cos(e), y + s * np.sin(e), z + 0 * e], -1)
            N = np.stack([np.cos(e), np.sin(e), 0 * e], -1)
            m.sheet(f"board {i % BOARDS}", [P(q, 0), P(q * 1.08, h)], N, [[.05, .05], [.6, .6]], [[.0, .24]], kind="wood")
            m.sheet(f"board {i % BOARDS}", [P(q * .92, h - .12), P(q * .98, h)], -N, [[.05, .05], [.2, .2]], [[.0, .24]], tone=.7, kind="wood")
            m.sheet(f"board {i % BOARDS}", [P(q * .98, h), P(q * 1.08, h)], (0, 0, 1), [[.05, .05], [.2, .2]], [[.0, .24]], kind="wood")
        m.sheet("mortar mix", [np.stack([x + s * np.cos(a[::2]), y + s * np.sin(a[::2]), h - .11 + 0 * a[::2]], -1) for s in (q * .95, .001)], (0, 0, 1), .05, .05, tone=.8, kind="wood")
    # A banker: a stone being dressed on a block of oak.
    for x, y in ((5.2, -13.4), (-4.7, -13.6)):
        beam(m, (x, y, 0), (x, y, .5), .5, board=1)
        cut_stone(m, 1, (x, y, .5), 10, 1.1, 1.04, "wood")
    if stage == 2:
        for i in range(3):  # Iron plates for the domes.
            x = 12.7 + i * 1.7
            pallet(m, x, -8.2, 1.4, 1.2)
            for k in range(3):
                z = .22 + k * .08
                P = lambda e: [(x + s * .7, -8.2 + t * .55, e) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                if k == 2:
                    m.quads("plate", [P(z)], (0, 0, 1), [[(0, 0), (1.4, 0), (1.4, 1.1), (0, 1.1)]], 1.0, "wood")
                for j, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
                    p, q = np.array(P(z)[j]), np.array(P(z)[(j + 1) % 4])
                    m.quads("plate", [[p - (0, 0, .06), q - (0, 0, .06), q, p]], n, [[(0, .4), (1.4, .4), (1.4, .46), (0, .46)]], .8, "wood")
        # The dome of a side tower waits on its cradle.
        x, y = -14.4, -7.2
        with m.copy(1):
            dome(m, "west dome", x, y, .62, 1.82, .82, 28, 6, kind="wood")
        for e in (-1.25, 1.25):
            beam(m, (x - 2.0, y + e, .45), (x + 2.0, y + e, .45), .2, board=1)
            beam(m, (x + e, y - 2.0, .28), (x + e, y + 2.0, .28), .2, board=2)
            for f in (-1.25, 1.25):
                beam(m, (x + e, y + f, 0), (x + e, y + f, .4), .22, board=3, ends=False)


SEED = {"keep": 0, "west tower": 2, "east tower": 4, "gate tower": 1, "forge": 3, "quarters": 5, "gatehouse -1": 6, "gatehouse 1": 7, "ring": 8}
# Course on which each wall ends: about one metre, then about two thirds of the wall.
CUT = {1: {"keep": .95, "west tower": .8, "east tower": .75, "gate tower": .78, "forge": .5, "quarters": .63, "gatehouse -1": .75, "gatehouse 1": .75},
       2: {"keep": 3.45, "west tower": 3.1, "east tower": 2.85, "gate tower": 2.75, "forge": 1.42, "quarters": 1.28, "gatehouse -1": 1.83, "gatehouse 1": 1.75}}
THICK = {"keep": 1.0, "west tower": .6, "east tower": .6, "gate tower": .45, "forge": .5, "quarters": .5, "gatehouse -1": .55, "gatehouse 1": .55}


def beds(name):
    if not high.BEDS:
        high.build()
    return high.BEDS[name]


def steps(hs, cut, n, seed, limit=99.0):
    """A height for each column: whole courses, that go up and down in long steps as masons leave them."""
    k = int(np.argmin(np.abs(hs - cut)))
    rng = np.random.default_rng(seed)
    out, now = [], 0
    while len(out) < n:
        now = [0, 1, 0, -1][(len(out) // 4 + int(rng.integers(0, 2))) % 4] if len(hs) > 5 else 0
        out += [now] * int(rng.integers(3, 6))
    out = np.array(out[:n])
    return np.minimum(hs[np.clip(k + out, 1, len(hs) - 1)], limit)


def ring_columns():
    """The ring wall stops inside the gatehouses."""
    a = ring_angles()
    a = a[(a > math.radians(21.2)) & (a < math.radians(338.8))]
    return np.concatenate([[math.radians(21.2)], a, [math.radians(338.8)]])


def ring_tops(stage):
    n = len(ring_columns()) - 1
    if stage == 1:
        return np.where((np.arange(n) // 5) % 3 == 1, .36, .73)
    return steps(beds("ring wall out"), 1.27, n, SEED["ring"])


def ring_stage(m, stage):
    a, tops = ring_columns(), ring_tops(stage)
    cuts = lambda top: [(d, h) for d, h in FACE if h < top - .01] + [(float(np.interp(top, [h for _, h in FACE], [d for d, _ in FACE])), top)]
    for j, top in enumerate(tops):
        for sign, name in ((1, "ring out"), (-1, "ring in")):
            line, b = cuts(top), a[j:j + 2]
            full = ring_angles()
            half = (full[-1] - full[0]) / 2
            part = int((b.mean() - full[0]) // half)
            lo = full[0] + part * half
            l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(FACE), axis=0).T))])
            at = lambda h: float(np.interp(h, [q for _, q in FACE], l))
            for (d0, h0), (d1, h1) in zip(line, line[1:]):
                N = np.stack([(h1 - h0) * sign * np.sin(b), -(h1 - h0) * sign * np.cos(b), abs(d1 - d0) + 0 * b], -1)
                m.sheet(f"{name} {part}", [ring_point(b, sign * d0, h0), ring_point(b, sign * d1, h1)], [N, N], [np.clip((b - lo) * R, 0, half * R)], [[at(h0)], [at(h1)]], kind="wall")
        d = cuts(top)[-1][0]
        u = (j * 1.183) % (TOPS - 1.4)
        for d0, d1 in ((d, 0), (0, -d)):
            m.sheet(tops_chart(), [ring_point(b, d0, top), ring_point(b, d1, top)], (0, 0, 1), [[u, u + 1.18]], [[.015], [.985]], kind="wall")
        for q, e in ((j - 1, 0), (j + 1, 1)):
            low = tops[q] if 0 <= q < len(tops) else 0
            if low < top - .02:
                c = b[e]
                way = np.array((math.cos(c), math.sin(c), 0)) * (1 if e else -1)
                d2 = float(np.interp(low + .01, [h for _, h in FACE], [v for v, _ in FACE]))
                P = [[ring_point(c, s * x, h) for s in (1, -1)] for x, h in ((d2, low), (d, top))]
                m.sheet("ring out 0", P, way, [[3, 4.3]], [[.9], [.9 + top - low]], kind="wall")


def shell_tops(name, stage):
    """Height of each column of a wall in a stage."""
    w = walls()[name]
    tops = steps(beds(name), CUT[stage][name], len(w.base) - 1, SEED[name] * 10 + stage)
    if w.door:
        c, low, half, spring, top = w.door
        if CUT[stage][name] > top + .1:
            tops[-1] = tops[[0, -2]].min()  # The arch is closed: the wall goes on over it.
            tops[[0, -2]] = tops[-1]
        else:
            near = beds(name)[np.argmin(np.abs(beds(name) - min(spring, CUT[stage][name])))]
            tops[[0, 1, -3, -2]] = np.minimum(tops[[0, 1, -3, -2]], near)
            tops[-1] = low if low > .15 else 0
    return tops


def shells(m, stage):
    for name, w in walls().items():
        if name == "drum":
            continue
        tops = shell_tops(name, stage)
        P = w.ring(.5)[0]
        mid = (P[:-1] + P[1:]) / 2
        drop = None
        if name not in ("keep", "gatehouse -1", "gatehouse 1"):  # Nothing runs on inside the keep.
            drop = np.hypot(mid[:, 0], mid[:, 1] - KY) < float(KEEP.r(.5)) - .25
        w.cut(m, tops, THICK[name], drop)


def frame(m, x, y, w, h, t=.2):
    for i, e in enumerate((-1, 1)):
        beam(m, (x + e * w / 2, y, 0), (x + e * w / 2, y, h), t, board=i)
    beam(m, (x - w * .62, y, h + t / 2), (x + w * .62, y, h + t / 2), t, board=2)


def floors(m):
    """Trodden earth inside the unfinished walls."""
    a = np.linspace(0, 2 * np.pi, 21)
    for i, b in enumerate((*high.YARD, *GATES)):
        r = np.array((float(b.r(.3)) - THICK[b.name] * .6, .01))[:, None]
        P = np.stack([b.x + r * np.sin(a), b.y - r * np.cos(a), .03 + .002 * i + 0 * r * a], -1)
        m.sheet("floor", P, (0, 0, 1), 3 + r * np.sin(a) * .58, 3 - r * np.cos(a) * .58, kind="ground")


def footing(m):
    """Timber and lines of the foundation."""
    frame(m, 0, -4.42, 1.45, 2.3)
    for s in (-1, 1):  # Low trestles by the keep.
        c = np.array((s * 3.3, -3.75, 0))
        for e in (-1, 1):
            for d in (-.25, .25):
                beam(m, c + (e, d, 0), c + (e * .95, d * .4, .72), .1, board=1)
        for d in (-.17, .17):
            beam(m, c + (-1.35, d, .77), c + (1.35, d, .77), .31, .09, board=2 + int(d > 0))
    for i, (p, q) in enumerate((((-1.3, -13.2), (-1.3, -8.4)), ((1.3, -13.2), (1.3, -8.4)))):  # String lines of the gate.
        for e in (p, q):
            beam(m, (*e, 0), (*e, .6), .08, board=i)
        beam(m, (*p, .5), (*q, .5), .03, ch="rope", ends=False)


def scaffolds(m, levels=(1.45, 2.85), top=4.05, low=0.0):
    polar = lambda c, r, d: (c[0] + r * math.cos(math.radians(d)), c[1] + r * math.sin(math.radians(d)))

    def run(parts):
        outer, inner = [], [[] for _ in levels]
        for b, r, arc in parts:
            for d in arc:
                outer.append(polar((b.x, b.y), r, d))
                for i, z in enumerate(levels):
                    inner[i].append(polar((b.x, b.y), max(float(b.r(z)) + .1, r - 1.15), d))
        scaffold(m, outer, inner, levels, top, low)
    run([(EAST, 2.95, (-46, -14, 18, 50)), (KEEP, 6.0, (52, 71, 90, 109, 128)), (WEST, 2.95, (130, 162, 194, 226))])
    run([(KEEP, 5.95, (229, 240, 251))])
    run([(KEEP, 5.95, (289, 300, 311))])


def ladders(m):
    ladder(m, (-3.15, -4.75, 0), (-3.0, -3.15, 3.55))
    ladder(m, (3.15, -4.75, 0), (3.0, -3.15, 3.55))


def gate_centring(m):
    for s in (-1, 1):
        beam(m, (s * 1.12, -11.9, 0), (s * 1.12, -11.9, 1.5), .22, board=1)
        iron(m, (s * 1.12, -11.9, .5), (0, 0, 1), .26, .12)
    f = np.linspace(0, math.pi, 9)
    for i, (a, b) in enumerate(zip(f, f[1:])):
        beam(m, (1.12 * math.cos(a), -11.9, 1.5 + 1.12 * math.sin(a)), (1.12 * math.cos(b), -11.9, 1.5 + 1.12 * math.sin(b)), .24, .2, up=(0, 1, 0), board=i, ends=False)
    beam(m, (-1.12, -11.9, 1.5), (1.12, -11.9, 1.5), .14, board=3, ends=False)
    iron(m, (0, -11.9, 2.62), (1, 0, 0), .3, .16)


def door_centring(m):
    """Forge and quarters wait for their arches on timber centring."""
    for b, (c, low, half, spring, top) in ((FORGE, HOLES["forge"][0]), (HOME, HOLES["quarters"][0])):
        p = b.at(c, spring, -.12)
        s = np.array((math.cos(math.radians(c)), math.sin(math.radians(c)), 0))
        for e in (-1, 1):
            beam(m, p + s * e * (half - .08) - (0, 0, spring - low), p + s * e * (half - .08), .12, board=2)
        g = np.linspace(0, math.pi, 6)
        at = lambda t: p + s * (half - .06) * math.cos(t) + (0, 0, (top - spring - .04) * math.sin(t))
        for i, (a, d) in enumerate(zip(g, g[1:])):
            beam(m, at(a), at(d), .14, .3, up=np.cross(s, (0, 0, 1)), board=i, ends=False)


def stage(k):
    pack()
    m = Mesh()
    ground(m)
    floors(m)
    ring_stage(m, k)
    shells(m, k)
    crane(m, 2.2 if k == 1 else 4.75)
    stock(m, k)
    for part in (footing,) if k == 1 else (doors_stage, scaffolds, ladders, gate_centring, door_centring):
        part(m)
    return m


def doors_stage(m):
    """The frame of the tall door is closed; those of forge and quarters have only their jambs."""
    opening(m, PORCH, HOLES["gate tower"][0], .19, False, "wood", "tall door", None, False)
    opening(m, HOME, HOLES["quarters"][0], .18, False, "wood", "low door", 1, False)
    hearth(m, False, 1)


# ---------------------------------------------------------------- the picture
PACKED = []


def pack():
    """Places every chart on the picture, as large as they all fit."""
    if PACKED:
        return PACKED[0]
    m = Mesh(bake=True)
    building(m)
    patches(m)
    orders = [sorted(CHARTS.values(), key=key) for key in (lambda c: (-c.h * c.k, -c.w * c.k), lambda c: -max(c.h, c.w) * c.k, lambda c: -c.h * c.w * c.k ** 2)]
    lo, hi, items = 20.0, 220.0, orders[0]
    while hi - lo > .5:
        mid = (lo + hi) / 2
        good = next((o for o in orders if place(o, mid)), None)
        lo, hi, items = (mid, hi, good) if good else (lo, mid, items)
    place(items, lo)
    PACKED.append(lo)
    return lo


def place(items, scale):
    """Each chart goes to the free rectangle it fits best (maximal rectangles)."""
    free = np.array([[0, 0, SIZE, SIZE]])
    for c in items:
        c.scale = scale * c.k
        w, h = (int(math.ceil(v * c.scale)) + 2 * MARGIN for v in (c.w, c.h))
        room = np.stack([free[:, 2] - free[:, 0] - w, free[:, 3] - free[:, 1] - h], 1)
        ok = room.min(1) >= 0
        if not ok.any():
            return False
        x, y = free[np.argmin(np.where(ok, room.min(1) * 10000 + room.max(1), 1 << 40))][:2]
        c.x, c.y = int(x) + MARGIN, int(y) + MARGIN
        cut = (free[:, 0] < x + w) & (free[:, 2] > x) & (free[:, 1] < y + h) & (free[:, 3] > y)
        new = [free[~cut]]
        for x0, y0, x1, y1 in free[cut]:
            new.append(np.array([r for r in ((x0, y0, x, y1), (x + w, y0, x1, y1), (x0, y0, x1, y), (x0, y + h, x1, y1)) if r[2] > r[0] and r[3] > r[1]]).reshape(-1, 4))
        free = np.unique(np.concatenate(new), axis=0)
        inside = ((free[:, None, :2] >= free[None, :, :2]) & (free[:, None, 2:] <= free[None, :, 2:])).all(2)
        np.fill_diagonal(inside, False)
        free = free[~inside.any(1)]
    return True


def bake_parts():
    pack()
    m = Mesh(bake=True)
    building(m)
    patches(m)
    return m
