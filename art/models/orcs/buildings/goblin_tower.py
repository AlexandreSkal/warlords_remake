"""The Goblin Tower (BAGT) of the Orcs (T686). Metres of the model, twice those of the match: 8 x 8 m, 15 m high.

After the approved sheet (`content/art/orcs/goblin-tower/concept/character`) and `wbc2-details.md`: four feet of logs tied with rope, two
platforms with shields hung round them like scales, posts with pale points, a ladder through the hatch, a beast skull in front."""
import math

import numpy as np

import kit
from kit import UP, Building, Face, rnd, unit, vec

LOW, TOP = 7.0, 11.6                 # what one stands on
HATCH = .85                          # half of the opening in the upper platform
FOOT, HEAD, TALL = 3.22, 2.80, 12.9  # how far the corner posts stand from the middle, at the ground and at TALL
SIDES = {"front": (0, -1), "left": (1, 0), "back": (0, 1), "right": (-1, 0)}  # the building's own left is +X


def lean(z):
    return FOOT + (HEAD - FOOT) * z / TALL


def on(side, along, out, z):
    """A place at a side: metres along it (to the right for who looks at it) and out from the middle."""
    o = np.array(SIDES[side], float)
    return np.array((*(o * out + np.array((-o[1], o[0])) * along), z))


def pale_tip(p):
    """The point of a post is bone white where it was cut, dirty at its foot."""
    f = [q for q in p.faces if q.mat == "pole"]
    long, wide = max(q.uv[:, 1].max() for q in f), max(q.uv[:, 0].max() for q in f)
    low = min(q.uv[:, 0].min() for q in f)
    for q in f:
        u = (q.uv[:, 0] - low) / (wide - low) * 2
        q.mat, q.uv = "paletip", np.stack([np.clip(1 - np.abs(1 - u), 0, 1), q.uv[:, 1] / long], 1)


def feet(b):
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        at = .10 + .022 * i
        g = rnd(sx, sy)
        p = lambda z: vec(sx * lean(z), sy * lean(z), z)  # noqa: E731
        b.log(p(-.25), p(LOW + .35), .43, 0, (), "wall", "wornlog", at=at, n=9, cap="b", wobble=.04)
        for k, (ax, ay) in enumerate(((1, 0), (0, 1))):            # the two braces, to the middle of the sides next to it
            foot = vec(sx * (FOOT + (.02 if ax else .06)), sy * (FOOT + (.02 if ay else .06)), -.2)      # out of the bundle it parts from the post
            head = vec(sx * (1.15 if ax else 3.0), sy * (1.15 if ay else 3.0), 6.46 if ax else 6.62)      # into its beam (frame())
            b.log(foot, head, .27, 0, (), "wall", "wornlog", at=at + .10 + .008 * k, n=7, thin=.80)
        for k in range(5):                                         # short split logs round the foot, uneven at the top
            a = math.atan2(sy, sx) + (k - 2) * .62
            q = vec(sx * (FOOT - .12) + math.cos(a) * .50, sy * (FOOT - .12) + math.sin(a) * .50, -.15)
            b.log(q, q + vec(-math.cos(a) * .10, -math.sin(a) * .10, g.uniform(.80, 1.25) + .15), g.uniform(.17, .24), 0, (), "wall",
                  "log" if k % 2 else "wornlog", at=at + .125 + .004 * k, n=6)
        c = p(1.75) - vec(sx * .14, sy * .14, 0)
        turns = b.rope(c, UP, .69, 4, .17, 10)                     # seen from within too: between the logs one looks into the ring
        within = [Face([lo.co[1], lo.co[0], up.co[3], up.co[2]], [lo.uv[1], lo.uv[0], lo.uv[0] + (0, .5), lo.uv[1] + (0, .5)], None, "rope") for lo, up in zip(turns[:10], turns[20:30])]
        b.put("rope", turns + within, "wall", at + .15)


def frame(b, z, out, at, r=.21):
    """Four beams on which a platform lies, their ends past the corners."""
    for i, s in enumerate(SIDES):
        h = z - .32 - (.0 if i % 2 else .16)
        b.log(on(s, -out - .42, out, h), on(s, out + .42, out, h), r, 0, (), "wall", "wornlog", at=at + .008 * i, n=7, thin=.95)


def planks(b, z, half, at, hole=0.0):
    """Split boards from side to side, none like the next; hole: half the opening in the middle."""
    n = 11
    w = 2 * half / n
    for i in range(n):
        x = -half + w * (i + .5)
        g = rnd(x, z)
        cuts = [-half, g.uniform(-.5, .5) * half, half] if not hole or abs(x) > hole + w * .4 else [-half, -hole - .05, hole + .05, half]
        parts = list(zip(cuts, cuts[1:]))
        if len(parts) == 3:
            parts.pop(1)
        for k, (y0, y1) in enumerate(parts):
            d = g.uniform(-.05, .05, 4)
            h = z - .07 + g.uniform(-.035, .035)
            y0, y1 = y0 + (d[0] if k == 0 else .012), y1 + (d[1] if k == len(parts) - 1 else -.012)
            b.beam("board", (x + d[2] * .3, y0, h), (x + d[3] * .3, y1, h + g.uniform(-.02, .02)), w * g.uniform(.955, .995), .15,
                   across=(1, 0, 0), phase="wall", solid=False).at = at + .0055 * (i + .4 * k)


def posts(b):
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        p = lambda z: vec(sx * lean(z), sy * lean(z), z)  # noqa: E731
        z0 = LOW - .25
        q = b.log(p(z0), p(TALL), .41, 1.55, ((.62, 3), (12.25 - z0, 4)), "wall", at=.47 + .012 * i, n=9, wobble=.04, cap="", mat="wornlog")
        pale_tip(q)
    for i, (s, x, r, tip) in enumerate((("front", -1.42, .27, 13.6), ("front", 1.42, .27, 13.6), ("left", 0, .25, 14.2), ("right", 0, .25, 14.2), ("back", 0, .33, 15.0))):
        z0, z1 = LOW - .5, tip - 1.45
        q = b.log(on(s, x, 2.80, z0), on(s, x, 2.80, z1), r, 1.45, ((.62, 2), (12.3 - z0, 3)), "wall", at=.512 + .006 * i, n=8, wobble=.05, cap="", mat="wornlog")
        pale_tip(q)


def ladder(b):
    a, c = vec(0, 1.15, LOW - .02), vec(0, .15, TOP + .75)
    for i, e in enumerate((-.52, .52)):
        b.log(a + (e, 0, 0), c + (e * .9, 0, 0), .105, 0, (), "wall", "wornlog", at=.735 + .004 * i, n=6)
    for i in range(8):
        p = a + (c - a) * (i + .55) / 8.4
        b.log(p - (.74, .06, .02 * (-1) ** i), p + (.74, -.06, .02 * (-1) ** i), .10, 0, (), "wall", "wornlog", at=.745 + .003 * i, n=5)


def rails(b):
    k = 0
    for s in ("back", "left", "right", "front"):
        for z, r in ((12.2, .15), (13.05, .13)):
            if s == "front" and z > 12.5:
                continue
            d = .06 * (-1) ** k
            q = lean(z) + .02
            b.log(on(s, -q - .25, 2.80, z + d), on(s, q + .25, 2.80, z - d), r, 0, (), "wall", "pole" if k % 3 != 1 else "wornlog", at=.765 + .008 * k, n=6)
            k += 1


def disc(c, out, up=UP):
    o = unit(out)
    s = unit(np.cross(up, o))
    return np.asarray(c, float), o, s, np.cross(o, s)


def iron_work(c, o, s, u, r, boss, n, turn=0.0, studs=0):
    """Rusty rim with a thickness and studs, and a boss: faces before the board of a shield."""
    a = turn + np.arange(n) * math.tau / n
    ring = lambda q, h: c + np.cos(a)[:, None] * s * q + np.sin(a)[:, None] * u * q + o * h  # noqa: E731
    outer, inner, back = ring(r, .07), ring(r * .83, .088), ring(r, -.05)
    faces = []
    for i in range(n):
        j = (i + 1) % n
        e = unit(ring(r, 0)[i] + ring(r, 0)[j] - 2 * c)
        faces.append(Face([outer[i], outer[j], inner[j], inner[i]], [(.3 * i, 0), (.3 * i + .3, 0), (.3 * i + .27, .17), (.3 * i + .03, .17)], None, "rust"))
        faces.append(Face([back[i], back[j], outer[j], outer[i]], [(.3 * i, .2), (.3 * i + .3, .2), (.3 * i + .3, .32), (.3 * i, .32)], [e] * 4, "rust"))
    if studs:
        for e in turn + (np.arange(studs) + .5) * math.tau / studs:
            q = c + (math.cos(e) * s + math.sin(e) * u) * r * .92 + o * .09
            d = (math.cos(e) * s + math.sin(e) * u) * .062, (math.cos(e) * u - math.sin(e) * s) * .062
            four = [q + d[0], q + d[1], q - d[0], q - d[1]]
            faces += [Face([four[k], four[(k + 1) % 4], q + o * .06], [(0, 0), (.1, 0), (.05, .1)], None, "iron") for k in range(4)]
    m = 8
    a = turn + np.arange(m) * math.tau / m
    low, mid, top = ring_of(c, a, s, u, boss, o * .12), ring_of(c, a, s, u, boss * .66, o * (.12 + boss * .52)), c + o * (.12 + boss * .72)
    for i in range(m):
        j = (i + 1) % m
        no = [unit(q - c + o * h) for q, h in ((low[i], .1), (low[j], .1), (mid[j], .3), (mid[i], .3))]
        uv = [(.2 * i, 0), (.2 * i + .2, 0), (.2 * i + .17, .2), (.2 * i + .03, .2)]
        faces.append(Face([low[i], low[j], mid[j], mid[i]], uv, no, "iron"))
        faces.append(Face([mid[i], mid[j], top], [uv[3], uv[2], (.2 * i + .1, .36)], [no[3], no[2], o], "iron"))
    return faces, inner


def ring_of(c, a, s, u, q, h):
    return c + np.cos(a)[:, None] * s * q + np.sin(a)[:, None] * u * q + h


def boards_behind(c, o, s, u, r, n):
    a = np.arange(n) * math.tau / n
    back = ring_of(c, a, s, u, r, -o * .05)[::-1]
    return Face(back, np.stack([(back - c) @ s, (back - c) @ u], 1), None, "wornlog")


def old_shield(b, c, out, r, at, n=16):
    """A round shield of a beaten enemy, pale and black paint worn off, as on the approved sides: its two drawings are cut out of them."""
    c, o, s, u = disc(c, out)
    g = rnd(*c, r)
    turn = g.uniform(0, math.tau)
    faces = [f for f in iron_work(c, o, s, u, r, r * .27, n)[0] if f.mat == "iron"]
    a = np.arange(n) * math.tau / n
    on_it = np.stack([.5 + .49 * np.cos(a + turn), .5 + .49 * np.sin(a + turn)], 1)
    edge, high, back = ring_of(c, a, s, u, r, o * .06), ring_of(c, a, s, u, r * .80, o * .13), ring_of(c, a, s, u, r, -o * .05)
    mat = f"oldshield{1 + int(g.integers(0, 2))}"
    for i in range(n):
        j = (i + 1) % n
        q = [(on_it[k] - .5) * h + .5 for k, h in ((i, 1), (j, 1), (j, .80), (i, .80))]
        faces.append(Face([edge[i], edge[j], high[j], high[i]], q, [unit(o + .5 * unit(edge[k] - c)) for k in (i, j)] + [o, o], mat))
        faces.append(Face([high[i], high[j], c + o * .15], [q[3], q[2], (.5, .5)], [o] * 3, mat))
        faces.append(Face([back[i], back[j], edge[j], edge[i]], [(.3 * i, .2), (.3 * i + .3, .2), (.3 * i + .3, .32), (.3 * i, .32)], [unit(edge[k] - c) for k in (i, j, j, i)], "rust"))
    faces.append(boards_behind(c, o, s, u, r, n))
    return b.put("wornlog", faces, "ware", at)


def horde_shield(b, c, out, r, at):
    """The shield with the sign of the kit, behind the rim and the broad iron boss of the sheet."""
    p = b.shield(c, out, r * .97, at=at, n=16)
    c, o, s, u = disc(c, out)
    p.faces = [f for f in p.faces if f.mat != "darklog"] + iron_work(c, o, s, u, r, r * .36, 16, studs=10)[0] + [boards_behind(c, o, s, u, r, 16)]
    return p


def shields(b):
    k = 0
    for s in ("right", "back", "left"):
        for x in (-1.88, 0, 1.88):
            old_shield(b, on(s, x + .05 * math.sin(k * 2.1), 3.32 + (.12 if x else .0), 10.75 + .06 * math.sin(k * 1.7)), on(s, .10 * x, 1, -.05), .98, .880 + .003 * k)
            old_shield(b, on(s, x - .05 * math.sin(k * 1.3), 3.56 + (.12 if x else .0), 6.25 + .06 * math.cos(k * 1.9)), on(s, .10 * x, 1, -.05), 1.0, .946 + .003 * k)
            k += 1
    for i, x in enumerate((-2.38, 2.38, -1.22, 1.22)):
        old_shield(b, on("front", x, 3.32 + (.14 if i > 1 else 0), 10.75 - (.07 if i > 1 else 0)), on("front", .06 * x, 1, -.05), .95, .908 + .003 * i)
    for i, x in enumerate((-1.92, 0, 1.92)):
        horde_shield(b, on("front", x, 3.56 + (.12 if i == 1 else 0), 6.25), on("front", .05 * x, 1, -.04), 1.10, .974 + .004 * i)


def skull(b, c, size, at):
    """The ox head of the kit with two ivory horns: out from the corners of the brow, then up. Their roots are dark."""
    p = b.skull(c, (0, -1, 0), size, at=at, ox=True)
    c = np.asarray(c, float)
    for e in (-1, 1):
        h = b.horn(c + vec(e * .15, .03, .41) * size, c + vec(e * .84, -.14, .98) * size, .135 * size, vec(e * .30, 0, -.21) * size, 9, 8, at=at + .002, sink=.0)
        b.pieces.remove(h)
        p.faces = p.faces + h.faces
    return p


def ruin(level=1):
    """What is left of a destroyed tower (kit/ruin.py): four broken feet in their rope, the posts and boards across each other, shields and the skull."""
    b = Building("GoblinTower")
    for i, ((sx, sy), high) in enumerate(zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), (2.5, 1.5, 3.3, 2.0))):
        g = rnd(sx, sy, 3)
        p = lambda z: vec(sx * lean(z), sy * lean(z), z)  # noqa: E731
        b.log(p(-.25), p(high), .43, .22, (), "wall", "wornlog", n=9, wobble=.04)
        for ax, ay in ((1, 0), (0, 1)):
            foot, h = vec(sx * (FOOT + .04), sy * (FOOT + .04), -.2), g.uniform(1.5, 2.9)
            b.log(foot, foot + vec(-sx * .32 * h * ax, -sy * .32 * h * ay, h), .27, .12, (), "wall", "wornlog", n=7, thin=.9)
        for k in range(5):
            a = math.atan2(sy, sx) + (k - 2) * .62
            q = vec(sx * (FOOT - .12) + math.cos(a) * .50, sy * (FOOT - .12) + math.sin(a) * .50, -.15)
            b.log(q, q + vec(-math.cos(a) * .10, -math.sin(a) * .10, g.uniform(.95, 1.6)), g.uniform(.17, .24), 0, (), "wall", "log" if k % 2 else "wornlog", n=6)
        b.rope(p(.85) - vec(sx * .20, sy * .20, 0), UP, .64, 4, .17, 10)

    def lying(x, y, z, turn, up, long, r, mat="wornlog", tip=0.0, ropes=(), pale=False):
        t, u = math.radians(turn), math.radians(up)
        d = vec(math.cos(t) * math.cos(u), math.sin(t) * math.cos(u), math.sin(u))
        q = b.log(vec(x, y, z) - d * long / 2, vec(x, y, z) + d * long / 2, r, tip, ropes, "wall", mat, n=8 if r > .3 else 6, cap="b" if pale else "ab")
        if pale:
            pale_tip(q)

    for x, y, z, turn, up, long, r, pale in ((-.4, .3, .55, 24, 3, 6.4, .41, True), (.9, -.9, 1.05, 128, 8, 6.0, .41, True), (.2, 1.5, 1.45, -38, 10, 5.6, .41, True),
                                             (-1.5, -1.2, .80, 78, 6, 5.0, .31, True), (1.9, .9, .60, 100, 4, 4.8, .31, True), (-.2, -.2, 1.90, 170, 9, 5.2, .31, True),
                                             (0, -3.1, .30, 4, 1, 5.0, .27, False), (-3.0, .4, .32, 95, 2, 4.4, .27, False), (1.4, 2.7, .75, 12, 8, 4.6, .22, False), (-.9, 2.1, 1.0, 62, 12, 4.2, .22, False)):
        lying(x, y, z, turn, up, long, r, "wornlog", 1.5 if pale else 0, ((long * .62, 3),) if pale and r > .4 else (), pale)
    for i in range(22):                                            # boards of the platforms, one over the other
        g = rnd(i, 91)
        a, q = g.uniform(0, math.tau), 3.1 * math.sqrt(g.uniform(.02, 1))
        c, t, u = vec(math.cos(a) * q, math.sin(a) * q, .16 + .95 * (1 - q / 3.3) + .035 * i), g.uniform(0, math.pi), g.uniform(-.20, .20)
        d = vec(math.cos(t) * math.cos(u), math.sin(t) * math.cos(u), math.sin(u)) * g.uniform(.8, 1.7)
        b.beam("plank", c - d, c + d, g.uniform(.44, .60), .12, None, "wall")
    for i, (x, y, z, ox, oy, oz) in enumerate(((-2.0, -2.6, .75, -.25, -.55, .8), (2.6, -.6, .95, .5, -.2, .85), (-2.6, 1.7, .85, -.5, .3, .8), (.8, 2.9, .95, .1, .5, .85), (3.0, 2.0, .62, .4, .2, .9), (-3.9, -.9, .12, -.05, -.03, 1))):
        old_shield(b, (x, y, z), (ox, oy, oz), .98, None)
    horde_shield(b, (.4, -2.9, .95), (.05, -.62, .78), 1.10, None)
    horde_shield(b, (2.3, -3.6, .16), (.04, -.06, 1), 1.10, None)
    skull(b, (-.75, -1.75, 2.35), 1.7, 0)
    return b


def earth(b):
    """What is there only during the work: dug earth and wedge stones at the feet. (piece, from, to)"""
    q, out = Building("earth"), []
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        c = np.array((sx * (FOOT - .1), sy * (FOOT - .1)))
        ring = [c + np.array((math.cos(a), math.sin(a))) * r for a, r in zip(np.arange(9) * math.tau / 9, rnd(sx, sy, 3).uniform(1.25, 1.55, 9))]
        q.heap(ring, .42, .5, hours=(0, .012), rough=.06)
        for k in range(7):
            a = k * math.tau / 7 + .3 * i
            s = rnd(sx, sy, k).uniform(.24, .38)
            q.stone((*(c + np.array((math.cos(a), math.sin(a))) * 1.22), .12), (s, s * .85, s * 1.5), n=5, at=.05)
        out += [(p, .025 + .012 * i + p.at, .875 + .006 * i, "ground" if p.mat == "mound" else "stone") for p in q.pieces]
        q.pieces.clear()
    return [(p, a, e) for p, a, e, _ in out]


def stock(at, wall=None):
    """Logs, split boards and shields laid out in front, each kind for itself; used up as the work goes on."""
    q, out = Building("stock"), []
    x, y = -4.6, -7.6
    for r, m in enumerate((5, 4, 3)):
        for c in range(m):
            g = rnd(r, c, 7)
            e = g.uniform(-.2, .2, 2)
            q.log((x + e[0], y + c * .62 + r * .31, .30 + r * .52), (x + 5.0 + e[1], y + c * .62 + r * .31, .30 + r * .52), .29, 0, (), n=7)
    out += [(p, .03 + .002 * i, .10 + .44 * (11 - i) / 12) for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    for r in range(5):
        for c in range(3):
            g = rnd(r, c, 8)
            q.beam("board", (x + 5.5 + g.uniform(-.1, .1), y + .3 + c * .60, .08 + r * .152), (x + 8.2 + g.uniform(-.1, .1), y + .3 + c * .60, .08 + r * .152), .54, .15, across=(0, 1, 0))
    out += [(p, .05 + .002 * i, .395 + .34 * (14 - i) / 15) for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    x, y = x + 3.75, y + .85
    q.log((-2.35, y + 2.9, .95), (2.35, y + 2.9, 1.0), .10, mat="wornlog", n=5)          # a rack for the shields, between the feet
    for e in (-2.15, 2.15):
        for d in (-.5, .5):
            q.log((e, y + 2.9 + d, -.05), (e, y + 2.9 - d * .15, 1.2), .08, mat="wornlog", n=5)
    out += [(p, .06 + .002 * i, .950) for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    for i, at_ in enumerate((-1.52, 0, 1.52)):                     # side by side, that of the Horde in the middle
        horde_shield(q, (at_, y + 2.42, .80), (0, -1, .32), .75, None) if i == 1 else old_shield(q, (at_, y + 2.42, .80), (0, -1, .32), .74, None, 12)
    out += [(p, .07 + .002 * i, .88 + .025 * i) for i, p in enumerate(q.pieces)]
    return out


def make(level):
    b = Building("GoblinTower")
    b.smoke = None
    feet(b)
    frame(b, LOW, 3.02, .315)
    for x in (-1.0, 1.0):
        b.log((x, -3.15, LOW - .32), (x, 3.15, LOW - .32), .17, 0, (), "wall", "wornlog", at=.345, n=6)
    planks(b, LOW, 3.22, .350)
    posts(b)
    frame(b, TOP, 2.86, .585, .19)
    for x in (-HATCH - .14, HATCH + .14):
        b.log((x, -3.0, TOP - .32), (x, 3.0, TOP - .32), .15, 0, (), "wall", "wornlog", at=.622, n=6)
    for y in (-HATCH - .1, HATCH + .1):
        b.beam("board", (-HATCH - .2, y, TOP - .17), (HATCH + .2, y, TOP - .17), .2, .34, phase="wall", across=(0, 1, 0), solid=False).at = .625
    planks(b, TOP, 3.0, .630, HATCH)
    ladder(b)
    rails(b)
    shields(b)
    skull(b, (0, -3.80, 11.22), 1.90, .928)
    b.scaffolds = [(4.65, -2.6, 4.65, 4.65, 0, (4.8, 9.2), False), (4.65, 4.65, -4.65, 4.65, 0, (4.8, 9.2), False), (-4.65, 4.65, -4.65, -2.6, 0, (4.8, 9.2), True)]
    b.while_working = earth(b)
    b.stock = stock
    # mast, hook, height of the head; where each of its eight loads is set down, and how high it swings in over what stands by then
    b.crane = dict(at=(7.3, -1.2), hook=(0, -1.75), head=17.6, cargo="logs", put=(.1, .1, .1, LOW + .15, LOW + .15, LOW + .15, TOP + .15, TOP + .15), over=(8.2, 8.2, 8.2, 11.6, 15.0, 15.0, 15.0, 15.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sorted((sx * 2.55, sx * 3.85)), sorted((sy * 2.55, sy * 3.85))
            b.hull(x, y, (0, 6.8))
    b.hull((-3.6, 3.6), (-3.6, 3.6), (5.2, 14.0))
    return b
