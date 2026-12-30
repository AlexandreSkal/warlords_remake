"""The Hovel (BPOH), T689. Metres of the model, twice those of the match.

After the approved sheet (`content/art/orcs/hovel/concept/character`): a low round hut of dark red mud between upright logs under a great hat of
straw. Built as the sheet shows it, front to -Y: shield at the left, door at the right, spears beyond it. Then turned by TURN: the camera of the
match looks from the corner between front and right, and so meets the hut as the sheet and WBC2 show it."""
import math

import numpy as np

import round as rd
from kit import UP, Building, Face, halves, rnd, tube, unit, vec
from site_orcs import sheaf
from shaped import cloth, flat_stone, open_turned, shaped_wall

TURN, TO = 45, (-.80, 0)
R, WALL = 3.02, 3.95                                  # the wall
EAVE = 3.62                                           # height of the edge of the straw
DOOR, HALF, HIGH = math.radians(32), .93, 3.22
SHIELD = math.radians(-34)
POSTS = (-63, -5, 11.5, 52.5, 73, 113, 155, 203, 249)
TIERS = [(EAVE, 3.52), (4.42, 2.80), (5.20, 2.18), (5.86, 1.42), (6.36, .62)]
CHIMNEY = (.42, .52)


def way(a):
    """a: the way it looks, 0 to the front, a quarter turn to the right of who looks at the house."""
    return vec(math.sin(a), -math.cos(a), 0)


def wall(a, z, out=0.0):
    r = R + .10 * (1 - z / WALL) + .05 * math.sin(a * 5 + z * 1.7) + .035 * math.sin(a * 11 - z * 2.9) + .035 * math.sin(a * 7 + z * 4.6) + out
    return way(a) * r + UP * z


def hour(b, first, t, step=.0008):
    for i, p in enumerate(b.pieces[first:]):
        p.at = t + step * i


# ---- the foot
def slab(b, ring, high, at, seed):
    """A flat field stone on any plan (against the clock), its upper edge worn round."""
    g, ring = rnd(*ring[0], seed), np.asarray(ring, float)
    m, n = ring.mean(0), len(ring)
    foot = np.column_stack([m + (ring - m) * 1.03, np.full(n, -.06)])
    edge = np.column_stack([ring, high * g.uniform(.80, .92, n)])
    top = np.column_stack([m + (ring - m) * g.uniform(.86, .93, (n, 1)), high * g.uniform(.97, 1.03, n)])
    faces = []
    for lo, hi in ((foot, edge), (edge, top)):
        for i in range(n):
            j = (i + 1) % n
            q = np.array([lo[i], lo[j], hi[j], hi[i]])
            s = np.linalg.norm(q[1] - q[0])
            faces += halves(Face(q, [(0, 0), (s, 0), (s, .3), (0, .3)], None, "stone"))
    c = np.array((*m, high * 1.01))
    faces += [Face([top[i], top[(i + 1) % n], c], np.array([top[i], top[(i + 1) % n], c])[:, :2], None, "stone") for i in range(n)]
    shift, tint = g.uniform(0, 4, 2), g.uniform(1.12, 1.45)
    for f in faces:
        f.uv, f.tint = f.uv * .6 + shift, tint
    return b.put("stone", faces, "base", at)


def foot(b):
    g = np.random.default_rng(689)
    ang = np.arange(24) * math.tau / 24
    b.heap([(math.cos(a) * 3.55, math.sin(a) * 3.55) for a in ang], .10, .25, rough=.03, hours=(.03, .06))
    n = 28
    cut = (np.arange(n) + g.uniform(-.22, .22, n)) * math.tau / n
    for i in range(n):                                          # the ring of flat field stones
        a, c = cut[i] + .012, (cut[i + 1] if i < n - 1 else cut[0] + math.tau) - .012
        r0, r1 = 3.10, g.uniform(3.56, 3.74)
        pts = [(a, r0), (a, r1 - .16), (a + (c - a) * .28, r1), (a + (c - a) * .74, r1 + g.uniform(-.05, .02)), (c, r1 - .16), (c, r0)]
        ring = [(math.cos(t) * r, math.sin(t) * r) for t, r in pts]
        slab(b, ring, g.uniform(.13, .165), .05 + .10 * i / n, i)
    for i in range(34):                                         # pale crumbs of lime and rubble where wall and stones meet
        a = i * math.tau / 34 + g.uniform(-.09, .09)
        if abs((a - DOOR + math.pi) % math.tau - math.pi) < .30:
            continue
        s, p = g.uniform(.07, .15), way(a) * g.uniform(3.13, 3.22)
        q = b.stone((p[0], p[1], .15), (s * 1.25, s, s * 1.15), "stone", n=5, at=.155 + .0004 * i)
        for f in q.faces:
            f.tint = 1.75


def path(b):
    d, s = way(DOOR), np.cross(UP, way(DOOR))
    k = len(b.pieces)
    for out, side, r in ((3.98, -.98, .34), (4.0, -.34, .40), (3.98, .36, .42), (3.96, 1.02, .34), (4.52, -.78, .37), (4.55, -.08, .36), (4.50, .62, .38), (4.62, 1.24, .32),
                         (4.98, -.42, .33), (5.03, .30, .36), (5.02, 1.02, .30), (3.74, -.66, .26), (3.76, .02, .28), (3.74, .70, .26)):
        p = d * (out - .06) + s * side
        flat_stone(b, p[0], p[1], r, None, .15)
        for f in b.pieces[-1].faces:
            f.uv, f.tint = f.uv * .6, 1.28
    hour(b, k, .885, .0022)


# ---- the walls
def daubs(b):
    """What makes it a wall laid on by hand: low lumps and long smears of mud, and pale lime splashed along its foot."""
    g = np.random.default_rng(6891)

    def patch(mat, a, z, wide, high, up, tint, lean, n=7):
        """A flat lump on the wall with a ragged outline; up: how far its middle stands out."""
        ring = []
        for i in range(n):
            t, q = i * math.tau / n, g.uniform(.72, 1.15)
            x, y = math.cos(t) * wide * q, math.sin(t) * high * q
            ring.append((a + (x * math.cos(lean) - y * math.sin(lean)) / R, z + x * math.sin(lean) + y * math.cos(lean)))
        mid, out, faces = wall(a, z, up), way(a), []
        for i in range(n):
            (a0, z0), (a1, z1) = ring[i], ring[(i + 1) % n]
            co = [wall(a0, z0, .008), wall(a1, z1, .008), mid]
            no = [unit(way(a0) + .8 * (co[0] - mid) / wide * min(1, up * 6)), unit(way(a1) + .8 * (co[1] - mid) / wide * min(1, up * 6)), out]
            f = Face(co, [(a0 * R, z0), (a1 * R, z1), (a * R, z)], no, mat, tint)
            f = f if f.normal() @ out > 0 else Face(co[::-1], f.uv[::-1], no[::-1], mat, tint)
            f.stay = True
            faces.append(f)
        b.put(mat, faces, "trim", .706 + (.0002 * len(b.pieces)) % .004).way = (0, 0, 0)
    free = lambda a: abs((a - DOOR + math.pi) % math.tau - math.pi) > .44 and abs((a - SHIELD + math.pi) % math.tau - math.pi) > .36  # noqa: E731
    for i in range(76):
        a, z = (i + g.uniform(-.4, .4)) * math.tau / 76, g.uniform(.55, 3.45)
        if free(a):
            patch("mud", a, z, g.uniform(.22, .48), g.uniform(.07, .17), g.uniform(.035, .075), g.choice([.72, .85, 1.12, 1.3]), g.uniform(-.35, .25))
    for i in range(44):
        a = (i + g.uniform(-.4, .4)) * math.tau / 44
        if abs((a - DOOR + math.pi) % math.tau - math.pi) > .40:
            patch("stone", a, .24 + g.uniform(0, .16), g.uniform(.14, .34), g.uniform(.07, .20), .02, g.uniform(.95, 1.35), g.uniform(-.4, .4))


def walls(b):
    shaped_wall(b, wall, WALL, 7, 26, (.25, .70), .42, 5, "mudwall", 3, 30 / 4.2, holes=((DOOR, HALF, -.1, HIGH),))
    for p in b.pieces:                                          # plain red mud, six times round the house
        if p.mat == "mudwall":
            for f in p.faces:
                f.uv, f.mat = f.uv * (18 / 30, .8), "mud"         # smeared, no courses
            p.mat = "mud"
    daubs(b)
    for i, a in enumerate(POSTS):                               # the logs stand before the wall, half sunk in it
        a = math.radians(a)
        g = rnd(i, 7)
        p, q = way(a) * (R + .20), way(a + g.uniform(-.012, .012)) * (R + .10)
        b.log(p - UP * .1, q + UP * (WALL + .02), .205 * g.uniform(.92, 1.08), 0, (), "wall", mat="wornlog" if i % 3 == 1 else "darklog", at=.165 + .006 * i, n=8, wobble=.07)
    for i in range(9):                                          # the ring of poles that ties their heads together
        a, c = math.radians(POSTS[i]), math.radians(POSTS[(i + 1) % 9])
        p, q = way(a) * (R - .12) + UP * (WALL + .06), way(c) * (R - .12) + UP * (WALL + .06)
        b.log(p - unit(q - p) * .18, q + unit(q - p) * .18, .10, 0, ((.18, 3),), "frame", mat="pole", at=.40 + .004 * i, n=5)
    n = 12
    for i in range(n):                                          # bare rafters, under the straw later
        a = (i + .5) * math.tau / n
        pts = [way(a) * r + UP * z for z, r in ((EAVE + .02, 3.36), (4.40, 2.54), (5.16, 1.92), (6.02, .62))]
        b.put("pole", tube(pts, [.10, .095, .085, .07], 5, "pole", 2.9, cap="ab", cap_mat="logend"), "frame", .445 + .005 * i)
    for z, r, t in ((4.52, 2.42, .515), (5.22, 1.82, .52), (5.95, .66, .525)):
        t_ = np.arange(17) * math.tau / 16
        b.put("rope", rd.ring_tube(np.stack([np.cos(t_) * r, np.sin(t_) * r, 0 * t_ + z + .02], 1), .06, 4, "rope"), "frame", t)


def door(b):
    d, s = way(DOOR), np.cross(UP, way(DOOR))
    at = lambda x, z, o=0.0: d * (R - .02 + o) + s * x + UP * z  # noqa: E731
    k, g = len(b.pieces), rnd(3, 2)
    b.put("void", [Face([at(-1.0, .05, -.22), at(1.0, .05, -.22), at(1.0, 3.5, -.22), at(-1.0, 3.5, -.22)], [(0, 0), (.9, 0), (.9, .9), (0, .9)], None, "void")], "trim")
    n, wide = 8, 1.86
    for i in range(n):                                          # raw planks, no two alike
        x = -wide / 2 + (i + .5) * wide / n
        up, o = 3.16 + g.uniform(-.09, .05), g.uniform(-.02, .035)
        p = b.beam("board", at(x, .20 + g.uniform(-.03, .05), o), at(x + g.uniform(-.02, .02), up, o), wide / n - .045, .09, across=s, phase="trim", solid=False)
        for f in p.faces:
            f.tint = (1.02, 1.28, 1.12, 1.35, 1.08, 1.22, 1.15, 1.32)[i]
    for z, tilt in ((.62, .05), (2.92, .07)):                   # two boards across
        b.beam("board", at(-.93, z, .10), at(.93, z + tilt, .10), .24, .08, across=UP, phase="trim", solid=False)
    b.beam("board", at(-.90, 2.74, .165), at(.88, .60, .165), .23, .07, across=UP, phase="trim", solid=False)   # the slanted brace
    for x, z, o in ((-.80, .62, .15), (.80, .66, .15), (-.80, 2.93, .15), (.80, 2.98, .15), (-.72, 2.54, .21), (.70, .80, .21)):
        open_turned(b, "iron", at(x, z, o), [(0, .045), (.03, .032), (.04, .0)], 6, "trim", axis=d, solid=False)
    for p in b.pieces[k + 1 + n:k + 4 + n]:
        for f in p.faces:
            f.tint = 1.42
    hour(b, k, .775, .0012)
    b.log(at(-1.12, HIGH + .12, .02), at(1.12, HIGH + .17, .02), .13, 0, (), "wall", mat="darklog", at=.50, n=7)


# ---- the straw
SLOPE = sum(math.dist(p, q) for p, q in zip(TIERS, TIERS[1:]))


def surface(t):
    """(height, radius) of the straw, t from 0 at the edge to 1 at the crown."""
    z, r = np.array(TIERS).T
    x = np.linspace(0, 1, len(z))
    return float(np.interp(t, x, z)), float(np.interp(t, x, r)) + .10


def soot(ang, t):
    """How bright the straw is: burnt round the chimney, on its left most."""
    z, r = surface(t)
    p = vec(math.cos(ang) * r, math.sin(ang) * r, 0)
    far = np.linalg.norm(p[:2] - np.array((-.35, -.25)))
    n = .5 + .5 * math.sin(ang * 3 + t * 9) * math.cos(ang * 5 - t * 4)
    return float(np.clip(.26 + .86 * (far - .55 - .55 * n) / .70, .26, 1.12))


def straw(b):
    first = len(b.pieces)
    rd.straw_dome(b, (0, 0), TIERS, n=30, at=lambda t: .725 + .105 * t, ropes=False, seed=6)
    b.pieces.pop()                                              # its crown is for a horn; here the straw closes in a round cap
    domes, cap, n = [p for p in b.pieces[first:] if p.mat == "straw"], [], 16
    rows = [(6.28, .72), (6.46, .62), (6.60, .34), (6.66, 0)]
    for (z0, r0), (z1, r1) in zip(rows, rows[1:]):
        for i in range(n):
            e = [i * math.tau / n, (i + 1) * math.tau / n]
            co = [(math.cos(x) * r_, math.sin(x) * r_, z) for x, r_, z in ((e[0], r0, z0), (e[1], r0, z0), (e[1], r1, z1), (e[0], r1, z1))][:4 if r1 else 3]
            no = [unit(np.array(q) - (0, 0, 5.7)) for q in co]
            cap.append(Face(co, [(x, z * 1.6 - 9.6) for x, z in ((e[0], z0), (e[1], z0), (e[1], z1), (e[0], z1))][:len(co)], no, "straw"))
    domes[-1].faces += cap
    for p in domes:                                             # the broad tufts of the dome give way to the thin ones below
        broad = {i + j for i, f in enumerate(p.faces) for j in (0, 1) if f.no is not None and len(f.co) == 3 and np.ptp(f.no, 0).max() < 1e-9}
        p.faces = [f for i, f in enumerate(p.faces) if i not in broad]
    for p in b.pieces[first:]:
        for f in p.faces:
            m = f.co.mean(0)
            t = np.interp(m[2], np.array(TIERS)[:, 0], np.linspace(0, 1, len(TIERS)))
            f.tint = soot(math.atan2(m[1], m[0]), t) if p.mat == "straw" else 1.0
    g, last = np.random.default_rng(6890), len(TIERS) - 1

    def tuft(k, a, t, long, wide, lift, tint):
        """A thin bundle of straw that lies down the slope with its loose tip a little off it, seen from both sides."""
        z, r = surface(t)
        z1, r1 = surface(min(1, t + .05))
        down = unit(vec(math.cos(a) * (r - r1), math.sin(a) * (r - r1), z - z1))
        side = vec(-math.sin(a), math.cos(a), 0)
        no = unit(np.cross(side, -down))
        no = no if no[2] > 0 else -no
        root = vec(math.cos(a) * r, math.sin(a) * r, z) + no * .13
        low = t - long / SLOPE                                  # its tip follows the roof, which opens downwards; past the edge it hangs
        z1, r1 = surface(max(0, low))
        tip = vec(math.cos(a) * r1, math.sin(a) * r1, z1 + min(0, low) * SLOPE * .9) + no * (.06 + lift) + side * g.uniform(-.6, .6) * wide
        if low < 0:
            tip += vec(math.cos(a), math.sin(a), 0) * g.uniform(-.02, .12)
        lay(k, root, tip, side, no, long, wide, tint)

    def lay(k, root, tip, side, no, long, wide, tint):
        """Pointed at both ends: a square end reads as a shingle."""
        m = root * .62 + tip * .38 + no * .02
        u, v = g.uniform(0, 6), min(g.integers(4) * 1.5 + .16, 4.7)
        w, h = wide / 2, min(long, 1.1)
        for q, uv in (([tip, m + side * w, m - side * w], [(u, v), (u + w, v + h * .62), (u - w, v + h * .62)]),
                      ([root, m - side * w, m + side * w], [(u, v + h), (u - w, v + h * .62), (u + w, v + h * .62)])):
            f = Face(q, uv, [no] * 3, "straw", tint)
            if f.normal() @ no < 0:
                f = Face(q[::-1], f.uv[::-1], [no] * 3, "straw", tint)
            back = rd.behind(f)
            back.tint = tint * .7
            domes[k].faces += [f, back]
    for k in range(last):                                       # shaggy all over, finer than the tiers below it
        r = surface((k + .5) / last)[1]
        for i in range(round(r * 118)):
            a, t = g.uniform(0, math.tau), (k + g.uniform(.02, 1.0)) / last
            tuft(k, a, t, g.uniform(.45, .95), g.uniform(.07, .17), g.uniform(.0, .06), soot(a, t) * g.choice([.72, .95, 1.1, 1.25, 1.4]))
    high, far = np.array([q[0] for q in TIERS[-2:]] + [6.46, 6.60, 6.66]), np.array([TIERS[-2][1] + .1, TIERS[-1][1] + .14, .62, .34, 0])
    on = lambda r_: float(np.interp(r_, far[::-1], high[::-1]))  # noqa: E731
    for i in range(70):                                         # and over the cap
        a, r0 = g.uniform(0, math.tau), g.uniform(.02, .62)
        o, long = vec(math.cos(a), math.sin(a), 0), g.uniform(.30, .62)
        up = unit(o * (.35 + r0 * .5) + UP)
        lay(last - 1, o * r0 + UP * (on(r0) + .03), o * (r0 + long) + UP * (on(r0 + long) + .05), np.cross(UP, o), up, long, g.uniform(.09, .20), soot(a, 1) * g.choice([.7, .95, 1.2, 1.5]))
    m = 104
    for i in range(m):                                          # the frayed edge
        a = (i + g.uniform(-.4, .4)) * math.tau / m
        tuft(0, a, g.uniform(0, .05), g.uniform(.38, .80), g.uniform(.12, .28), 0, g.choice([.85, 1.05, 1.2, 1.35]))


def ropes(b):
    """Three dark red ropes wound round the straw, a little askew, on top of its tufts."""
    t = np.arange(37) * math.tau / 36
    for k in (1, 2, 3):
        path = []
        for a in t:
            z, r = surface(k / (len(TIERS) - 1) - .02 + .014 * math.sin(a + k * 1.9) + .004 * math.sin(a * 5 + k))
            path.append((math.cos(a) * (r + .095), math.sin(a) * (r + .095), z + .095))
        b.put("redrope", rd.ring_tube(np.array(path), .078, 5, "redrope"), "roof", .80 + .011 * k)


def chimney(b):
    x, y = CHIMNEY
    out = [(5.55, .43), (6.55, .425), (7.22, .43), (7.26, .455), (7.36, .455), (7.36, .385), (6.95, .375)]
    p = open_turned(b, "oldiron", (x, y, 0), out, 14, "top", solid=False)
    p.at = .845
    for f in p.faces:
        f.tint = 1.35
    a = np.arange(14) * math.tau / 14
    q = np.stack([x + np.cos(a) * .385, y + np.sin(a) * .385, 0 * a + 7.0], 1)
    b.put("coal", [Face(q, q[:, :2], None, "coal")], "top", .846)
    t = np.arange(15) * math.tau / 14                           # tied round its foot
    b.put("redrope", rd.ring_tube(np.stack([x + np.cos(t) * .47, y + np.sin(t) * .47, 6.42 + .03 * np.sin(t * 3) - .10 * np.sin(t)], 1), .055, 5, "redrope"), "top", .85)


# ---- what hangs and leans on it
def shield(b):
    """Pale stained hide on boards, an iron rim with nails, four ragged strokes of worn blue."""
    o = unit(way(SHIELD) - UP * -.05)
    s = unit(np.cross(UP, o))
    u = np.cross(o, s)
    c, r, n = way(SHIELD) * (R + .16) + UP * 1.98, 1.20, 24
    high = lambda q: .13 * (1 - q * q)  # noqa: E731
    at = lambda a, q, e=0.0: c + (s * math.cos(a) + u * math.sin(a)) * r * q + o * (.07 + high(q) + e)  # noqa: E731
    no = lambda a, q: unit(o + (s * math.cos(a) + u * math.sin(a)) * .22 * q)  # noqa: E731
    k, faces, rows = len(b.pieces), [], (0, .36, .70, .97)
    for i in range(n):
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n
        w = [1 - abs(1 - 2 * ((i + e) % n) / n) for e in (0, 1)]    # its picture is mirrored half way round
        for q0, q1 in zip(rows, rows[1:]):
            pts = [(a0, q0, w[0]), (a0, q1, w[0]), (a1, q1, w[1]), (a1, q0, w[1])]
            pts = pts[1:3] + [pts[0]] if q0 == 0 else pts
            uv = [(.04 + .92 * x, .93 - .55 * q) for _, q, x in pts]
            f = Face([at(a, q) for a, q, _ in pts], uv, [no(a, q) for a, q, _ in pts], "horn", .92)
            faces.append(f if f.normal() @ o > 0 else Face(f.co[::-1], f.uv[::-1], f.no[::-1], "horn", .92))
    ring = np.array([c + (s * math.cos(a) + u * math.sin(a)) * r * .985 + o * .06 for a in np.arange(n + 1) * math.tau / n])
    for i in range(n):                                          # the rim: front, outer side
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n
        e = lambda a, q, h: c + (s * math.cos(a) + u * math.sin(a)) * r * q + o * h  # noqa: E731
        for (q0, h0), (q1, h1) in (((.90, .115), (.93, .150)), ((.93, .150), (1.01, .135)), ((1.01, .135), (1.03, .02)), ((1.03, .02), (.98, -.02))):
            f = Face([e(a0, q0, h0), e(a0, q1, h1), e(a1, q1, h1), e(a1, q0, h0)], [(i * .3, q0), (i * .3, q1), (i * .3 + .3, q1), (i * .3 + .3, q0)], None, "iron")
            faces.append(f)
        for f in faces[-4:]:
            m = f.co.mean(0) - c
            if f.normal() @ (unit(m - o * (m @ o)) * .5 + o * (.5 if f is not faces[-1] else -1)) < 0:
                f.co, f.uv = f.co[::-1], f.uv[::-1]
    back = (ring - o * .08)[:-1][::-1]
    faces.append(Face(back, np.stack([(back - c) @ s, (back - c) @ u], 1), None, "darklog"))
    b.put("horn", faces, "ware")
    for i in range(18):
        a = (i + .5) * math.tau / 18
        open_turned(b, "iron", c + (s * math.cos(a) + u * math.sin(a)) * r * .97 + o * .138, [(0, .040), (.022, .030), (.032, 0)], 5, "ware", axis=o, solid=False)
    g, stains = np.random.default_rng(4), []
    for i in range(30):                                         # splashes of old brown, streaked from the rim and round the middle
        a, q0 = i * 2.4 + g.uniform(-.2, .2), .93 if i % 3 else g.uniform(.10, .45)
        long, w = g.uniform(.10, .42) if i % 3 else g.uniform(.12, .30), g.uniform(.03, .12)
        pts = [(a - w * .5, q0), (a + w * .6, q0 - .02), (a + w * .35, max(.08, q0 - long * .55)), (a + g.uniform(-.04, .04), max(.05, q0 - long)), (a - w * .4, max(.08, q0 - long * .4))]
        f = Face([at(t, q, .010) for t, q in pts], [(t * 1.3, q) for t, q in pts], [o] * 5, ("clay", "earth", "clay")[i % 3], g.uniform(.8, 1.25))
        f = f if f.normal() @ o > 0 else Face(f.co[::-1], f.uv[::-1], f.no, f.mat, f.tint)
        f.stay = True
        stains.append(f)
    b.put("clay", stains, "ware")
    for j in range(4):                                          # broad strokes that end in a point
        a = math.pi / 2 * j + g.uniform(-.05, .05)
        q = np.array((.03, .14, .26, .38, .50, .62, .73, .84 + .02 * j))
        half = np.array((.06, .10, .125, .135, .12, .09, .05, .0)) * r
        l, m_ = half * g.uniform(.80, 1.18, 8), half * g.uniform(.80, 1.18, 8)
        x, y = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)
        def spot(q_, w, e=.022):
            w_ = math.hypot(q_, w / r)
            return c + x * r * q_ + y * w + o * (.07 + high(w_) + e)
        strip = []
        for i in range(7):
            for w0, w1 in ((-l, 0 * l), (0 * l, m_)):
                co = [spot(q[i], w0[i]), spot(q[i + 1], w0[i + 1]), spot(q[i + 1], w1[i + 1]), spot(q[i], w1[i])]
                uv = [(w0[i] + j, q[i] * r), (w0[i + 1] + j, q[i + 1] * r), (w1[i + 1] + j, q[i + 1] * r), (w1[i] + j, q[i] * r)]
                for f in halves(Face(co, uv, [o] * 4, "paint")):
                    if np.linalg.norm(np.cross(f.co[1] - f.co[0], f.co[2] - f.co[0])) > 1e-6:
                        f.stay = True
                        strip.append(f if f.normal() @ o > 0 else Face(f.co[::-1], f.uv[::-1], f.no[::-1], "paint"))
        b.put("paint", strip, "ware")
    open_turned(b, "iron", c + o * .20, [(-.02, .10), (.03, .09), (.06, .05), (.07, 0)], 8, "ware", axis=o, solid=False)
    hour(b, k, .875, .0002)


def spear(b, foot_, tip, at, strips=()):
    """A long dark shaft with a barbed iron head, wound with worn blue under it."""
    p, q = np.asarray(foot_, float), np.asarray(tip, float)
    d, long = unit(q - p), np.linalg.norm(q - p)
    neck = q - d * 1.25
    k = len(b.pieces)
    b.log(p - d * .1, neck + d * .15, .072, 0, (), "ware", mat="darklog", n=6, wobble=.10, thin=.86)
    x = unit(np.cross(d, way(math.radians(20))))                # broad side of the head to the camera
    y = np.cross(d, x)
    head = [(-.02, .075, .075), (.22, .085, .07), (.30, .19, .05), (.42, .125, .06), (.72, .135, .05), (1.02, .075, .035), (1.25, 0, 0)]
    faces = []
    for (h0, w0, t0), (h1, w1, t1) in zip(head, head[1:]):
        a = [neck + d * h0 + x * w0, neck + d * h0 + y * t0, neck + d * h0 - x * w0, neck + d * h0 - y * t0]
        c = [neck + d * h1 + x * w1, neck + d * h1 + y * t1, neck + d * h1 - x * w1, neck + d * h1 - y * t1]
        for i in range(4):
            j = (i + 1) % 4
            f = Face([a[i], a[j], c[j], c[i]] if w1 else [a[i], a[j], c[i]], [(0, h0), (.2, h0), (.2, h1), (0, h1)][:4 if w1 else 3], None, "iron", 2.3)
            m = f.co.mean(0) - neck
            f = f if f.normal() @ (m - d * (m @ d)) > 0 else Face(f.co[::-1], f.uv[::-1], None, "iron", 2.3)
            faces += halves(f)
    b.put("iron", faces, "ware")
    wound = b.rope(neck - d * .12, d, .070, 4, .075, 7) + b.rope(neck - d * 1.02, d, .072, 3, .07, 7)
    for f in wound:
        f.mat = "cloth"
    b.put("cloth", wound, "ware")
    b.put("brownrope", [f for f in b.rope(neck - d * .55, d, .070, 3, .07, 6) if setattr(f, "mat", "brownrope") is None], "ware")
    for z, long_, wide, sway, seed in strips:
        a = neck - d * z + way(math.radians(65)) * .08
        cloth(b, a, a + vec(.16, -.05, -long_), wide, (.9, -.35), sway, seed, n=9, m=4)
    hour(b, k, at)


def spears(b):
    r = lambda a, r_, z: way(math.radians(a)) * r_ + UP * z  # noqa: E731
    spear(b, r(61, 3.42, .1), r(58, 4.10, 6.05), .905)
    spear(b, r(65, 3.46, .1), r(66.5, 4.42, 6.40), .915, ((.10, 2.45, .44, .10, 3), (.16, 1.5, .30, -.08, 2)))
    spear(b, r(71, 3.40, .1), r(74, 4.05, 6.20), .925, ((.95, 1.15, .28, .05, 5),))      # behind the others from the front, beside them from the right


def stock(at, wall_):
    """Laid out in rows before the house, each kind for itself: flat stones, lumps of mud, poles, sheaves of straw."""
    q, out, (x, y) = Building("stock"), [], (-5.0, -5.9)
    for i in range(6):
        r_, c = divmod(i, 3)
        flat_stone(q, x + .35 + c * .80, y + .1 + r_ * .75, .40, None, .20)
    out += [(p, .02 + .002 * i, .05 + .10 * (6 - i) / 6) for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    for i in range(18):
        r_, c = divmod(i, 6)
        g = rnd(i, 5)
        c, d = c % 3, c // 3
        q.box("mud", (x + 2.75 + c * .62 + g.uniform(-.03, .03), x + 3.29 + c * .62), (y - .15 + d * .62, y + .37 + d * .62 + g.uniform(-.03, .03)), (r_ * .32, r_ * .32 + .33), top=.03, solid=False)
    out += [(p, .03 + .002 * i, .27 + .40 * (17 - i) / 18) for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    for r_, m in enumerate((5, 4)):
        for c in range(m):
            g = rnd(r_, c, 9)
            q.log((x + 5.1 + g.uniform(-.15, .1), y - .15 + c * .27 + r_ * .13, .13 + r_ * .23), (x + 7.6 + g.uniform(-.2, .2), y - .15 + c * .27 + r_ * .13, .13 + r_ * .23), .12, 0, (), mat="pole", n=6)
    out += [(p, .04 + .002 * i, .39 + .14 * (8 - i) / 9) for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    for r_, m in enumerate((3, 2)):
        for c in range(m):
            sheaf(q, vec(x + 8.5 + c * .72 + r_ * .36, y - .45, .34 + r_ * .58), vec(0, 1, 0))
    return out + [(p, .05 + .002 * i, .70 + .10 * (4 - i) / 5) for i, p in enumerate(q.pieces)]


def make(level):
    b = Building("Hovel")
    foot(b)
    walls(b)
    door(b)
    straw(b)
    ropes(b)
    chimney(b)
    shield(b)
    spears(b)
    path(b)
    b.smoke = (*CHIMNEY, 7.35)
    r = 4.75                                                    # scaffold round the left and the back
    q = [(-math.sin(a) * r, -math.cos(a) * r) for a in np.radians((38, 88, 138, 188))]
    b.scaffolds = [(*q[i + 1], *q[i], 0, (2.3,), i == 1) for i in (0, 1, 2)][::-1]
    ring = [(math.cos(a), math.sin(a)) for a in np.arange(8) * math.tau / 8 + math.pi / 8]
    b.hulls.append([(x * 3.4, y * 3.4, 0) for x, y in ring] + [(x * 3.2, y * 3.2, 3.4) for x, y in ring])
    b.hulls.append([(x * 3.75, y * 3.75, 3.3) for x, y in ring] + [(x * 2.8, y * 2.8, 4.9) for x, y in ring])
    b.hulls.append([(x * 2.8, y * 2.8, 4.8) for x, y in ring] + [(x * .7, y * .7, 6.6) for x, y in ring])
    b.hull((CHIMNEY[0] - .45, CHIMNEY[0] + .45), (CHIMNEY[1] - .45, CHIMNEY[1] + .45), (6.0, 7.4))
    b.moments, b.decks, b.stock = (.235, .56), (.12,), stock
    # the crane stands behind the house at the right; from the sixth load on it brings the straw up to the roof
    b.crane = dict(at=(1.4, 5.7), hook=(-.3, .9), head=11.2, cargo=[(None, .19), ("bricks", .46), ("straw", .84)], put=(.35, .35, .35, .35, 7.0, 7.0, 7.0, 7.0), over=(5.3, 5.3, 5.3, 5.3, 8.1, 8.1, 8.1, 8.1))
    rd.turned_about(b, TURN, TO)
    x, y = np.array(b.smoke[:2])
    a = math.radians(TURN)
    b.smoke = (x * math.cos(a) - y * math.sin(a) + TO[0], x * math.sin(a) + y * math.cos(a) + TO[1], b.smoke[2])
    return b


def ruin(level):
    """What is left of a destroyed Hovel: the ring of stones, the wall broken low between stumps of its logs, the straw fallen in, its pipe beside it."""
    b, g, thick = Building("Hovel"), np.random.default_rng(6892), .42
    foot(b)
    path(b)
    a = DOOR + np.linspace(.32, math.tau - .32, 30)             # the wall, open at the door
    top = np.clip(1.15 + .62 * np.sin(a * 2.1 + .6) + .34 * np.sin(a * 6.7) + g.uniform(-.2, .2, len(a)), .35, 2.3)
    faces = []
    for a0, a1, h0, h1 in zip(a, a[1:], top, top[1:]):
        at = lambda e, h, off=0.0: wall(e, h, -off)  # noqa: E731
        f = [at(a0, 0), at(a1, 0), at(a1, h1), at(a0, h0)]
        q = [at(a0, 0, thick), at(a1, 0, thick), at(a1, h1, thick), at(a0, h0, thick)]
        uv = np.array([(a0 * R, 0), (a1 * R, 0), (a1 * R, h1), (a0 * R, h0)])
        flat = [(a0 * R, 0), (a1 * R, 0), (a1 * R, thick), (a0 * R, thick)]
        faces += [*halves(Face(f, uv, None, "mud")), *halves(Face(q[::-1], uv[::-1], None, "mud", .8)), *halves(Face([f[3], f[2], q[2], q[3]], flat, None, "mud", 1.3))]
    for e, h, turn in ((a[0], top[0], -1), (a[-1], top[-1], 1)):
        f = [wall(e, 0), wall(e, 0, -thick), wall(e, h, -thick), wall(e, h)][::turn]
        faces.append(Face(f, [(0, 0), (thick, 0), (thick, h), (0, h)][::turn], None, "mud"))
    b.put("mud", faces)
    for i, e in enumerate(POSTS):                               # stumps, two still tall
        e, h = math.radians(e), (1.5, 2.3, 1.1, 3.5, 1.7, 1.2, 3.1, 1.5, 2.1)[i]
        b.log(way(e) * (R + .20) - UP * .1, way(e + .02) * (R + .12) + UP * h, .20, 0, (), "wall", mat="darklog", n=7)
    q = np.arange(16) * math.tau / 16
    q = np.stack([np.cos(q) * 2.9, np.sin(q) * 2.9, 0 * q + .14], 1)
    b.put("earth", [Face(q, q[:, :2], None, "earth")], "base")
    k = len(b.pieces)
    rd.straw_dome(b, (.15, .1), [(.45, 2.35), (1.15, 1.85), (1.75, 1.15), (2.10, .45)], n=20, ropes=False, seed=4)      # what was the roof
    for p in b.pieces[k:]:
        for f in p.faces:
            f.tint = float(g.choice([.55, .8, 1.0, 1.15]))
    for x, y, z, turn, lean, long in ((.5, .3, 1.75, 25, 24, 4.4), (-.7, .5, 1.75, 140, 20, 4.0), (.2, -1.0, 1.45, 255, 26, 3.8), (-1.3, -.9, 1.35, 205, 28, 3.4), (1.0, 1.4, 1.4, 75, 18, 3.6), (-3.3, -2.6, .32, 40, 0, 2.6)):
        t, l = math.radians(turn), math.radians(lean)           # rafters that fell with it
        d, c = vec(math.cos(t) * math.cos(l), math.sin(t) * math.cos(l), -math.sin(l) if lean else .02), vec(x, y, z)
        b.log(c - d * long / 2, c + d * long / 2, .10, 0, (), "top", mat="pole", n=6)
    p, d = vec(-1.3, -3.9, .42), unit((1, .3, 0))               # the pipe, fallen before the wall
    open_turned(b, "oldiron", p, [(0, .43), (1.6, .42), (1.64, .455), (1.74, .455), (1.74, .385), (.0, .375), (.0, .43)], 12, "top", axis=d, solid=False)
    for f in b.pieces[-1].faces:
        f.tint = 1.3
    t = np.arange(13) * math.tau / 12                           # a rope slipped down over the heap
    b.put("redrope", rd.ring_tube(np.stack([.1 + np.cos(t) * 1.75, .1 + np.sin(t) * 1.75, 1.42 + .14 * np.sin(t * 2)], 1), .075, 5, "redrope"), "top")
    spear(b, way(1.75) * 3.9 + vec(-1.4, -.6, .28), way(1.75) * 3.9 + vec(1.2, 1.9, .34), 0)
    a_ = way(1.4) * 3.55 + UP * .32                        # its torn blue cloth on the stones
    cloth(b, a_, a_ + vec(1.0, .9, -.04), .5, (.75, -.65), .06, 3, n=7, m=4)
    rd.turned_about(b, TURN, TO)
    return b
