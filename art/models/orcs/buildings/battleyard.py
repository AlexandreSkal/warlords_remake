"""The Battleyard (BABY), T684. Metres of the model, twice those of the match.

After the approved sheet (`content/art/orcs/battleyard/concept/character`): a squat round tower of mud brick under a dome of straw with horns,
and beside it a long yard under a grid of logs. Built along X, then turned by TURN: on its plot of 8 x 7 cells it stands across, tower at the
front left and yard to the back right, as in WBC2 and as the footprint of `content/balance/buildings/orcs.json` says."""
import math

import numpy as np

import round as rd
from kit import UP, Building, Face, halves, tube, unit, vec

TURN = 35
TO = (-.18, -.36)     # to the middle of its plot after the turn
C = (-4.1, 0.0)                       # the axis of the tower
WALL, EAVE = 6.7, 6.75                # top of the tower wall, edge of the straw
X0, X1, Y0, Y1, YARD = -2.6, 7.6, -3.0, 3.4, 4.65
LOG = .34
ALONG = (-1.35, .42, 2.19, 3.96, 5.73, 7.30)      # the logs across the yard
ACROSS = (-2.80, -.75, 1.25, 3.18)                # those along it


def radius(z):
    return 3.95 - .62 * min(1, z / 6.7) ** .8


def tower_hour(z):
    return float(np.interp(z, (0, .9, 6.3), (.24, .315, .49)))


def yard_hour(z):
    return float(np.interp(z, (0, .9, 1.8, 2.7, 4.5), (.255, .335, .45, .575, .63)))


def spot(deg, z, off=0.0):
    a = math.radians(deg)
    r = radius(z) + off
    return vec(C[0] + math.cos(a) * r, C[1] + math.sin(a) * r, z), vec(math.cos(a), math.sin(a), 0)


def hour(b, first, t):
    """Every piece since `first` comes at t."""
    for i, p in enumerate(b.pieces[first:]):
        p.at = t + .0008 * i


def window(b, p, out, wide, high, t, stand=.2, bars=0):
    k = len(b.pieces)
    b.opening(p, out, wide, high, stand=stand, bars=bars)
    p, o = np.asarray(p, float), unit(out)
    s = np.cross(UP, o)
    if bars:                                                    # from inside the open yard the hole is as dark
        for q in b.pieces[k:]:
            if q.mat == "void":
                q.faces += [rd.behind(f) for f in list(q.faces)]
    if bars:                                                    # one bar across, and a sill of stone
        for h in (.36, .70):
            q = p + o * stand * .68 + UP * high * h
            b.log(q - s * wide / 2, q + s * wide / 2, .045, phase="trim", n=4, cap="", mat="iron")
    hour(b, k, t)


def door(b):
    """The arched door of raw planks under its blue board."""
    k, y, r, high = len(b.pieces), C[1] - 4.12, 1.32, 4.15
    x0 = C[0] + .15
    b.door((x0, y + .30, 0), (0, -1, 0), 2 * r, high, "daub", .40, True, False)
    b.door((x0, y + .85, 0), (0, -1, 0), 2 * r, high, "daub", .40, True, False)     # as deep as the round wall falls back
    hour(b, k, .375)                                            # the arch stands before the courses go over it
    k = len(b.pieces)
    wide = 2 * r / 5
    for i in range(5):                                          # five planks, no two alike, cut to the arch
        a, c = -r + i * wide + .01, -r + (i + 1) * wide - .01
        top = [high - r + math.sqrt(max(.02, r * r - min(abs(e), r) ** 2)) - .03 for e in (a, c)]
        d = y + .16 - .05 * (i % 2)
        lean = .008 * (-1) ** i
        ring = [(x0 + a, d, .12), (x0 + c, d, .12), (x0 + c + lean, d, top[1]), (x0 + a + lean, d, top[0])]
        b.slab("pole", ring, .16, "trim", along=(0, 0, 1), solid=False)
    arch = [(x0 - r, 0), (x0 + r, 0)] + [(x0 + r * math.cos(e), high - r + r * math.sin(e)) for e in np.arange(9) * math.pi / 8]
    b.put("void", [Face([(x, y + .26, z) for x, z in arch], [(.1 + .3 * (x - x0 + r), .2 * z) for x, z in arch], None, "void")], "trim")   # dark between the planks
    for z in (1.15, 3.0):                                       # two bands of iron with nails
        b.beam("iron", (x0 - r - .02, y + .06, z), (x0 + r + .02, y + .04, z + .05), .24, .08, across=UP, phase="trim", solid=False)
        for i in range(5):
            b.box("iron", (x0 - r + (i + .5) * wide - .05, x0 - r + (i + .5) * wide + .05), (y - .06, y + .02), (z - .03, z + .09), "trim", top=.02, solid=False)
    ring = np.array([(x0 + .82 + .17 * math.cos(a), y + .0, 1.98 + .2 * math.sin(a)) for a in np.arange(9) * math.tau / 8])
    b.put("iron", rd.ring_tube(ring + (0, -.02, 0), .035, 4, "iron"), "trim")
    b.box("stone", (x0 - r - .45, x0 + r + .5), (y - .42, y + .6), (-.1, .14), "trim", top=.06, solid=False)   # the step
    hour(b, k, .795)
    k = len(b.pieces)
    for e in (-1, 1):                                           # the board hangs between two log ends
        rd.log_end(b, (x0 + e * 1.62, C[1] - radius(5.1) + .10, 5.05 + .05 * e), (.12 * e, -1, 0), .80, .56, .6)
    a, c = vec(x0 - 1.42, C[1] - radius(5) - .30, 5.0), vec(x0 + 1.42, C[1] - radius(5) - .34, 5.14)
    for z in (-.27, .27):
        p = b.beam("blue", a + UP * z, c + UP * z, .52, .11, across=UP, phase="trim", solid=False)
        for f in p.faces:
            f.uv = f.uv[:, ::-1] + (0, .4 * z)                  # its boards lie level
    hour(b, k, .86)


def tower(b):
    first = len(b.pieces)
    rd.round_wall(b, C, radius, 0, WALL, at=tower_hour, gap=(-109.5, -66, 3.6))
    ring = [(C[0] + math.cos(t) * 1, math.sin(t)) for t in np.radians(np.arange(-64, 251, 15))]
    for z in np.arange(.9, 6.4, .9):
        r = radius(z) - .04
        rd.edge_bricks(b, [(C[0] + (x - C[0]) * r, y * r) for x, y in ring], z, tower_hour(z - .9) + .004)
    walls = b.pieces[first:]
    door(b)
    a = np.arange(16) * math.tau / 16                           # trodden earth inside
    q = np.stack([C[0] + np.cos(a) * 3.8, C[1] + np.sin(a) * 3.8, 0 * a + .08], 1)
    b.put("earth", [Face(q, q[:, :2], None, "earth")], "base", .145)
    # small windows under the straw and slits in the wall
    for d in (-122, -72, -30, 18, 150, 100):
        p, o = spot(d, 5.72, -.02)
        rd.pierce(b, walls, p, o, .52, .60)
        window(b, p, o, .52, .60, .505, .08)                    # its frame as soon as the course over it stands
    for d in (-138, -42, 172, 122):
        p, o = spot(d, 3.05, -.02)
        rd.pierce(b, walls, p, o, .34, .95)
        window(b, p, o, .34, .95, .445, .07)
    # squared logs that stick out under the roof, and a few lower ones
    k = len(b.pieces)
    for d in (-140, -106, -50, -8, 36, 78, 124, 170, 205):
        p, o = spot(d, 6.42)
        rd.log_end(b, p, o, .78, .50)
    for d in (-133, 188, 122):
        p, o = spot(d, 5.05)
        rd.log_end(b, p, o, .62, .48)
    hour(b, k, .52)
    # bare rafters of the dome, seen while it is built
    for i in range(12):
        a = i * math.tau / 12
        d = vec(math.cos(a), math.sin(a), 0)
        path = [vec(*C, z) + d * r for z, r in ((6.72, 3.06), (7.95, 2.72), (9.1, 1.95), (10.35, .22))]
        b.put("pole", tube(path, [.12, .11, .10, .08], 5, "pole", 2.9, cap="ab", cap_mat="logend"), "frame", .525 + .002 * i)
    for z, r in ((7.7, 2.80), (9.0, 2.03)):
        t = np.arange(17) * math.tau / 16
        b.put("rope", rd.ring_tube(np.stack([C[0] + np.cos(t) * r, C[1] + np.sin(t) * r, 0 * t + z], 1), .07, 4, "rope"), "frame", .548)
    rd.straw_dome(b, C, [(EAVE, 3.80), (7.95, 3.28), (9.05, 2.48), (9.95, 1.55), (10.55, .62)])
    # horns: one out of the crown, three out of the straw, small ones along the edge
    k = len(b.pieces)
    top = vec(*C, 10.25)
    b.horn(top, top + (.42, -.05, 2.55), .56, (-.30, 0, .1), 9, 6)
    for d, long in ((180, 1.0), (8, 1.0), (84, .95)):
        a = math.radians(d)
        o = vec(math.cos(a), math.sin(a), 0)
        root = vec(*C, 7.95) + o * 2.75
        b.horn(root, root + (o * 1.45 + UP * 2.35) * long, .44, o * .42 - UP * .30, 8, 6)
    for d, long in ((-158, 1.25), (-124, .8), (-103, .62), (-44, 1.05), (38, .75), (128, .8), (152, .9)):
        a = math.radians(d)
        o = vec(math.cos(a), math.sin(a), 0)
        root = vec(*C, 6.95) + o * 3.45
        b.horn(root, root + (o * 1.25 + UP * .95) * long, .36, (o * .25 - UP * .28) * long, 7, 4)
    hour(b, k, .845)


def yard(b):
    k = len(b.pieces)
    for a, c in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1))):
        first = len(b.pieces)
        b.masonry(a, c, 0, YARD, high=.9, bump=.13, step=1.25)
        for p in b.pieces[first:]:
            p.at = yard_hour(round(p.low() / .9) * .9)
        for z in np.arange(.9, 4.4, .9):
            rd.edge_bricks(b, (a, c), z, yard_hour(z - .9) + .004)
    walls = b.pieces[k:]
    for x in (1.0, 3.75, 6.5):
        for y, o in ((Y0, -1), (Y1, 1)):
            rd.pierce(b, walls, (x, y, 2.05), (0, o, 0), 1.05, 1.15)
    for p in b.pieces[k:]:
        rd.daubed(p)
    x, y = X1 - .2, (Y0 + .2, Y1 - .2)
    b.box("earth", (X0, x), y, (-.1, .10), "base", solid=False).at = .15
    for x in (1.0, 3.75, 6.5):                                   # three barred windows on each long side
        for y, o in ((Y0, -1), (Y1, 1)):
            window(b, (x, y, 2.05), (0, o, 0), 1.05, 1.15, .665, .17, 3)
    # posts at the far corners, tied to the wall
    for i, y in enumerate((Y0 - .05, Y1 + .05)):
        b.log((X1 + .18, y, -.2), (X1 + .18, y, YARD + .02), .30, 0, (), "wall", mat="darklog", at=.20 + .01 * i, more=[
            f for z in (.95, 2.9) for f in rope(b, vec(X1 + .18, y, z), UP, .30)])
    # the grid
    k, z = len(b.pieces), YARD + LOG * .82
    for i, y in enumerate(ACROSS):
        edge = i in (0, 3)
        x = C[0] + math.sqrt(max(0, radius(z) ** 2 - y ** 2)) - .25
        b.log((X1 + .45, y, z), (x, y, z + .02), LOG if edge else LOG * .90, 0, (), "top", mat="pole", n=9)
    hour(b, k, .68)
    k = len(b.pieces)
    for i, x in enumerate(ALONG):
        d = abs(x - C[0])
        if d > radius(z) + .1:
            edge = i == len(ALONG) - 1
            b.log((x, Y0 - .44, z + .20), (x, Y1 + .42, z + .22), LOG * (.96 if edge else .88), 0, (), "top", mat="pole", n=9)
        else:                                                    # cut off where the tower stands
            far = math.sqrt(radius(z) ** 2 - d ** 2) - .25
            for y, e in ((Y0 - .44, -far), (Y1 + .42, far)):
                b.log((x, y, z + .20), (x, e, z + .22), LOG * .88, 0, (), "top", mat="pole", n=9)
    hour(b, k, .705)
    k = len(b.pieces)
    for i, x in enumerate(ALONG):
        for y in ACROSS:
            if math.hypot(x - C[0], y - C[1]) < radius(z) + .28:
                continue
            for d, off in (((1, .16, 0), .62), ((-.16, 1, 0), .66)):   # rope over the crossing, both ways
                b.put("redrope", rope(b, vec(x, y, z + .10), d, LOG * 1.22), "top")
            rd.knob(b, (x, y, z + .20 + LOG * .72), (1, .3, 0), .27)
    hour(b, k, .74)


def rope(b, c, d, r):
    """Red windings; closed at their ends, for on a crossing one sees into them between the two logs."""
    faces, c = b.rope(c, d, r, 3, .15, 9), np.asarray(c, float)
    for f in faces:
        f.mat = "redrope"
        q = f.co - c
        far = np.linalg.norm(q - np.outer(q @ unit(d), unit(d)), axis=1)
        f.co[far < r * .99] = (c + np.outer(q @ unit(d), unit(d)) + (q - np.outer(q @ unit(d), unit(d))) * .3)[far < r * .99]
    return faces


def foot(b):
    """Rubble and earth thrown against the foot of all walls: a low bank, and stones of every size half sunk in it."""
    g = np.random.default_rng(684)
    k, line = len(b.pieces), []                                  # (place on the wall, its outside), walked round the house
    for a in np.arange(-62, -334, -9.5):                         # the tower from the right of its door round to the left, clockwise from above
        line.append(spot(a, 0, .02))
    line = [q for q in line if not (q[0][0] > X0 + .4 and Y0 - .2 < q[0][1] < Y1 + .2)]
    round_ = [q for q in line if not (abs(q[0][0] - C[0] - .15) < 1.7 and q[0][1] < 0)]
    n = len(round_)
    left = [q for q in round_ if q[0][1] > Y1 or q[0][0] < C[0]]
    right = [q for q in round_ if q[0][1] < 0 and q[0][0] > C[0]]
    ends = [(vec(x, Y0, 0), vec(0, -1, 0)) for x in np.arange(X0 + 1.3, X1 + .1, 1.05)] + [(vec(X1 + .05, Y0, 0), unit((1, -1, 0)))]
    ends += [(vec(X1, y, 0), vec(1, 0, 0)) for y in np.arange(Y0 + .9, Y1 - .4, 1.05)] + [(vec(X1 + .05, Y1, 0), unit((1, 1, 0)))]
    ends += [(vec(x, Y1, 0), vec(0, 1, 0)) for x in np.arange(X1 - .9, X0 + .9, -1.05)]
    for run in (right[::-1] + ends, left):
        if len(run) < 2:
            continue
        if run is left:                                          # against the clock, like the other
            run = sorted(left, key=lambda q: -((math.degrees(math.atan2(q[0][1], q[0][0] - C[0])) + 100) % 360))[::-1]
        out, high, faces = g.uniform(.30, .62, len(run)), g.uniform(.28, .62, len(run)), []
        out[0] = out[-1] = .12
        long = np.concatenate([[0], np.cumsum([np.linalg.norm(p[0] - q[0]) for p, q in zip(run, run[1:])])])
        for i in range(len(run) - 1):
            (p, o), (q, e) = run[i], run[i + 1]
            co = [p + o * out[i] - UP * .05, q + e * out[i + 1] - UP * .05, q - e * .08 + UP * high[i + 1], p - o * .08 + UP * high[i]]
            uv = [(long[i], 0), (long[i + 1], 0), (long[i + 1], .8), (long[i], .8)]
            faces += halves(Face(co, uv, None, "mound"))
            co = [co[3], co[2], q - e * .62 - UP * .02, p - o * .62 - UP * .02]     # its inner side, seen until the walls stand
            faces += halves(Face(co, [uv[3], uv[2], (long[i + 1], 1.6), (long[i], 1.6)], None, "mound"))
        b.put("mound", faces, "base", .10)
        t = .1
        while t < long[-1] - .1:
            i = int(np.searchsorted(long, t)) - 1
            m = (t - long[i]) / (long[i + 1] - long[i])
            p, o = run[i][0] * (1 - m) + run[i + 1][0] * m, unit(run[i][1] * (1 - m) + run[i + 1][1] * m)
            s = float(np.clip(g.lognormal(-1.28, .42), .14, .56))
            b.stone(p + o * g.uniform(.10, .48) - UP * s * .35, (s * g.uniform(1, 1.5), s * g.uniform(.8, 1.1), s * g.uniform(1.0, 1.5)), "mound" if g.random() < .4 else "stone", n=5)
            t += s * g.uniform(1.1, 2.3)
    n = len(b.pieces) - k
    for i, p in enumerate(b.pieces[k:]):
        p.at = .05 + .15 * i / n


def make(level):
    b = Building("Battleyard")
    b.smoke = None
    foot(b)
    tower(b)
    yard(b)
    b.scaffolds = [(-1.0, Y0 - 1.75, X1 + .2, Y0 - 1.75, 0, (2.3,), True), (X1 + 1.0, 5.35, -9.35, 5.35, 0, (2.3, 4.6), False),
                   (-9.35, 5.35, -9.35, -4.4, 0, (2.3, 4.6), True)]
    ring = [(C[0] + 4.0 * math.cos(a), 4.0 * math.sin(a)) for a in np.arange(8) * math.tau / 8 + math.pi / 8]
    b.hulls.append([(x, y, 0) for x, y in ring] + [(C[0] + (x - C[0]) * .95, y * .95, 7.6) for x, y in ring])
    b.hulls.append([(C[0] + (x - C[0]) * .85, y * .85, 7.6) for x, y in ring] + [(C[0] + (x - C[0]) * .15, y * .15, 10.7) for x, y in ring])
    for x in ((X0, 2.6), (2.5, X1 + .5)):                        # the import asks for four shapes
        b.hull(x, (Y0 - .35, Y1 + .35), (0, YARD + .9))
    return rd.turned_about(b, TURN, TO)


def ruin(level):
    """What is left of a destroyed Battleyard: both walls broken low, the dome of straw fallen into the tower, the grid lying in the yard."""
    b, g, thick = Building("Battleyard"), np.random.default_rng(6840), .5
    foot(b)
    a = np.radians(np.linspace(-66, 250.5, 27))                  # the ring, open at the door
    top = 1.35 + .75 * np.sin(a * 2.3 + 1) + .35 * np.sin(a * 7.1) + g.uniform(-.25, .25, len(a))
    top = np.clip(top, .45, 2.6)
    top[[0, -1]] = 1.9, 1.2
    faces = []
    for a0, a1, h0, h1 in zip(a, a[1:], top, top[1:]):
        at = lambda e, h, off=0.0: vec(C[0] + math.cos(e) * (radius(h) - off), C[1] + math.sin(e) * (radius(h) - off), h)  # noqa: E731
        f = [at(a0, 0), at(a1, 0), at(a1, h1), at(a0, h0)]
        q = [at(a0, 0, thick), at(a1, 0, thick), at(a1, h1, thick), at(a0, h0, thick)]
        uv = np.array([(a0 * 3.6, 0), (a1 * 3.6, 0), (a1 * 3.6, h1), (a0 * 3.6, h0)])
        faces += [*halves(Face(f, uv, None, "daub")), *halves(Face(q[::-1], uv[::-1], None, "daub")),
                  *halves(Face([f[3], f[2], q[2], q[3]], [(a0 * 3.6, 0), (a1 * 3.6, 0), (a1 * 3.6, thick), (a0 * 3.6, thick)], None, "brick"))]
    for e, h, turn in ((a[0], top[0], 1), (a[-1], top[-1], -1)):
        f = [at(e, 0), at(e, h), at(e, h, thick), at(e, 0, thick)][::turn]
        faces.append(Face(f, [(0, 0), (0, h), (thick, h), (thick, 0)][::turn], None, "brick"))
    b.put("brick", faces)
    for s, (p, q) in enumerate((((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)))):
        high = lambda x, s=s: float(np.clip(1.3 + .8 * np.sin(x * 1.1 + s * 2) + .4 * np.sin(x * 3.7 + s), .4, 2.4))  # noqa: E731
        b.masonry(p, q, 0, high, high=.9, bump=.13, step=1.0)
    for p in b.pieces:
        rd.daubed(p)
    q = np.arange(16) * math.tau / 16
    q = np.stack([C[0] + np.cos(q) * 3.8, C[1] + np.sin(q) * 3.8, 0 * q + .08], 1)
    b.put("earth", [Face(q, q[:, :2], None, "earth")], "base")
    b.box("earth", (X0, X1 - .2), (Y0 + .2, Y1 - .2), (-.1, .10), "base", solid=False)
    rd.straw_dome(b, (C[0] - .1, C[1] + .3), [(.35, 2.95), (1.15, 2.35), (1.75, 1.45), (2.15, .5)], n=20, seed=4)    # what was the roof
    for x, y, turn, long, r in ((-4.4, .4, .9, 2.7, .52), (-7.9, -3.4, 2.4, 2.5, .42), (-1.9, -4.6, 5.7, 2.4, .42), (-6.6, 4.6, .3, 1.7, .34)):   # horns
        d = vec(math.cos(turn), math.sin(turn), 0)
        z = 2.45 if r > .5 else .36
        p = vec(x, y, z) - d * long / 2
        b.horn(p, p + d * long, r, np.cross(UP, d) * long * .16, 8, 5, "top", None, .1, .56, True)
    for x, y, z, turn, lean, long in ((.6, .4, .75, 12, 7, 5.6), (3.2, 1.4, .62, -18, 5, 6.0), (4.6, -.8, .95, 74, 9, 5.2), (2.0, -1.0, 1.30, 38, 12, 4.8), (6.0, .9, .72, 98, 4, 4.6),
                                      (3.4, .1, 1.7, -32, 14, 5.0), (3.5, -4.7, .36, 6, 0, 4.4), (8.9, 1.0, .36, 82, 0, 3.8)):      # the logs of the grid
        d = vec(math.cos(math.radians(turn)) * math.cos(math.radians(lean)), math.sin(math.radians(turn)) * math.cos(math.radians(lean)), math.sin(math.radians(lean)))
        c = vec(x, y, z)
        b.log(c - d * long / 2, c + d * long / 2, LOG * .92, 0, (), "top", mat="pole", n=8)
        b.put("redrope", rope(b, c + d * long * .28, d, LOG * 1.12), "top")
    for y, h in ((Y0 - .05, 1.7), (Y1 + .05, 2.6)):
        b.log((X1 + .18, y, -.2), (X1 + .1, y + .08, h), .30, 0, (), "wall", mat="darklog")
    p, d = vec(C[0] + .8, C[1] - 5.2, .34), unit((1, .25, .06))                                   # the blue board before the door
    for i in (-.27, .27):
        s = np.cross(UP, d) * i
        for f in b.beam("blue", p - d * 1.4 + s, p + d * 1.4 + s, .52, .11, phase="trim", solid=False).faces:
            f.uv = f.uv[:, ::-1] + (0, .4 * i)
    for i in range(34):                                                                           # lumps of the walls
        t, r = g.uniform(0, math.tau), g.uniform(.6, 1.2)
        x, y = (C[0] + math.cos(t) * 4.2 * r, C[1] + math.sin(t) * 4.2 * r) if i % 2 else (g.uniform(X0 + 1, X1 + .9), g.choice([Y0, Y1]) + g.uniform(-1.1, 1.1))
        s = g.uniform(.22, .52)
        b.stone((x, y, .02), (s * 1.3, s, s * .9), "brick", n=5)
    return rd.turned_about(b, TURN, TO)
