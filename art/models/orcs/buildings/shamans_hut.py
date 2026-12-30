"""The Shaman's Hut (BASM), T688. Metres of the model, twice those of the match: 14 x 10 m, 12 m high with its horn.

After the approved sheet (`content/art/orcs/shamans-hut/concept/character`): seen from the front the round hut stands at the left, the vat
behind it at the right, the kettle on its stand at the far right, the crank beyond it. Front is -Y."""
import math

import numpy as np

from kit import UP, Building, Face, halves, polygon, rnd, tube, unit, vec

HUT = (-2.55, .25)
WALL = 4.45                                    # top of its wall
VAT, VAT_R, VAT_TOP = (1.95, 3.0), 2.05, 4.15
KETTLE = (5.05, 2.55)
ROWS = 7


def mix(a, b, t):
    return a + (b - a) * t


def hut(a, z, out=0.0):
    """A place on the wall of the hut: a, the way it looks (0: to the front, a quarter turn: to the right of who looks at it), z its height."""
    t = min(max(z / WALL, 0), 1.1)
    hx, hy = mix(4.2, 2.72, t ** .8), mix(3.6, 2.6, t ** .8)
    c, s = math.sin(a), -math.cos(a)
    n = 2.0 + 1.0 * (1 - t)                    # nearly square at the foot, round under the roof
    r = (abs(c / hx) ** n + abs(s / hy) ** n) ** (-1 / n)
    bump = .09 * math.sin(a * 5 + z * 1.3) * math.cos(z * 1.9 - a * 2) + .06 * math.sin(a * 11 + z * 3.1)
    return vec(HUT[0] + c * (r + bump + out), HUT[1] + s * (r + bump + out), z)


def vat(a, z, out=0.0):
    r = VAT_R + .10 * (1 - z / VAT_TOP) + .035 * math.sin(a * 6 + z * 2.3) + out
    return vec(VAT[0] + math.sin(a) * r, VAT[1] - math.cos(a) * r, z)


def across(place, a, z):
    """The way out of a wall at a place of it."""
    e = 1e-3
    return unit(np.cross(place(a + e, z) - place(a - e, z), place(a, z + e) - place(a, z - e)))


def round_wall(b, place, top, rows, n, hours, thick=.42, parts=5, mat="brick", seed=0):
    """A wall in rows and each row in parts, that come one after the other round it, so a wall half up ends in steps of brick."""
    g = rnd(top, n, seed)
    cut = [0] + [round(n * (k + 1) / parts) for k in range(parts)]
    jag = g.uniform(-.05, .05, (rows + 1, n))
    jag[0] = jag[-1] = 0
    for r in range(rows):
        first = int(g.integers(n))
        for k in range(parts):
            faces = []
            for i in range(cut[k], cut[k + 1]):
                q = [(first + i) % n, (first + i + 1) % n]
                a = [math.tau * v / n for v in ((first + i), (first + i + 1))]
                z = [[top * h / rows + jag[h][j] for j in q] for h in (r, r + 1)]
                out = [place(a[0], z[0][0]), place(a[1], z[0][1]), place(a[1], z[1][1]), place(a[0], z[1][0])]
                no = [across(place, a[0], z[0][0]), across(place, a[1], z[0][1]), across(place, a[1], z[1][1]), across(place, a[0], z[1][0])]
                inn = [p - m * vec(1, 1, 0) * thick for p, m in zip(out, no)]
                around = 3.3 if place is hut else VAT_R
                uv = np.array([(a[0] * around, z[0][0]), (a[1] * around, z[0][1]), (a[1] * around, z[1][1]), (a[0] * around, z[1][0])])
                faces += halves(Face(out, uv, no, mat))
                faces.append(Face(inn[::-1], uv[::-1], None, mat))
                flat = np.array([(a[0] * around, 0), (a[1] * around, 0), (a[1] * around, thick), (a[0] * around, thick)])
                faces.append(Face([out[3], out[2], inn[2], inn[3]], flat, None, mat))
                if i == cut[k]:
                    faces.append(Face([inn[0], out[0], out[3], inn[3]], [(0, z[0][0]), (thick, z[0][0]), (thick, z[1][0]), (0, z[1][0])], None, mat))
                if i == cut[k + 1] - 1:
                    faces.append(Face([out[1], inn[1], inn[2], out[2]], [(0, z[0][1]), (thick, z[0][1]), (thick, z[1][1]), (0, z[1][1])], None, mat))
            t = (r + k / parts) / rows
            b.put(mat, faces, "wall", mix(*hours, t)).rise = top / rows - .02     # laid on from below: nothing hangs in the air when the work stops


def loop(b, mat, points, r, n=5, phase="trim", at=None):
    """A closed ring of rope or clay through points that go round an upright axis. r: a number or one for each point."""
    p = np.array([np.asarray(q, float) for q in points])
    m, c = len(p), p.mean(0)
    r = np.broadcast_to(r, m)
    way = [unit(p[(i + 1) % m] - p[i - 1]) for i in range(m)]
    side = [unit(np.cross(w, UP)) for w in way]
    rows = [[(side[i] * math.cos(v) + np.cross(side[i], way[i]) * math.sin(v)) for v in np.arange(n + 1) * math.tau / n] for i in range(m)]
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))])
    wide, faces = math.tau * r.max(), []
    for i in range(m):
        k = (i + 1) % m
        for j in range(n):
            f = [p[i] + rows[i][j] * r[i], p[i] + rows[i][j + 1] * r[i], p[k] + rows[k][j + 1] * r[k], p[k] + rows[k][j] * r[k]]
            no, uv = [rows[i][j], rows[i][j + 1], rows[k][j + 1], rows[k][j]], [(wide * j / n, long[i]), (wide * (j + 1) / n, long[i]), (wide * (j + 1) / n, long[i + 1]), (wide * j / n, long[i + 1])]
            f = Face(f, uv, no, mat)
            faces.append(f if f.normal() @ no[0] > 0 else Face(f.co[::-1], f.uv[::-1], f.no[::-1], mat))
    return b.put(mat, faces, phase, at)


def thatch(b, r, z0, z1, rows=5, n=36):
    """The straw: rings one over the other, each with a torn lower edge of loose strands."""
    x, y = HUT
    wide = lambda t: r * (1 - t) ** .72  # noqa: E731
    ang = np.arange(n + 1) * math.tau / n
    round_ = np.stack([np.cos(ang), np.sin(ang)], 1)
    for k in range(rows):
        g, t0, t1 = rnd(r, z0, k), k / rows, (k + 1) / rows
        out, fall = wide(t0) + .17 + g.uniform(-.05, .05, n + 1), g.uniform(.02, .24, n + 1)
        out[-1], fall[-1] = out[0], fall[0]
        lo = np.column_stack([round_ * out[:, None] + (x, y), z0 + (z1 - z0) * t0 - fall])
        hi = np.column_stack([round_ * max(wide(t1), .16) + (x, y), np.full(n + 1, z0 + (z1 - z0) * t1 + .05)])
        inn = np.column_stack([round_ * (out[:, None] - .34) + (x, y), z0 + (z1 - z0) * t0 - fall + .10])
        u, faces = ang / math.tau * 18, []
        slope = unit((z1 - z0, 0, wide(t0) - wide(t1)))
        for i in range(n):
            no = [np.array((*(round_[j] * slope[0]), slope[2])) for j in (i, i + 1, i + 1, i)]
            v = .3 + k * .9
            faces += halves(Face([lo[i], lo[i + 1], hi[i + 1], hi[i]], [(u[i], v), (u[i + 1], v), (u[i + 1], v + 1.25), (u[i], v + 1.25)], no, "straw"))
            faces.append(Face([inn[i], inn[i + 1], lo[i + 1], lo[i]], [(u[i], 0), (u[i + 1], 0), (u[i + 1], .2), (u[i], .2)], None, "straw"))
            for q in range(3 if k == 0 else 2):                         # strands that hang out of the ring
                s0 = g.uniform(0, .6)
                a, c = mix(lo[i], lo[i + 1], s0) + UP * .03, mix(lo[i], lo[i + 1], s0 + g.uniform(.18, .4)) + UP * .03
                o = np.array((*round_[i], 0))
                tip = (a + c) / 2 + o * g.uniform(.02, .16) - UP * g.uniform(.12, .42) + unit(c - a) * g.uniform(-.12, .12)
                w = [(u[i] + .1, v), (u[i] + .25, v), (u[i] + .17, v - .28)]
                faces += [Face([tip, c, a], w[::-1], [no[0]] * 3, "straw"), Face([a, c, tip], w, None, "straw")]
        b.put("straw", faces, "roof", .67 + .145 * t0)


def open_turned(b, *a, **k):
    """Turned, without the flat lids at its ends."""
    p = b.turned(*a, **k)
    p.faces = [f for f in p.faces if len(f.co) <= 4]
    return p


def ring(c, r, z, n=16, wave=0.0, turn=0.0):
    return [vec(c[0] + math.cos(turn + i * math.tau / n) * r, c[1] + math.sin(turn + i * math.tau / n) * r, z + wave * math.sin(i * 2.4)) for i in range(n)]


def drop(b, mat, top, long, r, out, phase="ware", at=None):
    """A tusk that hangs from the band of the vat: thick in the middle, a point below."""
    t = (0, .12, .45, .8, 1)
    path = [np.asarray(top, float) - UP * long * v + unit(out) * .10 * math.sin(v * math.pi) for v in t]
    return b.put(mat, tube(path, [r * .35, r * .75, r, r * .62, .012], 7, mat, cap="a", cap_mat=mat), phase, at)


def flat_stone(b, x, y, r, at):
    """A slab of the path."""
    g = rnd(x, y, r)
    n = 6
    a = g.uniform(0, 6) + (np.arange(n) + g.uniform(-.25, .25, n)) * math.tau / n
    q = r * g.uniform(.82, 1.12, n)
    foot = np.stack([x + np.cos(a) * q * 1.12, y + np.sin(a) * q * .84, np.full(n, -.05)], 1)
    top = np.stack([x + np.cos(a) * q, y + np.sin(a) * q * .75, np.full(n, .17) + g.uniform(-.03, .03, n)], 1)
    faces = [polygon([foot[i], foot[(i + 1) % n], top[(i + 1) % n], top[i]]) for i in range(n)] + [polygon([top[i], top[(i + 1) % n], (*top.mean(0)[:2], .19)]) for i in range(n)]
    for f in faces:
        f.uv = f.uv + g.uniform(0, 3, 2)
        f.mat = "stone"
    b.put("stone", faces, "base", at)


def strip(b, start, end, wide, sway, seed, at, side):
    """A torn length of cloth that hangs from start to end, seen from both sides."""
    g = rnd(*start, seed)
    n = 9
    t = np.linspace(0, 1, n + 1)
    start, end = np.asarray(start, float), np.asarray(end, float)
    side = unit(vec(*side, 0))
    mid = [start + (end - start) * v + vec(sway * math.sin(v * math.pi), .10 * math.sin(v * 7 + seed), 0) for v in t]
    w = wide * (.35 + .65 * np.minimum(1, t * 3)) * g.uniform(.80, 1.1, n + 1)
    w[-1] = wide * .12
    l, r = [m - side * v * .5 for m, v in zip(mid, w)], [m + side * v * .5 for m, v in zip(mid, w)]
    faces = []
    long = 1.7                                                          # the whole length on one piece of the material: no seam in the cloth

    def two(co, uv):
        for j in [(0, 1, 2), (0, 2, 3)][:len(co) - 2]:
            c, w = [co[k] for k in j], [uv[k] for k in j]
            faces.extend((Face(c, w, None, "blue"), Face(c[::-1], w[::-1], None, "blue")))
    for i in range(n):
        v0, v1 = t[i] * long, t[i + 1] * long
        fold = [mid[k] + unit(np.cross(side, UP)) * .13 for k in (i, i + 1)]
        two([l[i + 1], fold[1], fold[0], l[i]], [(0, v1), (.15, v1), (.15, v0), (0, v0)])
        two([fold[1], r[i + 1], r[i], fold[0]], [(.15, v1), (.3, v1), (.3, v0), (.15, v0)])
        if i > 3 and i % 2:                                                       # threads at its torn edges
            for edge, way in ((l, -1), (r, 1)):
                p, q = edge[i], edge[i + 1]
                tip = mix(p, q, .75) + side * way * g.uniform(.04, .16) - UP * g.uniform(.05, .28)
                two([p, q, tip] if way < 0 else [q, p, tip], [(0, v0), (0, v1), (.15, v1)])
    b.put("blue", faces, "ware", at)


def the_hut(b):
    x, y = HUT
    foot = [hut(math.tau * i / 26, 0, .22 + .10 * math.sin(i * 2.7))[:2] for i in range(26)]
    b.heap(foot, .34, .42, rough=.05, hours=(.04, .08))                 # trodden earth, the wall stands in it
    posts = []
    for i in range(6):                                                  # posts inside, they carry the rafters during the work
        p = hut(math.tau * (i + .5) / 6, 2.0) * vec(1, 1, 0) - vec(x, y, 0)
        p = p * (2.08 / np.linalg.norm(p)) + vec(x, y, 0)
        posts.append(p)
        b.log(p, p + UP * (WALL + .15), .17, 0, ((WALL - .3, 3),), "frame", at=.09 + .015 * i, n=6)
    for i in range(6):                                                  # a ring of poles on the posts, the rafters lie on it
        p, q = posts[i], posts[(i + 1) % 6]
        b.log(p + UP * (WALL + .26) - unit(q - p) * .25, q + UP * (WALL + .26) + unit(q - p) * .25, .12, 0, ((.25, 3),), "frame", at=.44 + .005 * i, n=5, mat="pole")
    round_wall(b, hut, WALL, ROWS, 30, (.14, .66))
    n = 11
    for i in range(n):                                                  # the ends of the beams, out under the straw
        a = math.tau * (i + .32) / n
        o = unit(vec(math.sin(a), -math.cos(a), 0))
        g = rnd(i, 3)
        p = vec(x, y, WALL + .02 + g.uniform(-.05, .05))
        far = np.linalg.norm(hut(a, WALL)[:2] - np.array(HUT))
        b.log(p + o * (far - 1.1), p + o * (far + g.uniform(1.42, 1.66)) - UP * .10, .29, phase="wall", at=.665 + .004 * i, n=8, thin=1.0)
        q = vec(x, y, 7.2) + o * .55
        b.put("pole", tube([p + o * 2.45 + UP * .10, q], [.11, .09], 5, "pole", 2.9), "frame", .47 + .006 * i)
    loop(b, "rope", ring(HUT, .60, 7.16, 10, .04), .13, 5, "frame", .538)
    top, r = 7.75, 3.55
    thatch(b, r, WALL + .02, top)
    bulge = lambda z: r * max(0, 1 - (z - WALL - .02) / (top - WALL - .02)) ** .72  # noqa: E731
    for k, z in enumerate((5.02, 5.78, 6.46)):                          # thin brown ropes round the straw
        path = [vec(x, y, 0) + vec(math.cos(a) * (bulge(z + d) + .20), math.sin(a) * (bulge(z + d) + .20), z + d) for i in range(20) for a in [i * math.tau / 20] for d in [.07 * math.sin(a * 2 + k * 1.7)]]
        loop(b, "rope", path, .062, 5, "trim", .835 + .006 * k)
    # the great horn, out of the top of the straw
    a, tip, bend = vec(x + .28, y, 6.7), vec(x - 1.55, y - .15, 12.0), vec(.52, 0, .2)
    at = lambda t: a * (1 - t) ** 2 + ((a + tip) / 2 + bend * 2) * 2 * t * (1 - t) + tip * t ** 2  # noqa: E731
    thick = lambda t: .84 * (1 - .74 * t) * (1 + .025 * math.cos(t * 14)) * math.sqrt(max(1e-4, 1 - max(0, (t - .95) / .05) ** 2))  # noqa: E731
    t = np.array((0, .1, .2, .3, .4, .5, .6, .7, .78, .86, .92, .955, .985, 1))
    faces = tube([at(v) for v in t], [thick(v) for v in t], 12, "horn")
    long = max(f.uv[:, 1].max() for f in faces)
    for f in faces:                                                     # the drawing goes round it twice, mirrored; a clean root, it has been washed by rain
        u = f.uv[:, 0] / (math.tau * .861) * 2
        f.uv = np.stack([np.clip(1 - np.abs(1 - u), 0, 1), np.clip(.16 + .80 * f.uv[:, 1] / long, 0, 1)], 1)
    b.put("horn", faces, "top", .86)
    for r_, z in ((.98, 7.12), (.93, 7.26)):
        loop(b, "rope", ring((x + .22, y), r_, z, 14, .03), .11, 5, "top", .885)
    d = unit(at(.86) - at(.80))
    faces = b.rope(at(.80), d, thick(.80), 3, .13, 9)
    b.put("rope", faces, "ware", .90)
    cloth = tube([at(.835), at(.85), at(.875), at(.89)], [thick(.835) * .98, thick(.835) + .07, thick(.88) + .07, thick(.89) * .98], 9, "blue")
    b.put("blue", cloth, "ware", .905)
    knot = at(.85) + vec(-.30, -.12, -.02)
    strip(b, knot, knot + vec(-1.25, -.15, -4.5), .85, .32, 1, .92, (.55, -.83))
    strip(b, knot + vec(.05, .10, 0), knot + vec(-.42, .30, -3.7), .66, .26, 2, .93, (.95, .35))
    # worn blue paint on the horn: patches that lie on it
    g, m = rnd(5, 5), 16
    lo, hi = .615 + g.uniform(-.035, .045, m + 1), .765 + g.uniform(-.05, .02, m + 1)
    first = unit(np.cross(d, UP))
    def on(t, q):
        e = unit(at(t + .01) - at(t - .01))
        s = unit(first - e * (first @ e))
        o = math.cos(q) * s + math.sin(q) * np.cross(e, s)
        return at(t) + o * (thick(t) + .020), o
    for i in range(m):
        if i in (4, 11, 12):                                            # worn off there
            continue
        q = [i * math.tau / m, (i + 1) * math.tau / m]
        for lo0, lo1, hi0, hi1 in ([(lo[i], lo[i + 1], hi[i], hi[i + 1])] if i % 3 else [(lo[i], lo[i + 1], .66, .675), (.70, .69, hi[i], hi[i + 1])]):
            c = [on(lo0, q[0]), on(lo1, q[1]), on(mix(lo1, hi1, .5), q[1]), on(hi1, q[1]), on(hi0, q[0]), on(mix(lo0, hi0, .5), q[0])]
            for j in ((0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)):
                f = Face([c[k][0] for k in j], [(q[k in (1, 2, 3)] * .3, (lo0, lo1, (lo1 + hi1) / 2, hi1, hi0, (lo0 + hi0) / 2)[k] * 4) for k in j], [c[k][1] for k in j], "blue")
                b.put("blue", [f if f.normal() @ c[0][1] > 0 else Face(f.co[::-1], f.uv[::-1], f.no[::-1], "blue")], "ware", .91)


def front(b):
    """Door, path, horns."""
    x, y = HUT
    wide, high = 3.0, 3.25
    lean = lambda s, z, o=0.0: np.array((x + s, min(hut(0, z)[1], hut(.25, z)[1]) - .10 - o, z))  # noqa: E731
    hole = [lean(-wide / 2, .15), lean(wide / 2, .15), lean(wide / 2, high * .72), lean(wide * .36, high), lean(-wide * .36, high), lean(-wide / 2, high * .72)]
    b.put("void", [Face([hole[0], hole[i], hole[i + 1]], np.full((3, 2), .5), None, "void") for i in range(1, 5)], "trim", .68)
    g = rnd(8, 1)
    n = 7
    for i in range(n):                                                  # crooked raw planks
        s = (i + .5) / n * wide - wide / 2
        up = high - .10 - max(0, abs(s) - wide * .34) * 1.6 + g.uniform(-.10, .06)
        b.beam("plank", lean(s, .16, .10 + g.uniform(0, .03)), lean(s + g.uniform(-.03, .03), up, .10 + g.uniform(0, .03)), wide / n - .05, .10, across=(1, 0, 0), phase="trim").at = .70 + .004 * i
    clay = [(-wide / 2 - .22, 0), (-wide / 2 - .25, 1.2), (-wide / 2 - .16, high * .72), (-wide * .38, high + .15), (0, high + .30), (wide * .38, high + .15), (wide / 2 + .16, high * .72), (wide / 2 + .25, 1.2), (wide / 2 + .22, 0)]
    b.put("brick", tube([lean(s, z, -.04) for s, z in clay], [.36, .33, .34, .38, .40, .38, .34, .33, .36], 8, "brick"), "trim", .69)
    for k, z in enumerate((1.05, 2.35)):                                # two bars of bone, tied at the ends
        a, c = lean(-wide / 2 - .16, z, .30), lean(wide / 2 + .16, z - .08, .30)
        b.put("bone", tube([a, mix(a, c, .12), mix(a, c, .5) + UP * .04, mix(a, c, .88), c], [.17, .10, .115, .10, .18], 6, "bone", cap="ab", cap_mat="bone") +
              b.rope(mix(a, c, .10), c - a, .11, 3, .09, 6) + b.rope(mix(a, c, .90), c - a, .11, 3, .09, 6), "ware", .90 + .006 * k)
    p = lean(.95, 2.22, .42)                                            # a charm of small bones on the upper bar
    b.put("bone", tube([p, p - UP * .16, p - UP * .30], [.05, .13, .06], 6, "bone", cap="ab", cap_mat="bone") + tube([p - UP * .36, p - UP * .52, p - UP * .66], [.04, .10, .02], 6, "bone"), "ware", .92)
    for i, (px, py, r) in enumerate(((-3.55, -4.05, .50), (-2.55, -3.95, .60), (-1.55, -4.0, .52), (-3.75, -4.75, .52), (-2.85, -4.80, .46), (-2.0, -4.68, .48), (-1.2, -4.72, .55),
                                     (-3.0, -5.42, .52), (-1.95, -5.45, .60), (-4.0, -5.62, .50), (-.98, -5.52, .50), (-2.5, -6.05, .46), (-1.35, -6.12, .60))):
        flat_stone(b, px, py, r, .02 + .004 * i)
    b.horn((-4.75, -4.35, -.15), (-4.12, -4.02, 3.35), .56, (-.14, -.10, 0), 9, 6, "ware", .935, .12)
    b.horn((-.30, -4.45, -.15), (-.58, -4.05, 3.15), .54, (.16, -.10, 0), 9, 6, "ware", .945, .12)
    b.horn((.10, -2.45, .50), (3.55, -4.95, .10), .58, (.25, .12, .38), 9, 7, "ware", .955, .10)      # lies with its root at the wall
    b.horn((-5.85, -1.25, 1.15), (-7.45, -2.15, .12), .46, (-.25, -.10, .28), 9, 6, "ware", .965)  # grows out of the wall


def window(b, a, z, wide, high, at):
    """A square hole behind plates and bars of iron, on the wall of the hut."""
    o = across(hut, a, z)
    p = hut(a, z) + o * .10
    s = unit(np.cross(UP, o))
    u = np.cross(o, s)
    q = lambda i, j, k=0.0: p + s * i * wide / 2 + u * j * high / 2 + o * k  # noqa: E731
    b.put("void", [Face([q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)], [(0, 0), (.9, 0), (.9, .9), (0, .9)], None, "void")], "trim", at)
    for i, j, k, l in ((-1.3, 1.08, 1.3, 1.04), (-1.25, -1.05, 1.25, -1.08)):
        b.beam("iron", q(i, j), q(k, l), .24, .34, across=u, phase="trim").at = at
    for i, w in ((-1.22, .40), (1.22, .40)):
        b.beam("iron", q(i, -1.15, .10), q(i, 1.12, .10), w, .16, across=s, phase="trim").at = at + .004
    for i, w, t in ((-.50, .13, .03), (.02, .30, -.03), (.55, .13, .02)):
        b.beam("iron", q(i, -1.05, .06), q(i + t, 1.05, .08), w, .08, across=s, phase="trim").at = at + .006


def fire(b, a, z, at):
    """The barred hole at the foot of the vat, with embers behind."""
    o = across(vat, a, z)
    p = vat(a, z) + o * .06
    s = unit(np.cross(UP, o))
    q = lambda i, j, k=0.0: p + s * i * .42 + UP * j * .42 + o * k  # noqa: E731
    b.put("ember", [Face([q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)], [(0, 0), (.9, 0), (.9, .9), (0, .9)], None, "ember")], "ware", at)
    for i, j, k, l in ((-1.25, 1.05, 1.25, 1.05), (-1.25, -1.05, 1.25, -1.05), (-1.08, -1.2, -1.08, 1.2), (1.08, -1.2, 1.08, 1.2)):
        b.beam("iron", q(i, j, .02), q(k, l, .02), .16, .20, phase="trim").at = .72
    for i in (-.5, 0, .5):
        b.beam("iron", q(i, -1, .07), q(i, 1, .07), .08, .06, phase="trim").at = .725


def the_vat(b):
    x, y = VAT
    foot = [vat(math.tau * i / 16, 0, .16 + .08 * math.sin(i * 2.1))[:2] for i in range(16)]
    b.heap(foot, .26, .3, rough=.04, hours=(.05, .10))
    round_wall(b, vat, 3.75, 5, 24, (.20, .66), .34, 4, seed=1)
    band = open_turned(b, "iron", (x, y, 0), [(2.98, VAT_R + .02), (3.02, VAT_R + .17), (3.12, VAT_R + .13), (3.62, VAT_R + .15), (3.72, VAT_R + .20), (3.78, VAT_R + .02)], 24, "trim", solid=False)
    band.at = .70
    # the rim: worn clay between, inside it falls to the brew
    path = ring(VAT, VAT_R - .06, 3.95, 24, .03)
    loop(b, "brick", path, .30, 8, "trim", .72)
    for i in range(9):                                                  # iron clamps over the rim
        a = math.tau * (i + .4) / 9
        o = vec(math.cos(a), math.sin(a), 0)
        c = vec(x, y, 3.95) + o * (VAT_R - .06)
        s = np.cross(UP, o)
        arc = [c + o * .34 * math.cos(v) + UP * .34 * math.sin(v) for v in np.linspace(-.5, math.pi + .3, 6)]
        w = .16
        faces = [Face([arc[k] + s * w, arc[k] - s * w, arc[k + 1] - s * w, arc[k + 1] + s * w][::-1], [(0, k * .2), (.3, k * .2), (.3, k * .2 + .2), (0, k * .2 + .2)][::-1], None, "iron") for k in range(5)]
        for f in faces:
            if f.normal() @ (f.co.mean(0) - c) < 0:
                f.co, f.uv = f.co[::-1], f.uv[::-1]
        b.put("iron", faces, "trim", .73)
    for i in range(14):                                                 # rivets
        a = math.tau * (i + .2) / 14
        o = vec(math.cos(a), math.sin(a), 0)
        open_turned(b, "iron", vec(x, y, 3.37) + o * (VAT_R + .12), [(0, .12), (.07, .085), (.10, .0)], 6, "trim", axis=o, solid=False).at = .735
    r, n = VAT_R - .20, 24
    faces = []
    for i in range(n):
        a = [math.tau * v / n for v in (i, i + 1)]
        co = [vec(x, y, 3.86)] + [vec(x + math.cos(v) * r, y + math.sin(v) * r, 3.86) for v in a]
        faces.append(Face(co, [(.5 + (p[0] - x) / r * .49, abs(p[1] - y) / r * .98) for p in co], None, "brew"))
    b.put("brew", faces, "ware", .90)
    g = rnd(4, 4)
    for i in range(24):                                                 # bubbles in heaps
        a, d = i * 2.4 + g.uniform(-.3, .3), r * .86 * math.sqrt((i + .5) / 24)
        s = g.uniform(.10, .27) * (1.25 if i % 5 == 0 else 1)
        d = min(d, r - s - .05)
        open_turned(b, "slime", (x + math.cos(a) * d, y + math.sin(a) * d, 3.84), [(0, s), (s * .45, s * .86), (s * .78, s * .45), (s * .9, 0)], 7, "ware", solid=False).at = .905 + .001 * i
    for i in range(5):                                                  # meat and roots in the brew
        a, d = i * 1.3 + .5, r * (.35 + .1 * i)
        b.stone((x + math.cos(a) * d, y + math.sin(a) * d, 3.78), (.22, .15, .20), "darklog", "ware", .90, n=5)
    for a in (-.35, .30, 1.75, 2.45, 3.35):
        o = vec(math.sin(a), -math.cos(a), 0)
        drop(b, "bone", vec(x, y, 3.14) + o * (VAT_R + .24), 1.15, .19, o, at=.925)
    fire(b, .02, 1.45, .93)
    fire(b, 2.35, 1.45, .935)


def the_kettle(b):
    x, y = KETTLE
    c = vec(x, y, 0)
    legs = []
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        o = vec(math.cos(a), math.sin(a), 0)
        p, q = c + o * 1.18, c + o * .74 + UP * 2.45
        legs.append((p, q))
        b.log(p - UP * .1, q, .19, 0, ((.92, 3), (1.98, 3)), "ware", at=.74 + .006 * i, n=6)
    for k, z in enumerate((.78, 1.84)):                                 # curved bones round the legs
        r = mix(1.18, .74, z / 2.45) + .17
        for i in range(4):
            a0, a1 = math.pi / 4 + i * math.pi / 2 - .16, math.pi / 4 + (i + 1) * math.pi / 2 + .16
            p = [c + vec(math.cos(a) * r * (1 + .10 * math.sin((a - a0) / (a1 - a0) * math.pi)), math.sin(a) * r * (1 + .10 * math.sin((a - a0) / (a1 - a0) * math.pi)), z + .05 * (i % 2)) for a in np.linspace(a0, a1, 5)]
            b.put("bone", tube(p, [.13, .105, .10, .105, .13], 5, "bone", cap="ab", cap_mat="bone"), "ware", .77 + .004 * i + .02 * k)
    b.put("clay", tube([vec(VAT[0] + VAT_R - .15, y + .12, 2.0), vec(x - .95, y + .05, 2.0), vec(x - .35, y, 2.12), vec(x, y, 2.45)], [.40, .37, .35, .33], 9, "clay"), "trim", .79)
    for q, r in ((VAT[0] + VAT_R + .10, .50), (VAT[0] + VAT_R + .42, .46)):
        open_turned(b, "iron", (q, y + .11, 2.0), [(-.09, r - .06), (-.07, r), (.07, r), (.09, r - .06)], 10, "trim", axis=(1, 0, 0), solid=False).at = .80
    out = [(2.30, .30), (2.42, .62), (2.72, .98), (3.15, 1.20), (3.52, 1.25), (3.60, 1.33)]
    open_turned(b, "iron", (x, y, 0), out, 18, "trim", solid=False).at = .81
    open_turned(b, "blue", (x, y, 0), [(3.60, 1.33), (3.67, 1.36), (3.73, 1.28), (3.70, 1.13), (3.55, 1.08)], 18, "trim", solid=False).at = .82
    open_turned(b, "iron", (x, y, 0), [(3.62, 1.10), (3.10, 1.02), (2.66, .74), (2.44, .0)], 18, "trim", solid=False).at = .815
    # the crank, beyond it
    a = vec(x + .78, y - .15, 2.62)
    b.put("iron", tube([a, a + vec(.62, 0, 0)], [.10, .10], 6, "iron", cap="b", cap_mat="iron") + tube([a + vec(.55, 0, .16), a + vec(.55, 0, -.62)], [.10, .09], 6, "iron", cap="ab", cap_mat="iron")
          + tube([a + vec(.50, 0, -.52), a + vec(.90, 0, -.52)], [.07, .07], 6, "iron"), "ware", .84)
    e = a + vec(.85, 0, -.52)
    b.log(e, e + vec(.62, 0, .02), .15, phase="ware", at=.842, mat="pole", n=8, thin=1.15)


def make(level):
    b = Building("ShamansHut")
    b.smoke = None
    the_hut(b)
    front(b)
    window(b, math.radians(78), 2.05, 1.35, 1.25, .74)
    window(b, math.radians(-88), 2.05, 1.1, 1.15, .75)
    the_vat(b)
    the_kettle(b)
    # runs of scaffold: the building at their left hand
    x, y = HUT
    b.scaffolds = [(x - 5.75, y + 3.6, x - 5.75, y - 2.6, 0, (2.3, 4.4), True), (x + 1.4, y + 5.55, x - 4.6, y + 5.55, 0, (2.3, 4.4), False)]
    b.hull((x - 3.7, x + 3.7), (y - 3.4, y + 3.3), (0, 4.4), .8)
    b.hull((x - 3.4, x + 3.4), (y - 3.3, y + 3.3), (4.4, 7.6), 2.5)
    b.hull((VAT[0] - 2.1, VAT[0] + 2.1), (VAT[1] - 2.1, VAT[1] + 2.1), (0, 4.2))
    b.hull((KETTLE[0] - 1.2, KETTLE[0] + 1.3), (KETTLE[1] - 1.2, KETTLE[1] + 1.2), (0, 3.7))
    b.lights = []
    return b
