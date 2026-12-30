"""The Beast Pit (BABP), T685. Metres of the model, twice those of the match: 14 x 12 m, 8 m high.

After the approved sheet (`content/art/orcs/beast-pit/concept/character`). The ground of the match has no holes, so the pit is a ring wall of
earth, low in front and high behind, with the floor a little above the ground. Angles: 0 the building's left (+x), 90 behind, 270 in front."""
import math

import numpy as np

from kit import UP, Building, Face, halves, rnd, tinted, tube, unit, vec

RX, RY, MID = 5.4, 4.65, vec(0, .1, 0)               # the outer foot of the wall
FLOOR = .55
ENDS = (-116.0, 198.0)                                  # the wall runs from here to there; the ramp lies between
ROWS = (0, .25, .5, .75, 1)                             # layers of the wall, by its height
HOURS = (.09, .20, .42, .575)                            # when each comes
DENS = (124.0, 56.0)
HALF, LEGS, ARCH = 1.22, .75, 1.40                      # of a den: half its width, its straight part, the round part above
POSTS = (188, 163, 140, 114, 66, 41, 12, -22, -56)
# angle, height, radius, how far the tip leans out, how far it leans along the wall (against the clock)
HORNS = ((90, 8.15, .74, .25, 0), (102, 5.5, .42, .5, -.75), (78, 5.6, .42, .5, .7), (127, 6.75, .56, 1.0, .5), (53, 6.65, .56, 1.0, -.5),
         (151.5, 5.75, .56, 1.15, .1), (175.5, 4.9, .55, 1.0, .1), (199, 3.9, .50, .75, .15), (31, 5.7, .55, 1.1, 0), (21, 4.5, .44, .9, .1),
         (3, 5.0, .52, 1.0, .1), (-4.5, 4.3, .44, .9, -.1), (-12, 4.0, .44, .8, -.2), (-34, 4.2, .52, .85, 0), (-88, 3.05, .55, .5, -1.0), (-105.5, 3.9, .57, .15, -.1))
STUBS = ((-73, 1.9, .36), (-64, 2.0, .36), (-46, 2.25, .38), (-27, 2.2, .36))


def out(deg):
    a = math.radians(deg)
    return vec(math.cos(a), math.sin(a), 0)


BROKEN = False                                          # while ruin() works


def rim(deg):
    """Height of the wall."""
    if BROKEN:
        return .95 + .32 * math.sin(deg * .071 + 2) + .25 * math.sin(deg * .19) + .16 * math.sin(deg * .53 + 1) + .11 * math.sin(deg * 1.3)
    return 1.85 + 2.5 * ((1 + math.sin(math.radians(deg))) / 2) ** 1.25 + .05 * math.sin(deg * .21) + .04 * math.sin(deg * .47 + 1)


def spot(deg, off=0.0, z=0.0):
    """A place off metres outside the outer foot."""
    a = math.radians(deg)
    return MID + vec(math.cos(a) * (RX + off), math.sin(a) * (RY + off), z)


def lump(deg, z):
    return .12 * math.sin(deg * .17 + z * 1.9) + .10 * math.sin(deg * .41 - z * 2.7 + 1.3)


def outer(deg, z):
    t = z / rim(deg)
    return spot(deg, -.42 * t ** 1.3 + lump(deg, z) + .10 * math.sin(t * math.pi * 3) * (t < .97), z)


def inner(deg, z):
    t = z / rim(deg)
    return spot(deg, -1.62 + .30 * t + .75 * lump(deg + 77, z), z)


def den(deg):
    """Foot of a den on the inner wall, the way out of it, and the way along the wall (against the clock)."""
    p = inner(deg, FLOOR + 1)
    n = -out(deg)
    return vec(p[0], p[1], FLOOR), n, np.cross(n, UP)


def head(x):
    """Height of the opening over the floor, x metres from its middle."""
    return LEGS + ARCH * math.sqrt(max(0, 1 - (x / HALF) ** 2))


CUTS = tuple(HALF * v for v in (-1, -.92, -.7, -.38, 0, .38, .7, .92, 1))


def jamb(d, x):
    """The angle of the wall whose inner face is x metres along from the middle of a den."""
    p, n, s = den(d)
    lo, hi = d - 30, d + 30
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (inner(m, 1.5) - p) @ s < x else (lo, m)
    return lo


def columns():
    """Angles of the corners of the wall; those of a den with the height of its opening."""
    found = {}
    for d in DENS:
        for x in CUTS:
            found[round(jamb(d, x), 4)] = FLOOR + head(x)
    plain = np.linspace(*ENDS, 40)
    free = [a for a in plain if all(abs(a - c) > 3.2 for c in found) and not any(min(c for c in found if abs(c - d) < 30) < a < max(c for c in found if abs(c - d) < 30) for d in DENS)]
    return sorted([(a, None) for a in free] + list(found.items()))


def sheet(points, mat, uv=None, back=False, tint=.25):
    """Faces over a grid [row][column] of places, smooth; it is seen from the side where rows go up and columns to the right."""
    p = np.asarray(points, float)
    r, c = p.shape[:2]
    no = np.zeros_like(p)
    for i in range(r):
        for j in range(c):
            a = p[i, min(j + 1, c - 1)] - p[i, max(j - 1, 0)]
            b = p[min(i + 1, r - 1), j] - p[max(i - 1, 0), j]
            no[i, j] = unit(np.cross(a, b))
    faces = []
    for i in range(r - 1):
        for j in range(c - 1):
            k = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            co = np.array([p[q] for q in k])
            own = unit(np.cross(co[2] - co[0], co[3] - co[1]))
            t = uv[i:i + 2, j:j + 2] if uv is not None else None
            on = np.array([uv[q] for q in k]) if t is not None else co[:, :2]
            faces += halves(Face(co, on, [unit(no[q] + own * tint) for q in k], mat))
    return faces


def wall(b):
    """The ring in layers, each closed above, so that it can stand half built."""
    cols = columns()
    ang = np.array([a for a, _ in cols])
    step = np.concatenate([[0], np.cumsum([np.linalg.norm(outer(q, 1) - outer(p, 1)) for p, q in zip(ang, ang[1:])])])
    marks = [0]                                                  # where one part of the ring ends and the next begins: never in a den
    for i in range(3, len(cols) - 3):
        if cols[i][1] is None and i - marks[-1] >= 5:
            marks.append(i)
    parts = [np.arange(a, c) for a, c in zip(marks, [*marks[1:], len(cols) - 1])]
    for r, (f0, f1) in enumerate(zip(ROWS, ROWS[1:])):
        for e, part in enumerate(parts):
            k = [*part, part[-1] + 1]
            z = np.array([[rim(ang[i]) * f for i in k] for f in (f0, (f0 + f1) / 2, f1)])
            o = np.array([[outer(ang[i], z[h][j]) for j, i in enumerate(k)] for h in range(3)])
            n = np.array([[inner(ang[i], z[h][j]) for j, i in enumerate(k)] for h in range(3)])
            uv = np.stack([np.tile(step[k], (3, 1)), z], 2)
            faces = sheet(o, "mound" if r == 0 else "clay", uv)
            for h in range(2):
                for j in range(len(k) - 1):                      # seen from the pit: the columns run the other way
                    q = [(h, j + 1), (h, j), (h + 1, j), (h + 1, j + 1)]
                    co, on = np.array([n[v] for v in q]), np.array([uv[v] for v in q])
                    no = [unit(-out(ang[k[v[1]]]) + unit(np.cross(co[1] - co[0], co[3] - co[0])) * .7) for v in q]
                    f = Face(co, on * (.8, 1), no, "clay")
                    a, c = cols[k[j]][1], cols[k[j + 1]][1]
                    if a is not None and c is not None and abs(ang[k[j]] - ang[k[j + 1]]) < 9:
                        f = f.cut(co[:, 2] - np.array([c, a, a, c]))
                    if f is not None:
                        faces += halves(f)
            for j in range(len(k) - 1):                          # its top, open over a den
                a, c = cols[k[j]][1], cols[k[j + 1]][1]
                if a is not None and c is not None and abs(ang[k[j]] - ang[k[j + 1]]) < 9 and z[2][j] < max(a, c) + .05:
                    continue
                last = r == len(ROWS) - 2
                lift = UP * (.10 if last else 0)
                m0, m1 = (o[2][j] + n[2][j]) / 2 + lift, (o[2][j + 1] + n[2][j + 1]) / 2 + lift
                for co in ([o[2][j], o[2][j + 1], m1, m0], [m0, m1, n[2][j + 1], n[2][j]]):
                    co = np.array(co)
                    faces += halves(Face(co, co[:, :2], None, "clay", .72))
            for j, turn in ((0, 1), (len(k) - 1, -1)):           # its two ends, seen while its neighbour is missing
                for h in range(2):
                    co = np.array([n[h][j], o[h][j], o[h + 1][j], n[h + 1][j]])[::turn]
                    faces.append(Face(co, np.stack([np.linalg.norm(co[:, :2], axis=1), co[:, 2]], 1), None, "mound"))
            for d in DENS:
                if ang[k[0]] < d < ang[k[-1]]:
                    faces += passage(d, f0, f1, ang)
            for f in faces:
                f.tint *= .84 if (f.mat or "clay") == "clay" and r else 1
            b.put("clay" if r else "mound", faces, "wall", HOURS[r] + .066 * e / len(parts))


def passage(d, f0, f1, ang):
    """The sides, the roof and the back of a den between two heights of the wall (parts of it), and the wall behind its back, closed above."""
    p, n, s = den(d)
    side = [-FLOOR - .1, -.25, 0, .25, .5]
    ring = [*((-HALF, z) for z in side), *((x, head(x)) for x in CUTS), *((HALF, z) for z in side[::-1])]
    front = [inner(jamb(d, x), max(FLOOR + z, 0)) * (1, 1, 0) + UP * (FLOOR + z) + n * .07 for x, z in ring]      # on the face of the wall, wherever it bulges
    rows = [front] + [[p + s * x * k + UP * (z * k - .02) + n * deep for x, z in ring] for deep, k in ((-.32, .97), (-.66, .92))]
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(ring), axis=0), axis=1))])
    uv, c, faces = np.array([[(v, w) for v in far] for w in (0, .38, .72)]), p + UP * 1.1, []
    for f in sheet(rows, "mound", uv):
        faces.append(f if f.normal() @ (c - f.co.mean(0)) > 0 else Face(f.co[::-1], f.uv[::-1], -f.no[::-1], f.mat))
    back = np.array(rows[-1])
    for a, e in zip(range(len(back) // 2), range(len(back) - 1, 0, -1)):
        if a + 1 < e - 1 or a + 1 == e - 1:
            q = np.array([back[a], back[a + 1], back[e - 1], back[e]])
            f = Face(q, np.stack([(q - p) @ s, q[:, 2]], 1), None, "mound")
            faces.append(f if f.normal() @ n > 0 else Face(q[::-1], f.uv[::-1], None, "mound"))
    turns = [jamb(d, x) for x in CUTS]                            # height of the wall along the den
    tall = lambda co: np.interp((co - p) @ s, CUTS, [rim(t) for t in turns])  # noqa: E731
    cut = []
    for f in faces:
        for g in halves(f):
            g = g.cut(tall(g.co) * f1 + .03 - g.co[:, 2])            # the layers overlap a little: no slit between them
            g = None if g is None else g.cut(g.co[:, 2] - tall(g.co) * f0 + .03) if f0 else g
            if g is not None:
                cut.append(g)
    lid, h = [], [rim(t) * f1 for t in turns]                     # its top: all from the outer face to the pit but the opening itself
    bare = [h[k] < FLOOR + max(head(a), head(e)) + .05 for k, (a, e) in enumerate(zip(CUTS, CUTS[1:]))]     # as in wall(), which has no top there
    lines = [np.array([outer(turns[k], h[k]), *(vec(*r[k + 5][:2], float(tall(r[k + 5])) * f1) for r in rows[::-1])]) for k in range(len(CUTS))]
    roof = [[-9.0, *(r[k + 5][2] for r in rows[::-1])] for k in range(len(CUTS))]

    def flat(co, under=None):
        f = Face(np.array(co), np.array(co)[:, :2], None, "clay", .72)
        f = f if under is None else f.cut(np.array(under))
        if f is not None and len(f.co) > 2:
            f = f if f.normal()[2] > 0 else Face(f.co[::-1], f.uv[::-1], None, "clay", .72)
            lid.extend(halves(f) if len(f.co) <= 4 else [f])
    for k, is_bare in enumerate(bare):
        if is_bare:
            for i in range(3):
                q = [(k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i)]
                flat([lines[m][j] for m, j in q], None if i == 0 else [lines[m][j][2] - roof[m][j] for m, j in q])
        for m, other in ((k, k - 1), (k + 1, k + 1)):             # beside the wall's own top, which goes straight from face to face
            if is_bare and (not 0 <= other < len(bare) or not bare[other]):
                flat(lines[m])
    return cut + lid


def stakes(b):
    """What the earth is rammed round: stakes that stand out of the wall until its last layer is on."""
    g = rnd(4, 4)
    for i, a in enumerate(np.arange(ENDS[0] + 5, ENDS[1] - 3, 9.0)):
        if any(abs(a - d) < 22 for d in DENS) or any(abs(a - d) < 5 for d in POSTS):
            continue
        p, q = spot(a, -.80), spot(a + g.uniform(-1, 1), -.86)
        b.log((*p[:2], .1), (*q[:2], rim(a) - .12 - g.uniform(0, .25)), .10, 0, (), "frame", "pole", n=5, at=.13 + .002 * i)
    for d in DENS:
        for x in (-1.9, 1.9):
            t = jamb(d, x)
            q = (inner(t, rim(t) * .8) + outer(t, rim(t) * .8)) / 2
            b.log((*q[:2], .1), (*q[:2], rim(t) - .35), .10, 0, (), "frame", "pole", n=5, at=.18)


def dens(b):
    for i, d in enumerate(DENS):
        p, n, s = den(d)
        ring = [(-HALF, 0), *((x, head(x)) for x in CUTS), (HALF, 0)]
        end = np.array([p + s * x * .92 + UP * (z * .92 - .02) - n * .64 for x, z in ring])
        f = Face(end, .1 + .2 * np.array(ring), None, "void")
        f = f if f.normal() @ n > 0 else Face(end[::-1], f.uv[::-1], None, "void")
        b.put("void", [f], "wall", HOURS[2] + .084 + .002 * i).way = (0, 0, 0)       # the dark behind, once the wall over it is closed
        way = np.array([p + s * x + n * y + UP * z for y, z in ((.12, .05), (-1.0, .02)) for x in (-HALF - .1, HALF + .1)])[[0, 1, 3, 2]]
        way = Face(way, way[:, :2], None, "earth", .8)            # the floor runs on into it
        b.put("earth", [way if way.normal()[2] > 0 else Face(way.co[::-1], way.uv[::-1], None, "earth", .8)], "base", .07)
        # the thick round arch: the door frame of the kit in worn blue wood, its blocks pulled apart and uneven
        first, g = len(b.pieces), rnd(d, 5)
        b.door(p + n * .42, n, 2 * HALF, LEGS + ARCH, "blue", .36, arch=ARCH / HALF, leaf=False)
        for k, q in enumerate(b.pieces[first:]):
            c, push, size = q.middle(), n * g.uniform(-.08, .08), g.uniform(.95, .985)
            for f in q.faces:
                f.co = c + (f.co - c) * size + push
                f.co = f.co - n * (((f.co - c) @ n < 0) * .30)[:, None]      # deep into the wall behind, which is round
            q.phase, q.at = "wall", HOURS[2] + .072 + .004 * k + .012 * i
            tinted(q, g.uniform(.27, .43))
            for f in q.faces:
                f.stay = True
        for x in (-HALF - .25, HALF + .25):
            q = p + s * x + n * .75
            tinted(b.stone((q[0], q[1], FLOOR - .08), (.46, .36, .52), "stone", "ware", .575 + .004 * i, n=5), .8)


def ground(b):
    """The trodden floor, highest behind."""
    turn = np.arange(0, 361, 15.0)
    rows, g = [], rnd(3, 4)
    for q in (1.0, .72, .42, .12):
        row = []
        for a in turn:
            e = spot(a, -1.35)
            c = MID + (e - MID) * q
            row.append(vec(c[0], c[1], FLOOR + (.10 * math.sin(c[0] * 1.9 + c[1]) + .08 * math.cos(c[1] * 2.3 - c[0] * .8)) * (q < 1) + .10 * (q == 1)))
        rows.append(row)
    faces = sheet(np.array(rows), "earth")
    top = np.array(rows[-1][:-1])
    faces.append(Face(top, top[:, :2], None, "earth"))
    p = b.put("earth", faces, "base", .06)
    p.rise = .8


RAMP = 218.0                                                       # the way down into the pit looks away from here
A, C = spot(ENDS[1] + 1.5, .10), spot(ENDS[0] + 360 - 1.5, .10)     # its outer edge, from behind to the front


def ramp(b):
    """A slab of rough grey stones: a dry wall outside, its top slopes down to the floor."""
    along = unit(C - A)
    down = np.cross(UP, along)
    down = down if down @ (MID - A) > 0 else -down
    long, run, g = np.linalg.norm(C - A), 3.3, rnd(9, 9)
    high = lambda x, y: (1.98 + .10 * math.sin(x * 2.2)) * (1 - y / run) + (FLOOR + .02) * y / run  # noqa: E731
    nx, ny = 6, 4
    grid = np.array([[A + along * long * i / nx + down * max(.30, run * j / ny) + UP * (high(long * i / nx, run * j / ny) - .05) for i in range(nx + 1)] for j in range(ny + 1)])
    faces = sheet(grid, "stone")
    if faces[0].normal()[2] < 0:
        faces = sheet(grid[:, ::-1], "stone")
    foot = grid[0] * (1, 1, 0)
    for e in range(nx):
        for q in ([foot[e], foot[e + 1], grid[0][e + 1], grid[0][e]],):
            q = np.array(q)
            f = Face(q, np.stack([(q - A) @ along, q[:, 2]], 1), None, "stone")
            faces.append(f if f.normal() @ down < 0 else Face(q[::-1], f.uv[::-1], None, "stone"))
    for e, sign in ((0, -1), (nx, 1)):                             # cheeks down to the floor
        for j in range(ny):
            q = np.array([grid[j][e] * (1, 1, 0), grid[j + 1][e] * (1, 1, 0), grid[j + 1][e], grid[j][e]])
            f = Face(q, np.stack([(q - A) @ down, q[:, 2]], 1), None, "stone")
            faces.append(f if f.normal() @ along * sign > 0 else Face(q[::-1], f.uv[::-1], None, "stone"))
    tinted(b.put("stone", faces, "wall", .17), .72)
    for r, (z, n) in enumerate(((0, 8), (.42, 9), (.84, 8), (1.26, 9), (1.62, 8))):    # the dry wall, row by row
        for i in range(n):
            x = long * (i + .5 + g.uniform(-.12, .12) + .25 * (r % 2)) / n
            if x > long - .1:
                continue
            q = A + along * x + down * (.02 + .05 * r)
            s = long / n * .56
            b.stone((q[0], q[1], z + g.uniform(-.05, .05)), (s * g.uniform(.95, 1.2), s * g.uniform(.85, 1.1), .50), "stone", "base", .06 + .028 * r + .002 * i, n=5)
            tinted(b.pieces[-1], g.uniform(.46, .74))
    for i in range(8):                                             # the cobbles of the slope, broad and flat, one against the other
        for j in range(6):
            x, y = long * (i + .5 + .3 * (j % 2) - .15 + g.uniform(-.08, .08)) / 8, run * (j + .66 + g.uniform(-.08, .08)) / 6.2
            q = A + along * x + down * y
            tall = .23 * g.uniform(.9, 1.15)
            b.stone((q[0], q[1], high(x, y) - .20), (.44 * g.uniform(.92, 1.12), .42 * g.uniform(.92, 1.1), tall), "stone", "ware", .20 + .0017 * (i + 8 * j), n=6)
            tinted(b.pieces[-1], g.uniform(.5, .74))


def post(b, deg, i):
    z = rim(deg) + (1.45 if i != 2 else 1.1)
    p = spot(deg, -.12)
    p = p, z, b.log((p[0], p[1], -.15), (p[0], p[1], z), .47, 0, ((z - .62, 3),), "wall", at=(.19 if i % 2 == 0 else .33) + .008 * i, n=9, thin=.93, wobble=.04, mat="darklog")
    tinted(p[2], .62, "darklog"), tinted(p[2], .42, "logend")
    return p


def bone(b, c, turn, long, r, at):
    """A gnawed bone with two thick ends."""
    d = vec(math.cos(turn), math.sin(turn), .06)
    c = np.asarray(c, float)
    t = np.array((0, .10, .24, .76, .90, 1.0))
    faces = tube([c + d * (v - .5) * long for v in t], np.array((.9, 1.75, .85, .8, 1.7, .8)) * r, 5, "bone", cap="ab", cap_mat="bone")
    return b.put("bone", faces, "ware", at)


def litter(b):
    """Old straw and gnawed bones on the floor."""
    g = rnd(8, 2)
    for i, (x, y, r) in enumerate(((-1.55, .55, 1.15), (1.8, -1.5, 1.25), (.3, 1.6, .7))):
        heap = {"straw": [], "pole": [], "bone": []}                            # loose blades every way, no outline: thick in the middle, single ones round it
        for k in range(int(46 * r)):
            a, q = g.uniform(0, math.tau), r * g.uniform(0, 1) ** .8
            d = a + g.uniform(-1.3, 1.3)
            way, wide, long = vec(math.cos(d), math.sin(d), 0), vec(-math.sin(d), math.cos(d), 0) * g.uniform(.035, .065), g.uniform(.5, 1.05)
            low = FLOOR + .05 + .16 * (1 - q / r) + g.uniform(0, .05)
            foot_ = vec(x + math.cos(a) * q * 1.1, y + math.sin(a) * q * .8, low) - way * long / 2
            mid = foot_ + way * long * .5 + UP * g.uniform(.05, .11) + wide * g.uniform(-1.4, 1.4)
            tip = foot_ + way * long - UP * .02
            mat, u = ("pole", "bone", "bone", "straw", "bone")[k % 5], g.uniform(0, 4)      # pale and tan stalks; the thatch alone is as red as the clay
            tint = g.uniform(.42, .68)
            for co, on in (([foot_ - wide, foot_ + wide, mid + wide, mid - wide], [(0, 0), (.12, 0), (.12, .5), (0, .5)]), ([mid - wide, mid + wide, tip], [(0, .5), (.12, .5), (.06, 1)])):
                f = Face(co, np.array(on) * (1, long) + (u, .2), None, mat, tint)
                f = f if f.normal()[2] > 0 else Face(f.co[::-1], f.uv[::-1], None, mat, tint)
                heap[mat] += halves(f) if len(co) == 4 else [f]
        for mat, faces in heap.items():
            b.put(mat, faces, "ware", .935 + .006 * i)
        for k in range(3):
            u, v = g.uniform(.45, .85, 2) * g.choice((-1, 1), 2)
            bone(b, (x + u * r, y + v * r * .7, FLOOR + .27), g.uniform(0, math.tau), g.uniform(.65, 1.15), .075, .955 + .005 * i + .001 * k)


def foot(b):
    """Field stones and lumps of earth along the foot, and old logs that hold the wall in front and at the sides."""
    g = rnd(6, 6)
    for i, a in enumerate(np.arange(ENDS[0] + 4, ENDS[1] - 3, 7.6)):
        p = spot(a, .10 + g.uniform(-.06, .10))
        s = g.uniform(.34, .52)
        b.stone(p, (s * 1.15, s * .95, s * g.uniform(1.1, 1.6)), "stone" if i % 3 == 0 else "mound", "base", .03 + .0014 * i, n=5)
    for k, (z, a0, a1) in enumerate(((.62, -84, -56), (1.12, -80, -56), (.70, -56, -20), (1.25, -56, -20), (.8, -20, 13), (1.45, -20, 13), (.8, 163, 188), (1.45, 163, 188))):
        b.log(spot(a0, .0, z), spot(a1, .0, z + .06), .21, 0, (), "wall", "darklog", n=6, at=(.155 if z < 1 else .49) + .006 * k)        # the upper ones when the wall behind them stands


def ruin(level):
    """What is left of it when it is destroyed: the broken foot of the wall, horns and posts that lie about, clods, a torn chain."""
    global BROKEN, ROWS
    b, g, rows = Building("BeastPit"), rnd(12, 34), ROWS
    BROKEN, ROWS = True, (0, 1)
    try:
        ground(b)
        wall(b)
        ramp(b)
        for i, a in enumerate(np.arange(ENDS[0] + 4, ENDS[1] - 3, 9.5)):
            s = g.uniform(.30, .52)
            b.stone(spot(a, g.uniform(-.1, .55)), (s * 1.2, s, s * g.uniform(.8, 1.3)), "stone" if i % 3 == 0 else "mound", n=5)
        for a, z in ((114, 2.0), (66, 1.5), (12, 1.75), (188, 1.35), (-56, 1.2)):       # posts broken off
            p = spot(a, -.12)
            q = b.log((*p[:2], -.1), (p[0] + g.uniform(-.2, .2), p[1] + g.uniform(-.2, .2), z), .47, .45, (), n=9, thin=.96, mat="darklog")
            tinted(q, .62, "darklog"), tinted(q, .62, "pole")
    finally:
        BROKEN, ROWS = False, rows
    for x, y, turn, long, z in ((-2.4, 1.2, .5, 3.6, .95), (2.2, -.6, 2.4, 3.9, .95), (3.4, 4.9, .2, 3.2, .42), (-5.6, -3.6, 1.2, 2.8, .40)):   # and those that fell
        d = vec(math.cos(turn), math.sin(turn), .04) * long / 2
        q = b.log(vec(x, y, z) - d, vec(x, y, z) + d, .43, 0, ((long * .8, 3),), n=8, mat="darklog")
        tinted(q, .62, "darklog"), tinted(q, .50, "logend")
    for x, y, turn, long, r, z in ((.2, 3.0, 3.6, 5.2, .62, 1.15), (-3.6, 4.4, 2.7, 4.0, .48, .42), (5.7, 1.6, 1.2, 4.2, .50, .44), (4.7, -3.6, 5.6, 3.4, .46, .42),
                                   (-.9, -5.0, 3.5, 2.9, .46, .42), (.9, -1.7, .7, 3.3, .44, .95), (-5.6, 1.2, 1.9, 3.6, .46, .42)):
        d = vec(math.cos(turn), math.sin(turn), 0)
        side = np.cross(UP, d) * long * .16
        p = vec(x, y, z) - d * long / 2
        tinted(b.horn(p, p + d * long - UP * (z - .12 if z < .6 else r * .5), r, side, 8, 5, "top", None, .2, .56, True), .86)
    for a, h, r, lean in ((139, 3.1, .5, 1.5), (-20, 2.6, .46, 1.3)):                      # two still stand, aslant
        p = spot(a, .3, -.1)
        tinted(b.horn(p, p + out(a) * lean + UP * h, r, -out(a) * lean * .3, 8, 5, "top", None, .2, .5), .86)
    for i, d in enumerate(DENS):                                                             # blocks of the arches
        p, n, s = den(d)
        for k in range(4):
            c = p + s * (k - 1.5) * .8 + n * g.uniform(.5, 1.5) + UP * .22
            t = g.uniform(0, math.pi)
            e = vec(math.cos(t), math.sin(t), g.uniform(-.12, .25)) * .42
            tinted(base_beam(b, c - e, c + e), g.uniform(.42, .60))
    for i in range(22):                                                                      # clods of the wall, inside and out
        a, inside = g.uniform(ENDS[0], ENDS[1]), i % 3
        q = spot(a, g.uniform(-2.9, -1.7) if inside else g.uniform(.3, .9), FLOOR - .05 if inside else -.05)
        s = g.uniform(.28, .62)
        b.stone(q, (s * 1.2, s, s * .9), "clay", n=5)
    b.chain((-1.6, 2.1, FLOOR + .16), (1.7, 1.2, FLOOR + .16), .02)
    b.chain((2.9, -4.7, .25), (5.2, -4.4, .2), .02)
    return b


def base_beam(b, p, q):
    """A squared block of blue wood."""
    from kit import base
    return base.Building.beam(b, "blue", p, q, .46, .5, solid=False)


def make(level):
    b = Building("BeastPit")
    b.smoke = None
    ground(b)
    foot(b)
    wall(b)
    ramp(b)
    stakes(b)
    dens(b)
    tops = [post(b, d, i) for i, d in enumerate(POSTS)]
    for i, ((p, z, _), (q, y, _)) in enumerate(zip(tops, tops[1:])):
        way = unit((q - p) * (1, 1, 0)) * .42
        b.chain((*(p + way)[:2], z - .72), (*(q - way)[:2], y - .72), .42 if i != 3 else .50, at=.875 + .006 * i)
    h = HORNS[-1]
    root = spot(h[0], h[2] * .70)
    p, z, _ = tops[-1]
    b.chain((*(p + unit(root - p) * .42)[:2], z - .72), (*(root - unit(root - p) * .40)[:2], 2.10), .42, at=.925)
    b.put("rope", b.rope((root[0], root[1], 2.05), UP, .39, 3), "ware", .92)
    for i, (a, high, r, lean, side) in enumerate(HORNS):
        o, s = out(a), np.cross(UP, out(a))
        foot_, lean = spot(a, r * .70, -.12), lean * (1.45 if lean > .7 else 1)
        tip = foot_ + o * lean + s * side + UP * (high + .12)
        b.horn(foot_, tip, r, -(o * lean + s * side) * .42, 8, 6, "top", .668 + .011 * i, .22, .56)
        tinted(b.pieces[-1], .86)
    for i, (a, high, r) in enumerate(STUBS):
        q = spot(a, .30, -.1)
        h = b.horn(q, q + out(a) * -.10 + np.cross(UP, out(a)) * .85 + UP * high, r, np.cross(UP, out(a)) * -.25, 6, 4, "top", .645 + .006 * i, 0, .5)
        for f in h.faces:
            f.mat, f.uv = "greylog", f.uv * (1.2, high)
        h.mat = "greylog"
    litter(b)
    ring = [spot(a, 1.55) for a in (24, 52, 84, 116, 148, 178)]
    b.scaffolds = [(*p[:2], *q[:2], 0, (1.9,) if i in (0, 4) else (1.7, 3.6), i == 1) for i, (p, q) in enumerate(zip(ring, ring[1:]))]
    b.goods, b.decks = "horns", (.10, .33)
    b.dye = {"share": 1.2, "pure": .78}                       # the arches are tinted dark and lie in the shade of the pit: the colour of the side is lifted in the game
    b.leave = (.60, .64)                                     # the horns stand where the scaffold stood
    b.hull((-RX, RX), (-3.0, 3.2), (0, 2.6), .3)
    b.hull((-3.6, 3.6), (-RY + .1, RY + .35), (0, 2.4), .3)
    b.hull((-4.2, 4.2), (2.4, RY + .5), (0, 5.2), (.6, .3))
    for side in (-1, 1):                                     # the wall to the left and to the right
        b.hull(sorted((side * RX, side * (RX - 1.5))), (-1.5, 3.2), (0, 3.4), .2)
    return b
