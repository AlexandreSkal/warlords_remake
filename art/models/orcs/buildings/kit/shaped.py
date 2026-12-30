"""Pieces of the Orc buildings that are not logs (T688), first used by the Shaman's Hut. b: a kit.Building.

shaped_wall  courses of mud brick on any closed plan that changes with the height, with holes for doors and windows cut through it
loop         a closed ring of clay, as thick as told at each place; ropes are round.ring_tube
cloth        a torn length of cloth that hangs
flat_stone   a slab of a path
drop         a tusk that hangs by its root
open_turned  `turned` without the lids at its ends

place(a, z): a place on a wall. a is the way it looks, 0 to the front, a quarter turn to the right of who looks at the building."""
import math

import numpy as np

import textures
from kit import UP, Face, halves, polygon, rnd, tube, unit, vec


def mix(a, b, t):
    return a + (b - a) * t


def across(place, a, z):
    """The way out of a wall at a place of it."""
    e = 1e-3
    return unit(np.cross(place(a + e, z) - place(a - e, z), place(a, z + e) - place(a, z - e)))


def edge_of(place, a, wide):
    """z -> the angle where a hole ends that is `wide` metres to the side of a."""
    def at(z):
        s = unit(place(a + .01, z) - place(a - .01, z))
        lo, hi = (0, 1.4) if wide > 0 else (-1.4, 0)
        for _ in range(30):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if (place(a + m, z) - place(a, z)) @ s < wide else (lo, m)
        return a + (lo + hi) / 2
    return at


def shaped_wall(b, place, top, rows, n, hours, thick=.42, parts=5, mat="brick", seed=0, turns=3, holes=(), upright=False):
    """rows: how many, or their heights from 0 to top. upright: the sides of a hole keep their angle, for holes over each other on a wall that leans. Rows laid one on the other, each in parts that come one after the other round it, so that a wall half up ends in steps of brick.
    holes: (a, half its width, from height, to height). turns: how often the picture goes round, a whole number."""
    g, tile = rnd(top, n, seed), 4.2
    heights = None if isinstance(rows, int) else list(rows)
    rows = rows if heights is None else len(heights) - 1
    level = lambda h: top * h / rows if heights is None else heights[h]  # noqa: E731
    marks = []                                                      # (order, angle at a height, the hole that begins there)
    wide = []                                                       # upright: the angles each hole takes
    for h, (a, half, z0, z1) in enumerate(holes):
        l, r, m = edge_of(place, a, -half), edge_of(place, a, half), max(1, round(half * 2 / .8))
        if upright:
            wide.append((l((z0 + z1) / 2), r((z0 + z1) / 2)))
            marks += [(v % math.tau, lambda z, v=v: v, None) for v in wide[-1]]
            continue
        for k in range(m + 1):
            f = lambda z, l=l, r=r, t=k / m: mix(l(z), r(z), t)  # noqa: E731
            marks.append((f(0) % math.tau, f, h if k < m else None))
    clear = [(min(edge_of(place, a, -w)(z) for z in (0, top)), max(edge_of(place, a, w)(z) for z in (0, top))) for a, w, _, _ in holes]
    if upright:                                                     # the columns go on through a hole, but for one close to its side
        clear = [(v, v) for q in wide for v in q]
    for i in range(n):
        v = i * math.tau / n
        if all((v - lo + (.05 if upright else .08)) % math.tau > hi - lo + (.10 if upright else .16) for lo, hi in clear):
            marks.append((v, lambda z, v=v: v, None))
    marks.sort(key=lambda q: q[0])
    n = len(marks)
    around = turns * tile / math.tau
    angle = lambda j, z: marks[j % n][0] + marks[j % n][1](z) - marks[j % n][1](0) + (math.tau if j >= n else 0)  # noqa: E731
    cut = [round(n * k / parts) for k in range(parts + 1)]
    jag = g.uniform(-.05, .05, (rows + 1, n))
    jag[0] = jag[-1] = 0
    if heights:                                                     # level where the picture begins again: a face across it would be moved on it
        step = textures.REGIONS[mat][4] / 2                      # and half way, where another picture may begin
        jag[[i for i, h in enumerate(heights) if abs(h / step - round(h / step)) < 1e-6]] = 0

    def hole_at(j, z):
        """The hole that column j has between the heights z, two rows of two corners."""
        if not upright:
            return holes[marks[j % n][2]] if marks[j % n][2] is not None else None
        v = angle(j % n, 0) / 2 + angle(j % n + 1, 0) / 2
        return next((h for h, (l, r) in zip(holes, wide) if (v - l) % math.tau < r - l and h[2] < max(z[1]) and h[3] > min(z[0])), None)
    for r in range(rows):
        first = int(g.integers(n))
        for k in range(parts):
            faces = []
            for i in range(cut[k], cut[k + 1]):
                j = (first + i) % n
                z = [[level(h) + jag[h][q % n] for q in (j, j + 1)] for h in (r, r + 1)]
                hole = hole_at(j, z)
                spans = [(z[0], z[1], False)]
                if hole and hole[2] < max(z[1]) and hole[3] > min(z[0]):
                    spans = [([*z[0]], [hole[2]] * 2, False), ([hole[3]] * 2, [*z[1]], True)]
                for lo, hi, above in spans:
                    if min(hi) - max(lo) < .03:
                        continue
                    where = [(angle(j, lo[0]), lo[0]), (angle(j + 1, lo[1]), lo[1]), (angle(j + 1, hi[1]), hi[1]), (angle(j, hi[0]), hi[0])]
                    out, no = [place(*w) for w in where], [across(place, *w) for w in where]
                    inn = [p - m * vec(1, 1, 0) * thick for p, m in zip(out, no)]
                    uv = np.array([(a * around, h) for a, h in where])
                    faces += halves(Face(out, uv, no, mat))
                    faces.append(Face(inn[::-1], uv[::-1], None, mat))
                    flat = np.array([(uv[0][0], 0), (uv[1][0], 0), (uv[1][0], thick), (uv[0][0], thick)])
                    faces.append(Face([out[3], out[2], inn[2], inn[3]], flat, None, mat))
                    if above:
                        faces.append(Face([inn[0], inn[1], out[1], out[0]], flat[::-1], None, mat))
                    ends = hole_at(j - 1, z) is not None and not hole, hole_at(j + 1, z) is not None and not hole
                    if i == cut[k] or ends[0]:
                        faces.append(Face([inn[0], out[0], out[3], inn[3]], [(0, lo[0]), (thick, lo[0]), (thick, hi[0]), (0, hi[0])], None, mat))
                    if i == cut[k + 1] - 1 or ends[1]:
                        faces.append(Face([out[1], inn[1], inn[2], out[2]], [(0, lo[1]), (thick, lo[1]), (thick, hi[1]), (0, hi[1])], None, mat))
            if faces:                                               # laid on from below: nothing hangs in the air when the work stops
                b.put(mat, faces, "wall", mix(*hours, (r + k / parts) / rows)).rise = level(r + 1) - level(r) - .02


def loop(b, mat, points, r, n=5, phase="trim", at=None):
    """Through points that go round an upright axis. r: a number or one for each point."""
    p = np.array([np.asarray(q, float) for q in points])
    m = len(p)
    r = np.broadcast_to(r, m)
    way = [unit(p[(i + 1) % m] - p[i - 1]) for i in range(m)]
    side = [unit(np.cross(w, UP)) for w in way]
    rows = [[(side[i] * math.cos(v) + np.cross(side[i], way[i]) * math.sin(v)) for v in np.arange(n + 1) * math.tau / n] for i in range(m)]
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))])
    wide, faces = math.tau * r.max(), []
    for i in range(m):
        k = (i + 1) % m
        for j in range(n):
            co = [p[i] + rows[i][j] * r[i], p[i] + rows[i][j + 1] * r[i], p[k] + rows[k][j + 1] * r[k], p[k] + rows[k][j] * r[k]]
            no, uv = [rows[i][j], rows[i][j + 1], rows[k][j + 1], rows[k][j]], [(wide * j / n, long[i]), (wide * (j + 1) / n, long[i]), (wide * (j + 1) / n, long[i + 1]), (wide * j / n, long[i + 1])]
            f = Face(co, uv, no, mat)
            faces.append(f if f.normal() @ no[0] > 0 else Face(f.co[::-1], f.uv[::-1], f.no[::-1], mat))
    return b.put(mat, faces, phase, at)


def ring(c, r, z, n=16, wave=0.0):
    return [vec(c[0] + math.cos(i * math.tau / n) * r, c[1] + math.sin(i * math.tau / n) * r, z + wave * math.sin(i * 2.4)) for i in range(n)]


def open_turned(b, *a, **k):
    p = b.turned(*a, **k)
    p.faces = [f for f in p.faces if len(f.co) <= 4]
    return p


def drop(b, mat, top, long, r, out, phase="ware", at=None):
    t = (0, .12, .45, .8, 1)
    path = [np.asarray(top, float) - UP * long * v + unit(out) * .10 * math.sin(v * math.pi) for v in t]
    return b.put(mat, tube(path, [r * .35, r * .75, r, r * .62, .012], 7, mat, cap="a", cap_mat=mat), phase, at)


def flat_stone(b, x, y, r, at=None, high=.17):
    g, n = rnd(x, y, r), 6
    a = g.uniform(0, 6) + (np.arange(n) + g.uniform(-.25, .25, n)) * math.tau / n
    q = r * g.uniform(.82, 1.12, n)
    foot = np.stack([x + np.cos(a) * q * 1.12, y + np.sin(a) * q * .84, np.full(n, -.05)], 1)
    top = np.stack([x + np.cos(a) * q, y + np.sin(a) * q * .75, np.full(n, high) + g.uniform(-.03, .03, n)], 1)
    faces = [polygon([foot[i], foot[(i + 1) % n], top[(i + 1) % n], top[i]]) for i in range(n)] + [polygon([top[i], top[(i + 1) % n], (*top.mean(0)[:2], high + .02)]) for i in range(n)]
    for f in faces:
        f.uv = f.uv + g.uniform(0, 3, 2)
        f.mat = "stone"
    return b.put("stone", faces, "base", at)


def cloth(b, start, end, wide, side, sway=.3, seed=0, at=None, n=10, m=4, loose=True):
    """Hangs from start to end in m folds, seen from both sides; side: the way its width lies (x, y). Torn along the edges and at its end;
    loose: threads at the torn end too, where they may seem to float."""
    g, t = rnd(*start, seed), np.linspace(0, 1, n + 1)
    start, end, side = np.asarray(start, float), np.asarray(end, float), unit(vec(*side, 0))
    deep, long = unit(np.cross(side, UP)), np.linalg.norm(end - start)
    grid = np.zeros((n + 1, m + 1, 3))
    for i, v in enumerate(t):
        c = start + (end - start) * v + vec(sway * math.sin(v * math.pi), .10 * math.sin(v * 7 + seed), 0)
        w = wide * (.30 + .70 * min(1, v * 2.6)) * g.uniform(.86, 1.06)
        for k in range(m + 1):
            s = k / m - .5
            torn = g.uniform(-.09, .05) * wide * (2 if k in (0, m) and i > 2 else .4) * math.copysign(1, s)
            fold = .13 * math.sin(k * 2.2 + v * 2.5 + seed) * (.5 + v)
            grid[i, k] = c + side * (s * w + torn) + deep * fold - UP * (g.uniform(-.30, .34) * wide if i == n else 0)
    way = np.zeros_like(grid)
    for i in range(n + 1):
        for k in range(m + 1):
            way[i, k] = unit(np.cross(grid[i, min(k + 1, m)] - grid[i, max(k - 1, 0)], grid[max(i - 1, 0), k] - grid[min(i + 1, n), k]))
    faces = []

    def two(co, uv, no):
        faces.extend((Face(co, uv, no, "cloth"), Face(co[::-1], uv[::-1], [-q for q in no[::-1]], "cloth")))
    u = lambda k: .05 + k / m * min(wide, 1.9)  # noqa: E731
    for i in range(n):
        for k in range(m):
            q = [(i + 1, k), (i + 1, k + 1), (i, k + 1), (i, k)]
            if i == n - 1 and (k + seed) % 3 == 1:                      # slit from below
                q = q[1:] if g.random() < .5 else [q[0], q[2], q[3]]
            for j in [(0, 1, 2), (0, 2, 3)][:len(q) - 2]:
                two([grid[q[e]] for e in j], [(u(q[e][1]), 9 - t[q[e][0]] * long) for e in j], [way[q[e]] for e in j])
        if 1 < i < n - (not loose):                                                       # threads along both edges
            for k, s in ((0, -1), (m, 1)):
                p, q = mix(grid[i, k], grid[i + 1, k], g.uniform(0, .4)), mix(grid[i, k], grid[i + 1, k], g.uniform(.6, 1))
                tip = mix(p, q, .8) + side * s * g.uniform(.05, .17) - UP * g.uniform(.08, .30)
                two([p, q, tip], [(u(k), 9 - t[i] * long), (u(k), 8.8 - t[i] * long), (u(k) - .1 * s, 8.7 - t[i] * long)], [way[i, k]] * 3)
    return b.put("cloth", faces, "ware", at)
