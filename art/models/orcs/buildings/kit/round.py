"""Round houses and bone knobs of the Orcs (T684): first used by the Battleyard. b: a kit.Building; c: (x, y) of the axis.

round_wall   courses of mud brick round an axis, wider at the foot, open inside
pierce       a real opening for a window through the courses, seen while the wall grows
straw_dome   a bee hive of straw in shaggy tiers with red ropes round it
knob         the knuckle of bone on a crossing of logs
log_end      a squared log that sticks out of a wall"""
import math

import numpy as np

from kit import UP, Face, frame, halves, rnd, tube, unit, vec

DAUB = 4.2      # up to this height the brick is smeared with pale clay; the picture above it is the same brick


def brick_at(z):
    return "daub" if z < DAUB - .01 else "brick"


def daubed(piece):
    """The faces of a masonry wall below DAUB take the smeared brick; the same picture, so nothing shows where they meet."""
    for f in piece.faces:
        if (f.mat or piece.mat) == "brick" and f.co[:, 2].max() <= DAUB + .01 and abs(f.normal()[2]) < .7:   # its top stays clean brick
            f.mat = "daub"


def round_wall(b, c, radius, z0, z1, high=.9, n=26, thick=.5, bump=.10, at=None, turns=5, gap=None, parts=6):
    """radius(z). at(z): hour of the course that begins at z. gap: (from, to, height), degrees: a doorway in the courses below that height."""
    c, g = np.asarray(c, float), rnd(*c, z0, z1)
    a = np.arange(n + 1) * math.tau / n
    if gap:                                                      # corners at both sides of the doorway
        g0, g1 = (math.radians(v % 360) for v in gap[:2])
        a = np.array(sorted([v for v in a if min(abs(v - g0), abs(v - g1)) > .10] + [g0, g1]))
        n = len(a) - 1
    marks = list(np.arange(z0, z1 - .3, high)) + [z1]
    way = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    ring = []
    for z in marks:
        out = bump * (np.sin(a * 5 + z * 2.1) * .5 + np.sin(a * 9 - z * 3.3) * .3 + g.uniform(-.35, .35, n + 1))
        out[-1] = out[0]
        ring.append(np.array((*c, z)) + way * (radius(z) + out)[:, None])
    u = a / math.tau * turns * 4.2                              # the picture closes round the house
    for k, z in enumerate(marks[:-1]):
        lo, hi, faces = ring[k], ring[k + 1], []
        ilo, ihi = (np.array((*c, h)) + way * (radius(h) - thick) for h in (z, marks[k + 1]))
        lean = (radius(z) - radius(marks[k + 1])) / (marks[k + 1] - z)
        mat = brick_at(marks[k + 1] - .02)
        for i in range(n):
            if gap and z < gap[2] - .01 and g0 - .01 < a[i] and a[i + 1] < g1 + .01:
                for j, flip in ((i, a[i] < g0 + .01), (i + 1, a[i + 1] > g1 - .01)):
                    if flip:                                     # the wall seen in the doorway
                        q = [lo[j], ilo[j], ihi[j], hi[j]][::1 if j == i else -1]
                        faces.append(Face(q, [(0, q[0][2]), (thick, q[1][2]), (thick, q[2][2]), (0, q[3][2])], None, "brick"))
                continue
            co = np.array([lo[i], lo[i + 1], hi[i + 1], hi[i]])
            uv = [(u[i], z), (u[i + 1], z), (u[i + 1], marks[k + 1]), (u[i], marks[k + 1])]
            flat = Face(co, uv).normal()
            no = [unit(way[j] + UP * lean + flat * .5) for j in (i, i + 1, i + 1, i)]
            faces += halves(Face(co, uv, no, mat))
            faces.append(Face([ilo[i + 1], ilo[i], ihi[i], ihi[i + 1]], np.array(uv)[[1, 0, 3, 2]], None, mat))
            faces[-1].tint = .45                                 # or an open doorway looks walled up
            faces.append(Face([hi[i], hi[i + 1], ihi[i + 1], ihi[i]], [(u[i], 0), (u[i + 1], 0), (u[i + 1], thick), (u[i], thick)], None, "brick"))
        if at is None:
            b.put("brick", faces, "wall")
            continue
        turn = [math.atan2(*(f.co.mean(0)[:2] - c)[::-1]) % math.tau for f in faces]
        for j in range(parts):                                   # laid in lengths, one after the other round the house
            mine = [f for f, t in zip(faces, turn) if min(parts - 1, int(t / math.tau * parts)) == j]
            if mine:
                b.put("brick", mine, "wall", at(z) + .0022 * j)


def behind(f, off=.004):
    """The other side of a thin face, a little behind it: in the same plane a render shows either of the two."""
    return Face((f.co - f.normal() * off)[::-1], f.uv[::-1], None, f.mat)


def pierce(b, pieces, p, out, wide, high, deep=1.6):
    """A real opening through the courses `pieces`: p the middle of its sill on the wall, out the way it looks. Each course gets its own part
    of the sides, sill and lintel, so that a wall half built shows a notch. Bricks of edge_bricks in the opening go."""
    p, o = np.asarray(p, float), unit(out)
    s, z0, z1, h = np.cross(UP, o), p[2], p[2] + high, wide / 2
    side, far = (lambda co: (co - p) @ s), (lambda co: (co - p) @ o)
    for piece in pieces:
        if not piece.faces:
            continue
        co = np.concatenate([f.co for f in piece.faces])
        x, d, z = side(co), far(co), co[:, 2]
        if d.min() > deep or d.max() < -deep or x.min() > h or x.max() < -h or z.min() > z1 or z.max() < z0:
            continue
        if np.ptp(z) < .5 and np.ptp(x) < 1.2:                   # a single brick on the edge
            if abs(x.mean()) < h + .3 and abs(d.mean()) < deep and z0 < z.mean() < z1 + .1:
                piece.faces = []
            continue
        kept, edge = [], []
        for f in piece.faces:
            if abs(far(f.co).mean()) > deep:
                kept.append(f)
                continue
            left, rest = [], f
            for value in (lambda c: side(c) - h, lambda c: -h - side(c), lambda c: z0 - c[:, 2], lambda c: c[:, 2] - z1):
                part = rest.cut(value(rest.co))
                if part is not None:
                    left.append(part)
                rest = rest.cut(-value(rest.co))
                if rest is None:
                    break
            if rest is None or np.linalg.norm(np.cross(rest.co - rest.co[0], np.roll(rest.co, -1, 0) - rest.co[0]).sum(0)) < 1e-4:
                kept.append(f)
                continue
            kept += left
            if abs(rest.normal()[2]) < .7:
                edge.append((rest.normal() @ o > 0, rest.co))
        piece.faces = kept
        for at, across, looks in ((lambda c: side(c) - h, lambda c: c[:, 2], -s), (lambda c: side(c) + h, lambda c: c[:, 2], s),
                                  (lambda c: c[:, 2] - z0, side, UP), (lambda c: c[:, 2] - z1, side, -UP)):
            line = []
            for front in (True, False):
                q = [c[np.abs(at(c)) < 1e-4] for e, c in edge if e == front]
                q = np.concatenate(q) if q else np.zeros((0, 3))
                q = q[np.argsort(across(q))] if len(q) else q
                line.append([c for i, c in enumerate(q) if i == 0 or np.linalg.norm(c - q[i - 1]) > .02])
            if min(map(len, line)) < 2:
                continue
            m = max(map(len, line))                              # strips from the outer edge to the inner one
            t = [across(np.array(l)) for l in line]
            stops = np.linspace(max(t[0][0], t[1][0]), min(t[0][-1], t[1][-1]), m)
            a, c = (np.stack([np.interp(stops, e, np.array(l)[:, j]) for j in range(3)], 1) for e, l in zip(t, line))
            for i in range(m - 1):
                f = Face([a[i], a[i + 1], c[i + 1], c[i]], [(0, stops[i]), (0, stops[i + 1]), (.5, stops[i + 1]), (.5, stops[i])], None, "brick")
                piece.faces.append(f if f.normal() @ looks > 0 else Face(f.co[::-1], f.uv[::-1], None, "brick"))
    b.pieces[:] = [q for q in b.pieces if q.faces]


def edge_bricks(b, path, z, at, thick=.5, seed=0):
    """Single bricks on the edge of a course, so that a wall left half built ends in steps; the next course hides them. path: (x, y) along
    the outer side, with the wall at its left hand."""
    path, g = np.asarray(path, float), rnd(*path[0], z, seed)
    for p, q in zip(path, path[1:]):
        long = np.linalg.norm(q - p)
        d = (q - p) / max(long, 1e-9)
        s = np.array((-d[1], d[0]))
        t = g.uniform(0, .7)
        while t < long - .3:
            if g.random() < .55:
                w = min(g.uniform(.5, .8), long - t - .05)
                m = p + d * (t + w / 2) + s * thick * .5
                a, c = np.array((*(m - d * w / 2), z + .13)), np.array((*(m + d * w / 2), z + .13))
                b.beam("brick", a, c, thick * .62, .27, across=(*s, 0), phase="wall", solid=False).at = at
            t += .75


def straw_dome(b, c, tiers, n=28, at=lambda t: .66 + .14 * t, ropes=True, seed=0, hug=False, mat="straw", tufts=True):
    """tiers: (height, radius) of the lower edge of each tier from the eave up, and of the crown at the end.
    hug: every tuft lies along the straw since T684, so it changes nothing.
    tufts: False leaves out the broad ones and the crown, for a roof that gets `thatch`."""
    c = np.asarray(c, float)
    z_, r_ = (np.array([t[i] for t in tiers], float) for i in (0, 1))
    a = np.arange(n + 1) * math.tau / n
    way = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    for k in range(len(tiers) - 1):
        g = rnd(*c, k, seed)
        z0, z1, r0, r1 = z_[k], z_[k + 1] + .18, r_[k] + .10, r_[k + 1] - .04
        def at_(t):                                              # bulges out like a hat
            return z0 + (z1 - z0) * t, r0 + (r1 - r0) * t + .16 * math.sin(math.pi * t)
        drop = g.uniform(0, .22, n + 1); drop[-1] = drop[0]
        out = g.uniform(-.05, .07, n + 1); out[-1] = out[0]
        rows = []
        for t in (0, .5, 1):
            z, r = at_(t)
            rows.append(np.array((*c, z)) + way * (r + out * (1 - t))[:, None] - UP * (drop * (1 - t))[:, None])
        long = math.hypot(z1 - z0, r1 - r0)
        slope = unit((z1 - z0, r0 - r1))
        no = way * slope[0] + UP * slope[1]
        v = (.04, min(1.45, .04 + long) / 2, min(1.42, .04 + long))
        faces = []
        for lo, hi, v0, v1 in zip(rows, rows[1:], v, v[1:]):
            for i in range(n):
                co, uv = [lo[i], lo[i + 1], hi[i + 1], hi[i]], [(a[i] * r0, v0), (a[i + 1] * r0, v0), (a[i + 1] * r0, v1), (a[i] * r0, v1)]
                faces += halves(Face(co, uv, [no[i], no[i + 1], no[i + 1], no[i]], mat))
        deep = .55 if k == 0 else .22
        inn = rows[0] - way * deep + UP * .16
        for i in range(n):                                       # the underside of the edge
            faces.append(Face([inn[i], inn[i + 1], rows[0][i + 1], rows[0][i]], [(a[i] * r0, .3), (a[i + 1] * r0, .3), (a[i + 1] * r0, .04), (a[i] * r0, .04)], None, mat))
        for lo, hi in ((inn, rows[1] - way * .08), (rows[1] - way * .08, rows[2])):     # its inner side, seen until the crown closes it
            for i in range(n):
                faces += halves(Face([lo[i + 1], lo[i], hi[i], hi[i + 1]], [(a[i + 1] * r0, .2), (a[i] * r0, .2), (a[i] * r0, .9), (a[i + 1] * r0, .9)], None, mat))
        def strand(base, h0, long_, wide, lift):                 # a tuft that hangs, seen from both sides
            x = base + g.uniform(-.5, .5) * math.tau / n
            w = wide / 2 / max(r0, .5)
            def spot(ang, t, off):
                z, r = at_(t)
                r += np.interp(ang % math.tau, a, out) * (1 - t)            # the straw below is not even: half sunk in it, a tuft is black
                return np.array((*c, z)) + vec(math.cos(ang), math.sin(ang), 0) * (r + off)
            p, q = spot(x - w, h0, .05), spot(x + w, h0, .05)
            low = h0 - long_ / long                                        # the tip follows the dome, which opens downwards; past the edge it hangs
            m = spot(x + g.uniform(-.6, .6) * w, max(low, 0), lift) + UP * min(low, 0) * long
            u = x * r0
            tri, on = [m, q, p], [(u, .16), (u + wide / 2, .16 + long_), (u - wide / 2, .16 + long_)]
            up_ = unit(vec(math.cos(x), math.sin(x), 0) * slope[0] + UP * slope[1])
            faces.append(Face(tri, on, [up_] * 3, mat))
            faces.append(behind(faces[-1]))
        for i in range(round(n * (1.5 if k == 0 else 1.2)) if tufts else 0):
            strand(i * math.tau / round(n * (1.5 if k == 0 else 1.2)), .03, g.uniform(.18, .52), g.uniform(.16, .5), g.uniform(.03, .16))
        for i in range(round(n * 1.9) if tufts else 0):
            strand(i * math.tau / round(n * 1.9), g.uniform(.22, .80), g.uniform(.28, .62), g.uniform(.16, .42), g.uniform(.12, .22))
        b.put(mat, faces, "roof", at(k / (len(tiers) - 1)))
        if ropes and k:                                          # wound round, a little askew, sagging between the tufts
            m, tilt = 22, g.uniform(0, math.tau)
            t = np.arange(m + 1) * math.tau / m
            z, r = at_(.13)
            path = np.array([(c[0] + math.cos(x) * (r + .09), c[1] + math.sin(x) * (r + .09), z + .06 * math.sin(x + tilt) + .025 * math.sin(x * 7)) for x in t])
            b.put("redrope", ring_tube(path, .085, 5, "redrope"), "roof", at((k + .6) / (len(tiers) - 1)))
    if not tufts:
        return
    g = rnd(*c, 99, seed)                                        # the crown: straw tied up round the root of the horn
    z, r = z_[-1], r_[-1]
    faces = []
    for i in range(14):
        x = i * math.tau / 14
        q = [vec(c[0] + math.cos(x + e) * r * s, c[1] + math.sin(x + e) * r * s, z + h) for e, s, h in ((-.3, 1.05, -.05), (.3, 1.05, -.05), (g.uniform(-.15, .15), g.uniform(.75, 1.2), g.uniform(.3, .6)))]
        on = [(x * 3, .3), (x * 3 + .3, .3), (x * 3 + .15, .9)]
        f = Face(q, on, None, mat)
        faces += [f, behind(f)]
    b.put(mat, faces, "roof", at(1.0))


def thatch(b, place, slope, count, edge, at, tint=lambda a, t: 1.0, mat="thatch", seed=0, layers=5):
    """Thin loose bundles of straw all over a roof, after those of the Hovel (T689): place(a, t) a point of it, a the angle round it, t from 0 at the
    eave to 1 at the crown; slope: metres from one to the other; edge: how many fray the eave. Laid layer by layer from below, at(share)."""
    g, laid = rnd(slope, count, seed), [[] for _ in range(layers)]

    def tuft(a, t, long, wide, lift, bright):
        e = 1e-2
        root, side = place(a, t), unit(place(a + e, t) - place(a - e, t))
        no = unit(np.cross(side, place(a, min(1, t + e)) - place(a, min(1, t + e) - 2 * e)))
        no = no if no[2] > 0 else -no
        low = t - long / slope                                   # its tip follows the roof; past the edge it hangs
        tip = place(a, max(low, 0)) + UP * min(low, 0) * slope * .9 + no * (.03 + lift) + side * g.uniform(-.6, .6) * wide
        m, u, w, h = root * .62 + tip * .38 + no * .05, g.uniform(0, 6), wide / 2, min(long, 1.1)
        for q, uv in (([tip, m + side * w, m - side * w], [(u, 0), (u + w, h * .62), (u - w, h * .62)]),
                      ([root, m - side * w, m + side * w], [(u, h), (u - w, h * .62), (u + w, h * .62)])):      # pointed at both ends: a square end reads as a shingle
            f = Face(q, uv, [no] * 3, mat, bright)
            if f.normal() @ no < 0:
                f = Face(q[::-1], f.uv[::-1], [no] * 3, mat, bright)
            into = laid[min(layers - 1, int(t * layers))]
            into.append(f)
            if low < 0:                                          # seen from both sides only where it hangs
                into.append(behind(f))
                into[-1].tint = bright * .7
    steps = np.linspace(0, 1, 21)
    size = np.array([np.linalg.norm(place(0, t) - place(math.pi, t)) for t in steps])
    for _ in range(count):                                       # as many for each piece of roof: fewer where it gets narrow
        a, t = g.uniform(0, math.tau), min(max(g.choice(steps, p=size / size.sum()) + g.uniform(-.025, .025), .03), 1)
        tuft(a, t, g.uniform(.45, .95), g.uniform(.08, .19), g.uniform(0, .06), tint(a, t) * g.choice([.72, .88, 1.0, 1.12]))
    for i in range(edge):
        a = (i + g.uniform(-.4, .4)) * math.tau / edge
        tuft(a, g.uniform(.01, .06), g.uniform(.38, .75), g.uniform(.12, .26), 0, tint(a, 0) * g.choice([.85, 1.0, 1.12]))
    for k, faces in enumerate(laid):
        b.put(mat, faces, "roof", at((k + .5) / layers))


def ring_tube(path, r, n, mat):
    """A closed rope along path (first = last)."""
    d = np.roll(path[:-1], -1, 0) - np.roll(path[:-1], 1, 0)
    d = np.vstack([d, d[:1]])
    ang, rings, normals = np.arange(n + 1) * math.tau / n, [], []
    for p, e in zip(path, d):
        e = unit(e)
        x = unit(np.cross(e, UP))
        y = np.cross(x, e)
        o = np.cos(ang)[:, None] * x + np.sin(ang)[:, None] * y
        rings.append(p + o * r); normals.append(o)
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    faces = []
    for i in range(len(path) - 1):
        for j in range(n):
            s = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            co = np.array([rings[p][q] for p, q in s])
            no = np.array([normals[p][q] for p, q in s])
            uv = np.array([(long[p] * .72, q * .24 / n) for p, q in s])     # the turns of the picture run along the rope: twice round it
            if Face(co, uv).normal() @ no.mean(0) < 0:
                co, no, uv = co[::-1], no[::-1], uv[::-1]
            faces.append(Face(co, uv, no, mat))
    return faces


def knob(b, p, d, size=.34, at=None):
    """The head of a bone: a dome with the two cheeks of its joint along d."""
    p, d, g = np.asarray(p, float), unit(d), rnd(*p)
    s = np.cross(UP, d)
    size = size * g.uniform(.9, 1.12)
    faces = []
    for e in (-1, 1):
        m = p + s * e * size * .27
        prof = ((0, .62), (.45, .90), (.95, .70), (1.3, .02))
        path = np.array([m + UP * h * size for h, _ in prof])
        faces += tube(path, np.array([r * size for _, r in prof]), 7, "bone", start=g.uniform(0, 1))
    return b.put("bone", faces, "top", at)


def log_end(b, p, out, long=.9, size=.5, sink=.5, mat="pole", at=None, phase="trim"):
    """A squared log out of a wall at p; its cut end shows the rings."""
    p, o, g = np.asarray(p, float), unit(out), rnd(*p)
    s = unit(np.cross(UP, o)) + UP * g.uniform(-.10, .10)
    s = unit(s)
    u = np.cross(o, s)
    ring = np.array([s * i + u * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * size / 2
    a, z = p - o * sink, p + o * long
    faces = []
    for i in range(4):
        q = [a + ring[i], a + ring[(i + 1) % 4], z + ring[(i + 1) % 4] * .94, z + ring[i] * .94]
        f = Face(q, [(0, 0), (size, 0), (size, long + sink), (0, long + sink)], None, mat)
        if f.normal() @ (ring[i] + ring[(i + 1) % 4]) < 0:
            f = Face(q[::-1], f.uv[::-1], None, mat)
        faces.append(f)
    q = z + ring * .94
    f = Face(q, [(.12, .12), (.88, .12), (.88, .88), (.12, .88)], None, "logend")
    faces.append(f if f.normal() @ o > 0 else Face(q[::-1], f.uv[::-1], None, "logend"))
    return b.put(mat, faces, phase, at)


def turned_about(b, degrees, to=(0, 0)):
    """The whole design turned round the middle of its plot, against the clock from above: walls, scaffold and simple shapes. `to` then
    moves it in metres, to stand in the middle of its plot (test Buildings.Works)."""
    a = math.radians(degrees)
    m = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)))
    for f in {id(f): f for p in b.pieces for f in p.faces}.values():
        f.co = f.co @ m.T + (*to, 0)
        if f.no is not None:
            f.no = f.no @ m.T
    flat = lambda x, y: tuple((m @ (x, y, 0))[:2] + to)  # noqa: E731
    b.scaffolds = [(*flat(x0, y0), *flat(x1, y1), *rest) for x0, y0, x1, y1, *rest in b.scaffolds]
    b.hulls = [[tuple(m @ np.array(q) + (*to, 0)) for q in h] for h in b.hulls]
    b.turn = degrees
    return b
