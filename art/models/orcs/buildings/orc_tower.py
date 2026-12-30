"""The Orc Tower (BWTO) of the Orcs (T690). Metres of the model, twice those of the match: 6.7 m wide at the foot, 14.3 m high.

After the approved sheet and sides (`content/art/orcs/orc-tower`): a round tower of lumpy mud brick, wider at the foot, under a broader drum
with a thick rope round its lower edge; seven curved horns on the drum, each over the end of a beam; a plank floor with an iron hatch inside
the rim; a barred window at each side of the front and of the back; a low door in a broad band of worn blue.
Angles go from the front (0) to the right of who looks at the door."""
import math
import sys
from pathlib import Path

import numpy as np

from kit import UP, Building, Face, halves, polygon, rnd, tinted, unit, vec
from round import ring_tube
from shaped import shaped_wall

sys.path.append(str(Path(__file__).resolve().parent))
from prison import rivet, strap  # noqa: E402

NECK, FOOT_UP = 9.0, 3.0                         # where the drum begins; where the foot steps in
DRUM = (9.0, 11.75, 12.2)                        # from, to the rim, top of the rim
FLOOR = 11.62
SIDES = 30
ROWS = [0, .6, 1.2, 1.8, 2.35, 2.86, 3.08, 3.6, 4.2, 4.8, 5.4, 6.0, 6.6, 7.2, 7.8, 8.4, 9.0]     # the pictures begin again at 3.6 m, that of the foot ends at 1.8
BAND = (1.28, 2.80)
DOOR = (.66, 0.12, 2.66)                         # half its width, from, to
WINDOW, WINDOW_AT = (.46, 6.95, 8.32), math.radians(24)
HOLE = (.79, 6.80, 8.48)                         # in the wall, wider than the inside of the frame: no clay behind the bars
HORNS = [math.radians(a) for a in (-33, 33, -83, 83, -133, 133, 180)]
STUBS = [math.radians(a) for a in (-72, 72, -112, 112)]
AROUND = 18 / 4.2                                # `turns` of shaped_wall: five times the 3.6 m of the picture `redwall`
HATCH = .52                                      # half of its opening
PARTS, REST = 6, (10, 58)                         # each course goes up in six parts; the work rests before these two: the stages
MOMENTS = (.175, .337)                           # foundation, half built: nothing is on its way


def hour(n):
    """When part n of the tower is laid."""
    return .13 + .003 * n + .018 * sum(n >= k for k in REST)


def way(a):
    return vec(math.sin(a), -math.cos(a), 0)


def along(a):
    return vec(math.cos(a), math.sin(a), 0)


def radius(z):
    """Wide at the foot, with a step over the band, narrow under the drum."""
    r = 2.52 + .56 * max(0, 1 - z / 7.6) ** 1.25
    return r + .27 / (1 + math.exp((z - FOOT_UP + .03) / .05)) + .05 * max(0, 1 - z / .8)


def lumps(a, z):
    """Clay thrown on by hand: it swells and sinks, the same after a whole turn."""
    return (.085 * math.sin(a * 5 + z * 1.9) * math.cos(a * 3 - z * 1.1) + .06 * math.sin(a * 11 + z * 3.1) + .045 * math.sin(a * 17 - z * 4.3)
            + .05 * math.sin(z * 5.2 + math.sin(a * 2) * 2))


def tower(a, z):
    return way(a) * (radius(z) + lumps(a, z) * (1 + .7 * max(0, 1 - z / 1.8)) * min(1, .30 + z * 1.2)) + UP * z


def drum(a, z):
    """z from its lower edge."""
    r = 2.74 + .10 * math.sin(min(1, z / 2.75) * math.pi) + .05 * math.sin(a * 6 + z * 2.0) + .035 * math.sin(a * 13 - z * 3.0)
    return way(a) * r + UP * (DRUM[0] + z)


def outer(pieces):
    """The faces of a shaped wall that look out."""
    return [f for p in pieces for f in p.faces if f.no is not None and abs(f.normal()[2]) < .8]


def coat(b, faces, mat, lo, hi, off, at, parts=1, tint=1.0, thick=True):
    """Paint on a wall: its own faces between two uneven edges, lifted off it. lo, hi: height as a function of the place."""
    new, sides = [[] for _ in range(parts)], {}
    for f in faces:
        g = f.cut(np.array([p[2] - lo(p) for p in f.co]))
        g = g and g.cut(np.array([hi(p) - p[2] for p in g.co]))
        if g is None or len(g.co) < 3:
            continue
        a = math.atan2(f.co[:, 0].mean(), -f.co[:, 1].mean()) % math.tau
        on = np.array(g.uv) - (0, 1.2)                              # the picture is that of the wall from 1.2 m up
        m = g.co.mean(0)
        shade = tint * (1 + .9 * lumps(math.atan2(m[0], -m[1]), m[2]))              # the lumps of the clay under it
        new[min(parts - 1, int(a / math.tau * parts))].append(Face(g.co + g.no * off, on, g.no, mat, shade))
        for k in range(len(g.co)):                                  # its edges go back to the wall
            sides.setdefault(frozenset(tuple(np.round(g.co[q], 3)) for q in (k, (k + 1) % len(g.co))), []).append((g, on, k, shade, min(parts - 1, int(a / math.tau * parts))))
    for same in sides.values():
        g, on, k, shade, part = same[0]
        n = (k + 1) % len(g.co)
        if thick and len(same) == 1 and np.linalg.norm(g.co[k] - g.co[n]) > .02:
            new[part].append(Face([g.co[n] + g.no[n] * off, g.co[k] + g.no[k] * off, g.co[k] - g.no[k] * .01, g.co[n] - g.no[n] * .01], on[[n, k, k, n]], None, mat, shade * .8))
    for i, q in enumerate(new):
        if q:
            b.put(mat, [h for f in q for h in halves(f)], "ware", at + .004 * i)


def wavy(z, much, seed):
    """An edge as a broad brush leaves it, a function of the place."""
    def at(p):
        a = math.atan2(p[0], -p[1])
        return z + much * (math.sin(a * 7 + seed) * .4 + math.sin(a * 16 + seed * 2.3) * .35 + math.sin(a * 27 - seed) * .25)
    return at


def walls(b):
    first = len(b.pieces)
    shaped_wall(b, tower, NECK, ROWS, SIDES, (0, 1), .46, PARTS, "redwall", 1, AROUND,
                [(0, *DOOR)] + [(s * WINDOW_AT + t, *HOLE) for t in (0, math.pi) for s in (-1, 1)], upright=True)
    for i, p in enumerate(b.pieces[first:]):
        p.at, p.way = hour(i), (0, 0, .7)
    for f in (f for p in b.pieces[first:] for f in p.faces):     # brown and dirty at the foot, redder upwards
        z = f.co[:, 2].mean()
        if z < 1.8 and f.mat == "redwall":
            f.mat = "footwall"
        f.tint = float(np.interp(z, (0, 1.8, 3.0, 3.6, 5.2, 8), (.92, .84, .66, .74, .98, 1.05)))
    low = outer(b.pieces[first:])
    first = len(b.pieces)
    high = DRUM[1] - DRUM[0]
    shaped_wall(b, drum, high, [0, .55, 1.15, 1.80, 2.30, high], 30, (0, 1), .55, PARTS, "redwall", 2, AROUND)
    for i, p in enumerate(b.pieces[first:]):
        p.at, p.way = .470 + .0034 * i, (0, 0, .7)
    for f in (f for p in b.pieces[first:] for f in p.faces):     # larger, cleaner and brighter bricks than below
        f.uv, f.tint = f.uv * .6, 1.12
    up = outer(b.pieces[first:])
    n = 30                                                       # what the drum hangs over
    q = [[drum(i * math.tau / n, 0) * (k, k, 1) for k in (1, .80)] for i in range(n)]
    b.put("redwall", [polygon([q[i][1], q[(i + 1) % n][1], q[(i + 1) % n][0], q[i][0]]) for i in range(n)], "wall", .474)
    # the band of blue
    clear = lambda p: abs(p[0]) > .80 or p[1] > 0  # noqa: E731
    coat(b, [f for f in low if clear(f.co.mean(0))], "bluewall", wavy(BAND[0], .11, 1.0), wavy(BAND[1], .07, 4.0), .035, .845, 6)
    return low, up


def smeared(uv):
    """Any picture coordinates, moved to where `daub` is pale."""
    return np.array(uv) * 0 + (2.68, 1.24) + (np.array(uv) % 1.3) / 1.3 * (.60, .66)


def smears(b, up):
    """Pale clay run down over the drum below the pale bricks."""
    for i, (a, z, w, high) in enumerate(((.02, 11.25, .30, .42), (1.05, 11.35, .22, .34), (2.0, 11.2, .27, .40), (2.75, 11.4, .2, .3), (3.7, 11.25, .28, .42), (5.05, 11.3, .25, .36))):
        def far(p, a=a, w=w, high=high, i=i):
            t = (math.atan2(p[0], -p[1]) - a + math.pi) % math.tau - math.pi
            return high * (1 - (t / w) ** 2) + .05 * math.sin(t * 31 + i)
        first = len(b.pieces)
        coat(b, up, "daub", lambda p, z=z, far=far: z - far(p), lambda p, z=z, far=far: z + far(p) * 1.4, .018, .598, thick=False)
        for f in (f for p in b.pieces[first:] for f in p.faces):
            t = [((math.atan2(q[0], -q[1]) - a + math.pi) % math.tau - math.pi, q[2] - z) for q in f.co]
            f.uv = np.array([(2.98 + u * .95, 1.57 + v * .72) for u, v in t])
            f.tint = 1.05


def rim(b):
    """Large worn bricks laid on the edge of the drum, no two alike, some smeared with pale clay."""
    n, z0, g = 19, DRUM[1] - .10, rnd(19, 5)
    edge = np.cumsum(g.uniform(.75, 1.25, n))
    edge = np.concatenate([[0], edge / edge[-1]]) * math.tau + .1
    under = lambda a, q, z: way(a) * q + UP * z  # noqa: E731
    for k in range(6):                                           # a bed of clay, seen in the joints
        faces = []
        for j in range(k * 3, k * 3 + 3):
            c, d = j * math.tau / 18, (j + 1) * math.tau / 18
            for (q0, h0), (q1, h1) in (((2.80, z0), (2.80, DRUM[2] - .22)), ((2.80, DRUM[2] - .22), (2.24, DRUM[2] - .22)), ((2.24, DRUM[2] - .22), (2.24, z0))):
                faces.append(polygon([under(c, q0, h0), under(d, q0, h0), under(d, q1, h1), under(c, q1, h1)]))
        b.put("mud", tint_all(faces, .6), "wall", .590 + .001 * k).way = (0, 0, .5)
    for i in range(n):
        a0, a1 = edge[i] + .007, edge[i + 1] - .007
        top, out = DRUM[2] + g.uniform(-.09, .09), g.uniform(-.03, .08)
        pale, shade = i in (0, 3, 6, 9, 12, 14, 17), g.uniform(.85, 1.2)
        cut, m = [], 2 if a1 - a0 < .42 else 3
        for a in np.linspace(a0, a1, m + 1):
            r = 2.86 + out
            cut.append([way(a) * q + UP * z for q, z in ((r, z0), (r + .02, top - .16), (r - .15, top), (2.29, top - .02), (2.16, top - .15), (2.16, z0 - .2))])
        faces = []
        for p, q in zip(cut, cut[1:]):
            down = np.concatenate([[0], np.cumsum([np.linalg.norm(cut[0][k + 1] - cut[0][k]) for k in range(5)])])      # one skin over the brick
            j = next(k for k, c in enumerate(cut) if c is p)
            for k in range(5):
                faces.append(Face([p[k], q[k], q[k + 1], p[k + 1]], np.array([(j * .4, down[k]), (j * .4 + .4, down[k]), (j * .4 + .4, down[k + 1]), (j * .4, down[k + 1])]), None, "redwall"))
        for ring, turn in ((cut[0], 1), (cut[-1], -1)):
            faces.append(polygon(ring[::turn]))
        c = np.mean([p for s in cut for p in s], 0)
        for f in faces:
            if f.normal() @ (f.co.mean(0) - c) < 0:
                f.co, f.uv = f.co[::-1], f.uv[::-1]
            f.uv = (f.uv - f.uv.min(0) if len(f.co) > 4 else f.uv) * .62 + (.1 + i * .77 % 2.4, .1 + i * .37 % .8)
            f.tint = shade
            f.mat = "redwall"
        if pale:                                                 # the smeared place of the picture `daub`
            for f in faces:
                f.uv, f.mat, f.tint = smeared(f.uv), "daub", 1.15
        b.put("redwall", [h for f in faces for h in halves(f)], "wall", .600 + .0022 * i).way = (0, 0, .5)


def floor(b):
    """Boards across, cut to the round of the drum, one iron frame round the hole; a lip of dry clay at the wall."""
    n, r = 26, 2.02
    lines = [-2.02, -1.66, -1.34, -1.00, -.70, -.33, .03, .36, .70, 1.05, 1.37, 1.72, 2.04]     # a joint under the iron at each side of the hole, never beside it
    ring = lambda q, z: [way(k * math.tau / n) * (q * (1 + .02 * math.sin(k * 2.7))) + UP * (z + .03 * math.sin(k * 1.9)) for k in range(n)]  # noqa: E731
    a, c = ring(2.24, FLOOR + .20), ring(1.90, FLOOR + .09)
    d = ring(1.88, FLOOR - .05)
    faces = [polygon([p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]]) for p, q in ((a, c), (c, d)) for k in range(n)]
    for f in faces:
        if f.normal()[2] < 0:
            f.co, f.uv = f.co[::-1], f.uv[::-1]
        f.tint = 1.25
    b.put("clay", faces, "ware", .598).way = (0, 0, 0)
    for i, (y, y1) in enumerate(zip(lines, lines[1:])):
        g, w, m = rnd(i, 31), y1 - y, (y + y1) / 2
        x = math.sqrt(max(.05, r * r - min(abs(y), abs(y + w), abs(m)) ** 2)) + .04       # under the lip of clay
        holed = abs(m) < .70
        for x0, x1 in [(-x, -HATCH - .02), (HATCH + .02, x)] if holed else [(-x, x)]:
            z = FLOOR + g.uniform(-.025, .025)
            p = b.beam("board", (x0, m, z - .06), (x1, m, z - .06 + g.uniform(-.02, .02)), w - .035, .12, across=(0, 1, 0), phase="ware", solid=False)
            p.at = .582 + .0012 * i
            tinted(p, g.uniform(.85, 1.2))
    ring = lambda q, z: [way(k * math.tau / 12) * q + UP * z for k in range(12)]  # noqa: E731
    dark_ = [polygon(ring(1.0, FLOOR - .62))]                       # a dark tray under the boards, from the wall to the wall: nothing shines through
    for p, q in ((ring(2.50, FLOOR - .15), ring(1.0, FLOOR - .17)), (ring(1.0, FLOOR - .17), ring(1.0, FLOOR - .62))):
        dark_ += [polygon([p[k], p[(k + 1) % 12], q[(k + 1) % 12], q[k]]) for k in range(12)]
    for f in dark_:
        m, no = f.co.mean(0), f.normal()
        if no[2] < -.5 or abs(no[2]) < .5 and no[:2] @ m[:2] > 0:
            f.co, f.uv = f.co[::-1], f.uv[::-1]
    ends = [-9, *lines[1:-1], 9]
    for i, (y, y1) in enumerate(zip(ends, ends[1:])):               # each strip of it comes with the board over it
        q = [g for f in dark_ if (g := f.cut(f.co[:, 1] - y)) is not None and (g := g.cut(y1 - g.co[:, 1])) is not None and len(g.co) > 2]
        for f in q:
            f.stay = True
        b.put("void", q, "ware", .582 + .0012 * i).way = (0, 0, 0)
    h, z = HATCH, FLOOR
    for e in (-1, 1):                                            # the sides of the hole
        for p, q in (((e * (h + .04), -h, z - .22), (e * (h + .04), h, z - .22)), ((-h, e * (h + .04), z - .22), (h, e * (h + .04), z - .22))):
            t = b.beam("board", p, q, .08, .42, across=(1, 0, 0) if p[0] == q[0] else (0, 1, 0), phase="ware", solid=False)
            t.at = .604
            tinted(t, .32)
    p = b.beam("darklog", (-h, .10, z - .16), (h, .06, z - .14), .20, .14, across=(0, 1, 0), phase="ware", solid=False)
    p.at = .606
    tinted(p, .42)
    faces = []
    for e in (-1, 1):
        strap(b, faces, vec(-h - .36, e * (h + .16), z + .07), vec(h + .36, e * (h + .16), z + .07), .36, .15, vec(0, 1, 0))
        strap(b, faces, vec(e * (h + .16), -h, z + .06), vec(e * (h + .16), h, z + .06), .36, .13, vec(1, 0, 0))
        for t in (-.68, -.23, .23, .68):
            rivet(faces, vec(t, e * (h + .16), z + .145), UP, .055)
        for t in (-.23, .23):
            rivet(faces, vec(e * (h + .16), t, z + .125), UP, .055)
    b.put("oldiron", tint_all(faces, 1.15), "ware", .700)
    p = b.log((0, .02, z - .3), (.05, 0, z + .42), .065, .34, (), "ware", "oldiron", n=5, at=.705)
    for f in p.faces:
        f.mat = "oldiron"


def tint_all(faces, tint):
    for f in faces:
        f.tint = tint
    return faces


def dark(b, corners, at):
    """The dark behind an opening; it stays, however little is seen of it."""
    f = polygon(corners)
    f.stay = True
    b.put("void", [f], "ware", at).way = (0, 0, 0)


def lengthwise(f, mat="darklog"):
    """A face of a beam with the grain of the bark along it: a beam runs along u, the picture of a log along v."""
    return Face(f.co, np.stack([-f.uv[:, 1], f.uv[:, 0]], 1), f.no, mat)


def timber(b, faces, a, c, wide, thick, across, tint=1.0):
    """A thick worn beam of a frame."""
    p = b.beam("darklog", a, c, wide, thick, across, solid=False)
    b.pieces.remove(p)
    faces += tint_all([lengthwise(f, "wornlog") for f in p.faces], tint * .72)


def window(b, a, at):
    """Four beams, the upper and the lower one over the ends of the others, and three bars with one across."""
    o, s, (h, z0, z1) = way(a), along(a), WINDOW
    g, faces = rnd(a, 12), []
    face = lambda x, z, e: o * (radius(z) + .02 + e) + s * x + UP * z  # noqa: E731
    for e in (-1, 1):
        timber(b, faces, face(e * (h + .19), z0 - .20, -.06), face(e * (h + .19) + g.uniform(-.03, .03), z1 + .16, -.06), .39, .46, s)
    for z, w in ((z0 - .10, .30), (z1 + .13, .34)):
        t = g.uniform(-.035, .035, 2)
        timber(b, faces, face(-h - .40, z + t[0], .0), face(h + .40, z + t[1], .0), .48, w, o, 1.1)
        for e in (-1, 1):
            rivet(faces, face(e * (h + .20), z, .25), o, .055)
    b.put("wornlog", faces, "ware", at)
    bars = []
    for x in (-.5, 0, .5):
        strap(b, bars, face(x * h * 1.05, z0 - .05, -.12), face(x * h * 1.05 + g.uniform(-.02, .02), z1 + .05, -.12), .07, .07, o)
    strap(b, bars, face(-h, (z0 + z1) / 2, -.07), face(h, (z0 + z1) / 2 + .03, -.07), .06, .07, o)
    b.put("oldiron", bars, "ware", at + .004)
    rows = [z0 - .10, *[z for z in ROWS if z0 < z < z1 - .3], z1 + .10]   # the dark comes with the rows of the wall round it, never at once
    box = lambda x, z, e: o * (radius(z) - e) + s * x + UP * z  # noqa: E731
    w = h + .045
    for lo, hi in zip(rows, rows[1:]):
        q = [[box(-w, lo, .12), box(-w, lo, .60), box(-w, hi, .60), box(-w, hi, .12)], [box(w, lo, .60), box(w, lo, .12), box(w, hi, .12), box(w, hi, .60)],
             [box(-w, lo, .60), box(w, lo, .60), box(w, hi, .60), box(-w, hi, .60)]]
        if lo == rows[0]:
            q.append([box(-w, lo, .12), box(w, lo, .12), box(w, lo, .60), box(-w, lo, .60)])
        if hi == rows[-1]:
            q.append([box(-w, hi, .60), box(w, hi, .60), box(w, hi, .12), box(-w, hi, .12)])
        q = [polygon(c) for c in q]
        c = box(0, (lo + hi) / 2, .40)
        for f in q:
            f.stay = True
            if f.normal() @ (c - f.co.mean(0)) < 0:
                f.co, f.uv = f.co[::-1], f.uv[::-1]
        b.put("void", q, "ware", hour(PARTS * next(i for i, z in enumerate(ROWS) if z >= hi - .25) - 1)).way = (0, 0, 0)


def door(b):
    """A low leaf of crooked planks with two bands of iron, in a frame of thick beams."""
    h, z0, z1 = DOOR
    foot, head = radius(.2), radius(2.8) + .02
    front = lambda x, z, e: vec(x, -(foot + (head - foot) * z / 3) - e, z)  # noqa: E731
    faces = []
    for e in (-1, 1):
        timber(b, faces, front(e * (h + .14), -.05, -.20), front(e * (h + .12), z1 + .08, -.20), .33, .62, vec(1, 0, 0))
        for z in (.75, 2.05):
            rivet(faces, front(e * (h + .14), z, .13), (0, -1, 0), .06)
    b.put("wornlog", faces, "ware", .150)
    faces = []
    timber(b, faces, front(-h - .36, z1 + .17, -.14), front(h + .38, z1 + .21, -.14), .66, .36, vec(0, 1, 0), 1.12)
    for e in (-1, 1):
        rivet(faces, front(e * (h + .16), z1 + .22, .21), (0, -1, 0), .075)
    b.put("wornlog", faces, "ware", .285)
    faces = []
    timber(b, faces, front(-h - .28, .06, -.02), front(h + .28, .05, -.02), .62, .16, vec(0, 1, 0), .9)
    b.put("wornlog", faces, "ware", .160)
    x, faces, g = -h, [], rnd(6, 6)
    for i, w in enumerate((.35, .31, .36, .30)):
        p = b.beam("darklog", front(x + w / 2, .13, -.36), front(x + w / 2, z1 - g.uniform(.0, .08), -.36), w - .03, .11, vec(1, 0, 0), solid=False)
        b.pieces.remove(p)
        faces += tint_all([lengthwise(f) for f in p.faces], g.uniform(.55, .78))
        x += w
    for z in (.55, 1.50, 2.36):
        strap(b, faces, front(-h, z, -.28), front(h, z + .02, -.28), .06, .20, vec(0, 1, 0))
        for t in (-.50, -.18, .16, .50):
            rivet(faces, front(t, z + .01, -.245), (0, -1, 0), .055)
    b.put("darklog", faces, "ware", .720)
    q = [front(x, z, -.55) for x, z in ((-h - .1, 0), (h + .1, 0), (h + .1, z1 + .2), (-h - .1, z1 + .2))]
    dark(b, q, .718)


def stub(b, a, z, r, start, end, at):
    """The end of a beam that sticks out of the wall."""
    d, g = way(a), rnd(a, z)
    tinted(b.log(d * start + UP * z, d * end + UP * (z + g.uniform(-.05, .05)), r * g.uniform(.94, 1.06), 0, (), "wall", "wornlog", n=7, at=at, thin=1.0), .55)


def horn(b, a, at):
    """It grows out of the drum over the end of a beam, bends up, rope round its root and once round its upper half."""
    d, g = way(a), rnd(a, 7)
    lean = along(a) * g.uniform(-.12, .12)
    root, tip, bend = d * 2.55 + UP * 11.10, d * (3.80 + g.uniform(-.06, .05)) + lean + UP * (13.95 + g.uniform(-.25, .2)), d * .62 - UP * .84
    p = b.horn(root, tip, .45, bend, 10, 9, "ware", at, full=.62)
    for f in p.faces:                                            # stained from its root up, no two alike
        up = float(np.clip(f.uv[:, 1].mean(), 0, 1))
        f.tint = float(np.interp(up, (0, .30, .55, 1), (.62, .74, .94, 1.05))) * (1 + .14 * math.sin(up * 19 + a * 5) + .10 * math.sin(f.co[:, 0].mean() * 23 + f.co[:, 2].mean() * 9))
    path = lambda t: root * (1 - t) ** 2 + ((root + tip) / 2 + bend * 2) * 2 * t * (1 - t) + tip * t * t  # noqa: E731
    for t, turns, thick in ((.27, 4, .10), (.68, 3, .05)):
        r = .45 * (1 - t) ** .62 * (1 + .06 * math.cos(t * 9))
        p.faces += b.rope(path(t), path(t + .02) - path(t - .02), r, turns, thick, 9)
    p.at = at


def rope(b):
    n = 40
    path = np.array([way(-i * math.tau / n) * (drum(-i * math.tau / n, 0)[:2] @ way(-i * math.tau / n)[:2] + .02) + UP * (DRUM[0] - .02 + .035 * math.sin(i * .9)) for i in range(n + 1)])
    path[-1] = path[0]
    faces = ring_tube(path, .20, 7, "rope")
    for f in faces:
        f.uv, f.tint = f.uv * (.5, 1), .85
    b.put("rope", faces, "ware", .640).way = (0, 0, .35)


def earth(b):
    """There only during the work: a ring of field stones and dug earth round the foot, open at the door. (piece, from, to)"""
    q, out = Building("earth"), []
    n, g = 24, rnd(24, 8)
    rows = [[way(i * math.tau / n) * (r * g.uniform(*e)) + UP * z for i in range(n)] for r, e, z in ((3.2, (1, 1), .10), (3.95, (.97, 1.04), .07), (4.40, (.97, 1.05), .015))]
    for a, c, at in zip(rows, rows[1:], (.025, .028)):             # trodden and dug earth
        faces = [polygon([a[i], c[i], c[(i + 1) % n], a[(i + 1) % n]]) for i in range(n)]
        faces = [f if f.normal()[2] > 0 else Face(f.co[::-1], f.uv[::-1]) for f in faces]
        out += [(q.put("mound", faces[k:k + 3]), at, .790 + .0012 * k) for k in range(0, n, 3)]      # trodden flat again bit by bit
    q.pieces.clear()
    n = 19
    for i in range(n):
        a = math.radians(26 + i * 308 / (n - 1))
        g = rnd(i, 41)
        s = g.uniform(.36, .56)
        tinted(q.stone((*(way(a) * (3.42 + s * .35))[:2], -.04), (s, s * .85, s * g.uniform(1.1, 1.5)), n=6), .95)
    out += [(p, .035 + .004 * i, .775 + .002 * i) for i, p in enumerate(q.pieces)]
    return out


def stock(at, wall=None):
    """Mud bricks, beams and horns laid out in front, each kind for itself; used up as the work goes on."""
    b, out, (x, y) = Building("stock"), [], (-8.0, -6.3)
    still = lambda e: next((m - .001 for m in MOMENTS if m < e < m + .012), e)  # noqa: E731  none on its way at the two stages
    for i in range(24):
        r, c = divmod(i, 8)
        g = rnd(i, x)
        x0, y0, z0, e = x + (c % 4) * .86, y + (c // 4) * .56, r * .36, g.uniform(-.04, .04, 4)
        q = [(x0 + e[0], y0 + e[1], z0), (x0 + .78 + e[0], y0 + e[2], z0), (x0 + .78 + e[3], y0 + .48 + e[2], z0), (x0 + e[3], y0 + .48 + e[1], z0)]
        m = np.mean(q, 0)
        b.loft("mud", q, [m + (np.array(v) - m) * .92 + UP * .362 for v in q], solid=False)
    out += [(p, .03 + .001 * i, still(.15 + .43 * (23 - i) / 24)) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for r, m in enumerate((4, 3, 2)):
        for c in range(m):
            e = rnd(r, c, x).uniform(-.12, .12)
            b.log((x + 3.9 + e, y - .5 + c * .54 + r * .27, .27 + r * .46), (x + 6.4 + e, y - .5 + c * .54 + r * .27, .27 + r * .46), .26, 0, (), mat="wornlog", n=7)
    out += [(p, .04 + .002 * i, still(.33 + .27 * (8 - i) / 9)) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for i in range(7):
        x0, z = 1.55 + (i % 4) * .76 + (.4 if i > 3 else 0), .36 + (i // 4) * .52
        p = b.horn((x0 + .25, y - .9, z), (x0 + .35, y + 1.6, z + .30), .37, (-.42, 0, -.05), 8, 6, full=.62)
        ring = np.array([f.co[0] for f in p.faces[:8]])[::-1]      # broken off the beast: a dark hollow in a rough edge
        c, d = ring.mean(0), unit(np.array(p.faces[0].co[-1]) - p.faces[0].co[0])
        inner = [c + (q - c) * .62 + d * .10 for q in ring]
        p.faces += tint_all([Face([ring[k], ring[(k + 1) % 8], inner[(k + 1) % 8], inner[k]], [(0, 0), (.3, 0), (.3, .12), (0, .12)], None, "bone") for k in range(8)], .42)
        hole = Face(inner, np.array([(.5 + .3 * math.cos(k), .5 + .3 * math.sin(k)) for k in range(8)]), None, "void")
        hole.stay = True
        p.faces.append(hole)
    out += [(p, .05 + .002 * i, .735 + .018 * (6 - i)) for i, p in enumerate(b.pieces)]
    return out


def make(level):
    b = Building("OrcTower")
    b.smoke, b.stock, b.moments = None, stock, MOMENTS
    b.dye = {"share": .55, "pure": .97}                        # one band on red-brown clay: red was lost there
    _, up = walls(b)
    n = 18
    b.put("earth", [polygon([way(k * math.tau / n) * 3.30 + UP * .05 for k in range(n)])], "base", .03).way = (0, 0, 0)
    for i, a in enumerate(STUBS):
        stub(b, a, 7.5, .25, 2.2, 2.95, .420 + .002 * i)
    for i, a in enumerate(HORNS):
        stub(b, a, 10.02, .28, 2.3, 3.22, .528 + .003 * i)
    for i, a in enumerate((-WINDOW_AT, WINDOW_AT, math.pi - WINDOW_AT, math.pi + WINDOW_AT)):
        window(b, a, .660 + .010 * i)
    door(b)
    rope(b)
    smears(b, up)
    rim(b)
    floor(b)
    for i, a in enumerate(HORNS):
        horn(b, a, .740 + .018 * i)
    b.while_working = earth(b)
    decks = (2.9, 5.6, 8.4)
    b.decks = (.100, .215, .345)
    b.scaffolds = [(4.45, -1.2, 4.45, 4.45, 0, decks, False), (4.45, 4.45, -4.45, 4.45, 0, decks, False), (-4.45, 4.45, -4.45, -1.2, 0, decks, True)]
    # each load is set down on what stands by then, never in it
    b.crane = dict(at=(7.4, -.6), hook=(1.1, -.8), head=18.0, put=(1.6, 4.0, 6.95, 9.9, 11.7, 12.9, 12.5, 12.5), over=(3.1, 5.0, 7.9, 10.9, 12.7, 13.9, 13.6, 14.9),
                   cargo=[("bricks", .55), ("logs", .845)])
    for z0, z1, r in ((0, 3.1, 3.25), (3.1, 6.0, 2.95), (6.0, NECK, 2.7), (NECK, DRUM[2], 2.95)):
        c = math.sin(math.pi / 8)
        b.hulls.append([tuple(way((k + .5) * math.pi / 4) * r + UP * z) for z in (z0, z1) for k in range(8)])
    return b


def ruin(level):
    """What is left of a destroyed tower: its ragged foot with the band, broken clay, beams, boards and horns across each other. For kit/ruin.py."""
    b, n, th = Building("OrcTower"), SIDES, .5
    top = lambda i: 1.7 + 1.0 * math.sin(i * .45 + 2.2) + .45 * math.sin(i * 1.9) + (0 if i % 7 else -.4)  # noqa: E731
    high = [max(.35, min(.5 if abs((i + n // 2) % n - n // 2) < 2 else 9, top(i))) for i in range(n)]
    faces, paint = [], []
    for i in range(n):
        a0, a1, h0, h1 = i * math.tau / n, (i + 1) * math.tau / n, high[i], high[(i + 1) % n]
        f = [tower(a0, 0), tower(a1, 0), tower(a1, h1), tower(a0, h0)]
        g = [p * ((k := 1 - th / math.hypot(*p[:2])), k, 1) for p in f]
        uv = np.array([(i * .6, 0), (i * .6 + .6, 0), (i * .6 + .6, h1), (i * .6, h0)])
        faces += [*halves(Face(f, uv, None, "redwall", .8)), *halves(Face(g[::-1], uv[::-1], None, "redwall", .7)), *halves(Face([f[3], f[2], g[2], g[3]], [(0, 0), (.6, 0), (.6, th), (0, th)], None, "mud"))]
        q = Face(f, uv, [way(a0), way(a1), way(a1), way(a0)])
        if abs((i + n // 2) % n - n // 2 + .5) > 3:
            paint.append(q)
    b.put("redwall", faces)
    coat(b, paint, "bluewall", wavy(BAND[0], .11, 1.0), wavy(BAND[1], .07, 4.0), .035, 0)
    b.put("earth", [polygon([way(k * math.tau / 14) * 2.9 + UP * .10 for k in range(14)])])
    for e in (-1, 1):                                            # posts of the door
        b.log((e * .98, -3.2, -.1), (e * 1.02, -3.15, 1.5 + .7 * e), .20, .3, (), "wall", "wornlog", n=5)
    for i in range(34):                                          # lumps of the wall, heaped inside and fallen out
        g = rnd(i, 78)
        a, r = g.uniform(0, math.tau), 5.0 * math.sqrt(g.uniform(.0, 1))
        s, z = g.uniform(.38, .82), max(0, 1.5 - r * .42)
        tinted(b.stone((*(way(a) * r)[:2], z - .1), (s, s * .8, s * .95), "redwall", "base", None, 6), g.uniform(.75, 1.05))
    for i, (x, y, z, turn, up, long, r) in enumerate(((-.5, .4, 1.9, 24, 8, 4.4, .27), (.9, -.6, 2.1, 118, 12, 4.0, .27), (.2, 1.4, 1.7, -36, 10, 4.2, .25), (3.6, 1.6, .5, 70, 6, 3.2, .25), (-3.7, -1.5, .5, 100, 5, 3.4, .27))):
        t, u = math.radians(turn), math.radians(up)
        d = vec(math.cos(t) * math.cos(u), math.sin(t) * math.cos(u), math.sin(u))
        b.log(vec(x, y, z) - d * long / 2, vec(x, y, z) + d * long / 2, r, 0, ((long * .6, 3),) if i % 2 else (), "wall", "wornlog", n=7)
    for i in range(12):                                          # boards of the floor
        g = rnd(i, 92)
        a, r, t, u = g.uniform(0, math.tau), g.uniform(.3, 2.2), g.uniform(0, math.pi), g.uniform(-.25, .25)
        c, d = way(a) * r + UP * (1.75 - r * .2 + .05 * i), vec(math.cos(t) * math.cos(u), math.sin(t) * math.cos(u), math.sin(u)) * g.uniform(.7, 1.4)
        b.beam("board", c - d, c + d, .38, .11, None, "wall", solid=False)
    for i, (x, y, dx, dy, dz) in enumerate(((-1.7, -2.2, -1.6, -1.9, .9), (2.4, -2.6, 2.3, -.8, .5), (2.7, 2.3, 1.2, 1.8, 1.0), (-2.6, 2.4, -2.0, .9, .7), (.3, .2, .8, -1.2, 2.6), (.1, 3.9, 2.4, .6, .2))):
        z = 2.0 if i == 4 else .45
        b.horn((x, y, z), (x + dx, y + dy, z + dz), .42, (0, 0, .35), 8, 5, full=.62, root=True)
    for p in b.pieces:
        p.faces = [g for g in (f.cut(f.co[:, 2] + .02) for f in p.faces) if g is not None]
    return b
