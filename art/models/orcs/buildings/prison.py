"""The Prison (BAPR) of the Orcs (T687). Metres of the model, twice those of the match: 14 x 14 m, 14.5 m high.

After the approved sheet and sides (`content/art/orcs/prison`): a round tower of red mud brick, eighteen pointed logs on it, a wreath of horns,
four iron cages that hang from beams, a steep stair between two rocks and three rows of spikes round the front half.
The cages are put together in their place, from the beam down: chains, lid, bars, floor. The two behind when the scaffold is gone."""
import math

import numpy as np

from kit import UP, Building, Face, halves, polygon, rnd, tube, unit, vec

SIDES = 30                                      # of the round wall; one of them looks to the front
ROWS = (0, .8, 1.6, 2.4, 3.5, 4.7, 5.9, 7.0, 7.9, 8.75, 9.5)
WIDE, TALL = .6, 6 / 7                          # of the picture for each side and each metre up: three times round the tower without a seam
DOOR, WINDOW = (2.4, 5.9, 1), (7.0, 8.75, 2)   # from, to, sides left open at each side of the middle one
CAGE_AT, FAR, SIDE = math.radians(37), 5.62, 3.2  # angle from the left or right, distance from the middle, width of a cage
LOW, HIGH = 3.45, 7.35
BEAM = 9.75
LOG_R, LOGS = 3.12, 18
DECKS = (2.0, 4.5, 6.6)                         # of the scaffold: no ladder is half there at the two stages


ARCS, LAID = 5, (12, 32)                          # each course goes up in five parts; the work rests after these two: the stages
MOMENTS = .2135, .3315


def hour(n):
    """When part n of the wall is laid."""
    return .135 + .005 * n + .018 * sum(n > k for k in LAID)


def radius(z):
    """Wider at the foot, as mud brick is."""
    return 3.5 + .38 * max(0, 1 - z / 4.5) ** 1.6 + .05 * math.cos(z * 1.3)


def skin(a, z):
    """Where the outside of the wall is: it swells and sinks."""
    r = radius(z) + .12 * math.sin(a * 5 + z * 1.7) * math.cos(a * 3 - z * .9) + .07 * math.sin(a * 11 + z * 2.9) + .06 * math.sin(z * 3.9 + a * 2)
    return vec(math.cos(a) * r, math.sin(a) * r, z)


def angle(i):
    return -math.pi / 2 + (i - .5) * math.tau / SIDES


def wall(b):
    thick, wide = .75, WIDE
    for k, (z0, z1) in enumerate(zip(ROWS, ROWS[1:])):
        def there(i):
            i = (i + SIDES // 2) % SIDES - SIDES // 2
            return not any(lo <= z0 and z1 <= hi and abs(i) <= n for lo, hi, n in (DOOR, WINDOW))
        first, each = 3, SIDES // ARCS            # begins right of the door
        for i in range(first, first + SIDES):
            if (i - first) % each == 0:
                faces = []
            here, last = there(i), (i - first) % each == each - 1
            i = (i + SIDES // 2) % SIDES - SIDES // 2
            if not here:
                if last and faces:
                    b.put("mudwall", faces, "wall", hour(k * ARCS + (i - first) % SIDES // each)).way = (0, 0, .7)
                continue
            a0, a1 = angle(i), angle(i + 1)
            f = [skin(a0, z0), skin(a1, z0), skin(a1, z1), skin(a0, z1)]
            g = [np.array((*(p[:2] * (1 - thick / math.hypot(*p[:2]))), p[2])) for p in f]
            uv = np.array([(i * wide, z0 * TALL), ((i + 1) * wide, z0 * TALL), ((i + 1) * wide, z1 * TALL), (i * wide, z1 * TALL)])
            def normal(a, z):
                e = .05
                return unit(np.cross(skin(a + e, z) - skin(a - e, z), skin(a, z + e) - skin(a, z - e)))
            faces += halves(Face(f, uv, [normal(a, z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))], "mudwall"))
            faces.append(Face(g[::-1], uv[::-1], None, "mudwall"))
            faces.append(Face([f[3], f[2], g[2], g[3]], [(i * wide, 0), ((i + 1) * wide, 0), ((i + 1) * wide, thick), (i * wide, thick)], None, "mudwall"))
            if not there(i - 1) or (i - first) % each == 0:
                faces.append(polygon([g[0], f[0], f[3], g[3]]))
            if not there(i + 1) or last:
                faces.append(polygon([f[1], g[1], g[2], f[2]]))
            faces.append(Face([g[0], g[1], f[1], f[0]], [(0, 0), (wide, 0), (wide, thick), (0, thick)], None, "mudwall"))
            if last:
                b.put("mudwall", faces, "wall", hour(k * ARCS + (i - first) % SIDES // each)).way = (0, 0, .7)
    # the dark behind door and window
    for lo, hi, n in (DOOR, WINDOW):                       # there when the tower is closed above
        q = [vec(math.cos(angle(i)) * 2.68, math.sin(angle(i)) * 2.68, 0) for i in range(-n - 1, n + 3)]
        b.put("void", [polygon([a + UP * (lo - .35), c + UP * (lo - .35), c + UP * (hi + .35), a + UP * (hi + .35)]) for a, c in zip(q, q[1:])], "wall", .59).way = (0, 0, 0)
    q = [[vec(math.cos(angle(i)) * r, math.sin(angle(i)) * r, WINDOW[0] + .012) for r in (2.7, 3.45)] for i in range(-WINDOW[2], WINDOW[2] + 2)]
    b.put("void", [polygon([c[0], a[0], a[1], c[1]]) for a, c in zip(q, q[1:])], "wall", .59).way = (0, 0, 0)     # a dark sill: brick would close the window for who looks from above


def ring(b, z, r, size, high, mat, at, n=36, m=7, seed=1.0, lump=.12):
    """A swollen ring of clay round the tower."""
    g = rnd(z, r, seed)
    ph = g.uniform(0, math.tau, 4)
    def place(i, j):
        a, c = i * math.tau / n, j * math.tau / m
        w = 1 + lump * math.sin(a * 7 + ph[0]) + lump * .8 * math.sin(a * 11 + c + ph[1])
        q = r + math.cos(c) * size * w
        return vec(math.cos(a) * q, math.sin(a) * q, z + math.sin(c) * high * w + .07 * math.sin(a * 5 + ph[2]))
    faces = []
    for i in range(n):
        for j in range(m):
            if math.cos((j + .5) * math.tau / m) < -.55:      # against the wall
                continue
            co, no = [], []
            for p, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                co.append(place(p, q))
                no.append(unit(np.cross(place(p + .1, q) - place(p - .1, q), place(p, q + .1) - place(p, q - .1))))
            uv = [(p * math.tau * r / n, q * .42) for p, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            faces += halves(Face(co, uv, no, mat))
    b.put(mat, faces, "wall", at)


def strap(b, faces, a, c, wide, thick, across, mat="oldiron"):
    """A flat iron band from a to c, `wide` along `across`."""
    p = b.beam(mat, a, c, wide, thick, across, solid=False)
    b.pieces.remove(p)
    for f in p.faces:
        f.mat = mat
    faces += p.faces


def rivet(faces, c, out, r=.085, n=4):
    """A low head with n sides."""
    o = unit(out)
    x = unit(np.cross(UP, o) if abs(o[2]) < .9 else np.cross(vec(1, 0, 0), o))
    y = np.cross(o, x)
    q = [c + (x * math.cos(a) + y * math.sin(a)) * r for a in np.arange(n) * math.tau / n]
    for i in range(n):
        m = unit(o * .6 + unit(q[i] + q[(i + 1) % n] - 2 * c) * .7)
        faces.append(Face([q[i], q[(i + 1) % n], c + o * r * .75], [(.1, .1), (.25, .1), (.17, .2)], [m, m, o], "oldiron"))


def link(faces, c, along, wide, r=.15, long=.27, thick=.06, n=5):
    """One link of a chain: a bent loop; wide: the way it lies open."""
    d, w = unit(along), unit(wide)
    ang = np.arange(n + 1) * math.tau / n + math.pi / n
    hoop(faces, c, [c + d * math.sin(a) * long + w * math.cos(a) * r for a in ang], np.cross(d, w), thick)


def hoop(faces, c, path, out, thick):
    """A thin three sided bar along a closed path round c."""
    for p, q in zip(path, path[1:]):
        s, t = ([o * thick, out * thick - o * thick * .6, -out * thick - o * thick * .6] for o in (unit(p - c), unit(q - c)))
        for i in range(3):
            k = (i + 1) % 3
            a, e = s[i], s[k]
            f = Face([p + a, p + e, q + t[k], q + t[i]], [(0, 0), (.08, 0), (.08, .25), (0, .25)], None, "oldiron")
            m = unit(a + e)
            faces.append(f if f.normal() @ m > 0 else Face(f.co[::-1], f.uv[::-1], None, "oldiron"))


def cage(b, turn, front, at):
    """Bands of iron riveted over each other round a dark room, on two chains; turn: the way from the tower."""
    g = rnd(turn, 3.0)
    d = vec(math.cos(turn), math.sin(turn), 0)
    lean = g.uniform(-.025, .025, 2)
    s0, u0 = np.cross(UP, d), UP
    u = unit(u0 + d * lean[0] + s0 * lean[1])
    s = unit(np.cross(u, d))
    d2 = np.cross(s, u)
    c, h, top = d * FAR, SIDE / 2, d * FAR + UP * HIGH
    at_ = lambda x, y, z: top + d2 * x + s * y - u * (HIGH - z)  # noqa: E731
    faces, bars, parts = [], (-.52, 0, .52), {}
    def part(name):                                           # what is made from here on belongs to it
        nonlocal faces
        faces = parts.setdefault(name, [])
    part("post")
    levels = np.linspace(LOW + .2, HIGH - .2, 5)
    for x in (-1, 1):
        for y in (-1, 1):                                     # corners: an angle of two plates
            strap(b, faces, at_(x * (h - .04), y * (h - .04), LOW), at_(x * (h - .04), y * (h - .04), HIGH), .30, .30, d2)
    back = -d2
    for o, w in ((d2, s), (back, -s), (s, -d2), (-s, d2)):     # each side: out, along
        name = f"side{len(parts)}"
        side = lambda t, z, e: top + o * (h + e) + w * t - u * (HIGH - z)  # noqa: E731
        for k, z in enumerate(levels):
            part(f"band{4 - k}")
            high = .42 if k in (0, 4) else .25
            j = g.uniform(-.05, .05, 2) * (0 < k < 4)
            strap(b, faces, side(-h - .06, z + j[0], .03), side(h + .06, z + j[1], .03), .10, high, o)
            for t in (-h + .06, h - .06):
                rivet(faces, side(t, z + j[0], .08), o, .10)
        part(name)
        for q in bars:
            j = g.uniform(-.06, .06, 2)
            strap(b, faces, side(q * h + j[0], LOW + .1, -.06), side(q * h + j[1], HIGH - .1, -.06), .10, .26, o)
            for z in levels if o is not back else ():         # none towards the tower, nobody sees them
                rivet(faces, side(q * h + j.mean(), z, .08), o, .085, 3)
    for z, name in ((LOW, "floor"), (HIGH, "lid")):           # plates with a rim
        part(name)
        q = [at_(x * (h + .10), y * (h + .10), z - .07) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p = b.loft("oldiron", q, [v + u * .16 for v in q], solid=False)
        b.pieces.remove(p)
        faces += [Face(f.co, f.uv, None, "oldiron") for f in p.faces]
    low = [at_(x * h * .97, y * h * .97, HIGH + .09) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    p = b.loft("oldiron", low, [at_(x * h * .42, y * h * .42, HIGH + .42) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], solid=False)
    b.pieces.remove(p)
    faces += [Face(f.co, f.uv, None, "oldiron") for f in p.faces]
    for q in (-.8, -.27, .27, .8):
        for x, y in ((q, -.9), (q, .9), (-.9, q), (.9, q)):
            rivet(faces, at_(x * h, y * h, HIGH + .13), u, .13)
    o, w = (-s if d[0] > 0 else s) if front else d2, None      # the side towards the viewer: a lock with a ring
    w = np.cross(UP, o)
    face = lambda t, z, e: top + o * (h + e) + w * t - u * (HIGH - z)  # noqa: E731
    part("lock")
    strap(b, faces, face(-.30, 5.40, .14), face(.30, 5.40, .14), .16, .50, o)
    link(faces, face(0, 4.92, .20), u, w, .34, .40, .085, 7)
    # chains up to the beam: the last link lies round it
    part("chain")
    for t in (-.62, .62):
        a, e = c + d * t + UP * (HIGH + .42), c + d * (t * 1.06) + UP * (BEAM - .36)
        n = 4
        for i in range(n):
            link(faces, a + (e - a) * (i + .35) / n, e - a, d if i % 2 else s0, .16, .33, .06)
        loop = [c + d * t * 1.06 + UP * BEAM + (s0 * math.cos(v) + UP * math.sin(v)) * .50 for v in (np.arange(7) + .0) * math.tau / 6]
        hoop(faces, c + d * t * 1.06 + UP * BEAM, loop, d, .07)
    order = ["chain", "lid", "post", *(k for k in parts if k.startswith("side")), *(f"band{k}" for k in range(5)), "floor", "lock"]
    for k, name in enumerate(order):                          # hung on the beam from above, piece after piece
        p = b.put("oldiron", [h_ for f in parts[name] for h_ in halves(f)], "ware", at + .0042 * k)
        p.way = (0, 0, 0) if name == "chain" else (0, 0, -.45)


def stair(b):
    """Six steep steps of brick, uneven and worn."""
    n, y0, y1, hours = 6, -7.0, -3.5, (.14, .155, .225, .245, .265, .285)
    for i in range(n):
        g = rnd(i, 7)
        z, y, w = DOOR[0] * (i + 1) / n, y0 + (y1 - y0) * i / n, 1.95 - .10 * i
        e = g.uniform(-.09, .09, 4)
        u = DOOR[0] * i / n - .06                  # each lies on the one below
        lo = [(-w + e[0], y + e[2], u), (w + e[1], y + e[3], u), (w, y1, u), (-w, y1, u)]
        hi = [(-w + e[0] + .05, y + e[2] + .08, z + e[1] * .3), (w + e[1] - .05, y + e[3] + .08, z + e[0] * .3), (w - .05, y1, z), (-w + .05, y1, z)]
        p = b.loft("mudwall", lo, hi, "wall", solid=False, along=(1, 0, 0))
        p.at = hours[i]
        nose = [(-w - .10 + e[0], y - .10 + e[2], z - .13 + e[1] * .3), (w + .10 + e[1], y - .10 + e[3], z - .13 + e[0] * .3), (w + .06, y + .85, z - .13), (-w - .06, y + .85, z - .13)]
        p = b.loft("mud", nose, [np.array(v) + (.03 * (1 if v[0] < 0 else -1), .03, .17) for v in nose], "wall", solid=False)   # a worn tread that stands out
        p.at = hours[i] + .005


def rock(b, x, y, size, high, n=7):
    b.rocks = getattr(b, "rocks", []) + [(x, y, size)]
    b.stone((x, y, -.05), (size, size * .88, high), "stone", "base", None, n)


def stock(at, wall):
    """Bricks, logs and horns laid out in front, each kind for itself, used up as the work goes on."""
    b, out, (x, y) = Building("stock"), [], at
    still = lambda e: next((m - .001 for m in MOMENTS if m < e < m + .012), e)  # noqa: E731  none on its way at the two stages
    for i in range(24):
        r, c = divmod(i, 8)
        g = rnd(i, x)
        x0, y0, z0, e = x + (c % 4) * 1.02, y + (c // 4) * .60, r * .40, g.uniform(-.05, .05, 4)          # one worn brick of mud each
        q = [(x0 + e[0], y0 + e[1], z0), (x0 + .94 + e[0], y0 + e[2], z0), (x0 + .94 + e[3], y0 + .54 + e[2], z0), (x0 + e[3], y0 + .54 + e[1], z0)]
        m = np.mean(q, 0)
        b.loft("mud", q, [m + (np.array(v) - m) * .86 + UP * .37 for v in q], solid=False)
    out += [(p, .03 + .001 * i, still(.16 + .27 * (23 - i) / 24)) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for r, m in enumerate((4, 3, 2)):
        for c in range(m):
            e = rnd(r, c, x).uniform(-.2, .2)
            b.log((x + 9.6 + e, y - 1.5 + c * .82 + r * .41, .41 + r * .70), (x + 13.0 + e, y - 1.5 + c * .82 + r * .41, .41 + r * .70), .40, 1.0, (), mat="log", n=7)
    out += [(p, .04 + .002 * i, .455 + .09 * (8 - i) / 9) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for i in range(6):
        b.horn((x + 15.4 + (i % 3) * .9, y - 1.5, .36 + (i // 3) * .55), (x + 15.5 + (i % 3) * .9, y + 1.5, .30 + (i // 3) * .55), .40, (0, 0, .16), 6, 3)
    out += [(p, .05 + .002 * i, .60 + .10 * (5 - i) / 6) for i, p in enumerate(b.pieces)]
    return out


def make(level):
    b = Building("Prison")
    b.smoke, b.stock = None, stock
    b.moments = MOMENTS                            # foundation, half built
    top = 14.75                                    # over the tips of the logs once they stand
    puts, overs = [1.75, 3.65, 7.15, 9.7, top, top, top, top], [2.85, 5.3, 8.5, 10.9] + [top + 1.1] * 4      # over the wall of that hour
    b.crane = dict(at=(8.41, 1.0), hook=(2.81, .6), head=18.1, put=puts, over=overs, cargo=[("bricks", .46), ("logs", .84)])
    wall(b)
    stair(b)
    floor = [vec(math.cos(a) * 3.55, math.sin(a) * 3.55, .06) for a in np.arange(18) * math.tau / 18]
    b.put("earth", [polygon(floor)], "base", .03)
    # boulders: two tall ones at the stair, the others round the foot
    for e in (-1, 1):
        rock(b, e * 2.95, -4.45, 1.05, 2.5, 8)
        rock(b, e * 2.72, -4.65, .66, 3.9 if e > 0 else 3.5, 7)
        rock(b, e * 2.95, -5.85, .80, 1.9 if e > 0 else 1.5)
        rock(b, e * 2.85, -5.75, .48, 2.7 if e > 0 else 2.2, 6)
        rock(b, e * 3.95, -3.3, .95, 1.9)
        rock(b, e * 2.35, -6.85, .5, .85)
    for i in range(19):
        a = math.radians(-28 + i * 236 / 18)
        g = rnd(i, 5)
        s = g.uniform(.42, .68) if i % 4 else g.uniform(.85, 1.0)
        r = 3.95 + s * .28
        rock(b, math.cos(a) * r, math.sin(a) * r, s, s * g.uniform(1.0, 1.35) if i % 4 else g.uniform(1.35, 1.75), 6 if i % 4 else 7)
    # door: a frame of rough poles under a broken clay arch, wooden bars
    for e in (-1, 1):
        b.log((e * 1.12, -3.58, 2.3), (e * 1.10, -3.50, 5.95), .20, phase="ware", n=6, at=.72)
    b.log((-1.45, -3.60, 5.82), (1.45, -3.60, 5.78), .22, phase="ware", n=6, at=.735)
    arch = np.array([(-1.62, 2.2), (-1.50, 3.1), (-1.58, 4.1), (-1.46, 5.1), (-1.40, 5.85), (-.85, 6.22), (-.25, 6.10), (.25, 5.86), (.75, 6.15), (1.36, 6.02), (1.50, 5.2), (1.44, 4.2), (1.60, 3.2), (1.62, 2.2)])
    fat = (.40, .30, .36, .28, .42, .40, .36, .48, .34, .44, .30, .38, .28, .40)                       # one broken arch of clay, it hangs down in the middle
    b.put("mud", tube(np.array([(x, -math.sqrt(3.62 ** 2 - x * x) + .02, z) for x, z in arch]), np.array(fat), 7, "mud"), "ware", .74)
    for i in range(6):
        x = -.82 + i * .328
        b.log((x, -3.22, 2.4), (x + .03 * (-1) ** i, -3.22, 5.75), .10, phase="ware", mat="darklog", n=5, at=.75 + .002 * i)
    for z in (3.35, 4.9):
        b.beam("darklog", (-1.05, -3.32, z), (1.05, -3.34, z + .05), .09, .20, across=(0, 1, 0), phase="ware", solid=False).at = .765
    # window: iron bands riveted into the wall
    faces, y = [], -3.72
    for z, h in ((6.78, .42), (8.72, .42), (7.75, .20)):
        strap(b, faces, (-1.98, y - .05, z), (1.98, y - .05, z), .16, h, vec(0, 1, 0))
    for x, w in ((-1.80, .42), (1.80, .42), (-.90, .22), (0, .22), (.90, .22)):
        strap(b, faces, (x, y, 6.62), (x, y, 8.88), .14, w, vec(0, 1, 0))
        for z in (6.78, 7.75, 8.72):
            rivet(faces, vec(x, y - .13, z), (0, -1, 0), .13 if abs(x) > 1 else .09)
    for x in (-1.80, 1.80):                       # its sides reach back into the round wall
        strap(b, faces, (x, y + .28, 6.6), (x, y + .28, 8.9), .56, .40, vec(0, 1, 0))
    for z in (6.72, 8.78):
        strap(b, faces, (-1.9, y + .24, z), (1.9, y + .24, z), .48, .26, vec(0, 1, 0))
    b.put("oldiron", faces, "ware", .70)
    # the swollen collar, the beams, the logs
    ring(b, 9.55, 3.55, .52, .62, "mud", .435)
    beams = [s * CAGE_AT if e > 0 else math.pi - s * CAGE_AT for s in (-1, 1) for e in (-1, 1)]
    for i, a in enumerate(beams):
        d = vec(math.cos(a), math.sin(a), 0)
        b.log(d * 3.0 + UP * BEAM, d * 7.05 + UP * (BEAM + .05), .33, 0, (), "wall", at=.445 + .004 * i, n=8)
    g = rnd(18, 2)
    for i in range(LOGS):
        a = -math.pi / 2 + (i + .5) * math.tau / LOGS
        d, z = vec(math.cos(a), math.sin(a), 0), 12.75 + g.uniform(-.22, .28)
        w = g.uniform(-.05, .05, 2)
        b.log(d * LOG_R + UP * 9.35, d * (LOG_R + .05) + vec(*w, 0) + UP * z, .59 * g.uniform(.98, 1.03), 1.45 + g.uniform(-.12, .15), ((2.75 + g.uniform(-.05, .05), 2),), "wall", at=.46 + .0048 * i, thin=.97)
    disc = [vec(math.cos(a) * 3.0, math.sin(a) * 3.0, 10.1) for a in np.arange(18) * math.tau / 18]
    b.put("earth", [polygon(disc)], "ware", .57)
    # a broad band of worn blue inside, brushed on the logs
    faces = []
    for i in range(LOGS):
        a = -math.pi / 2 + (i + .5) * math.tau / LOGS
        c, k = vec(math.cos(a), math.sin(a), 0) * (LOG_R + .02), 4
        for j in range(k):
            q = [math.pi + a + (v / k - .5) * 1.9 for v in (j, j + 1)]
            p = [c + vec(math.cos(v), math.sin(v), 0) * .625 for v in q]
            lo, hi = (10.75 + rnd(p[n][0], p[n][1]).uniform(-.16, .16) for n in (0, 1)), (11.75 + rnd(p[n][1], p[n][0]).uniform(-.20, .20) for n in (0, 1))
            lo, hi = list(lo), list(hi)
            n = [vec(math.cos(v), math.sin(v), 0) for v in q]
            faces.append(Face([p[0] + UP * lo[0], p[1] + UP * lo[1], p[1] + UP * hi[1], p[0] + UP * hi[0]], [(i * 1.1 + v, z) for v, z in ((j * .28, lo[0]), (j * .28 + .28, lo[1]), (j * .28 + .28, hi[1]), (j * .28, hi[0]))], [n[0], n[1], n[1], n[0]], "blue"))
    b.put("blue", [h for f in faces for h in halves(f)], "ware", .72)
    # the wreath of horns, some burnt black at the tip; none where a beam comes out
    places = [-90, -67, -52, -24, -8, 8, 24, 52, 68, 90, 112, 128, 156, 172, 188, 204, 232, 247]
    for i, deg in enumerate(places):
        a, g = math.radians(deg), rnd(deg, 4)
        d = vec(math.cos(a), math.sin(a), 0)
        side = np.cross(UP, d) * g.uniform(-.25, .25)
        out, up = g.uniform(1.25, 1.75), g.uniform(2.0, 2.9)
        root, tip, bend = d * 3.42 + UP * 9.45, d * (3.75 + out) + side + UP * (9.8 + up), d * .20 - UP * .13
        p = b.horn(root, tip, .46, bend, 6, 4, "ware", .60 + .006 * i)
        if i % 3 == 1:
            for f in p.faces:                     # the dark end of the picture is at the root: turned round
                f.uv = f.uv * (1, -1) + (0, 1)
        along = np.array([root * (1 - t) ** 2 + ((root + tip) / 2 + bend * 2) * 2 * t * (1 - t) + tip * t * t for t in (.03, .15, .27, .36)])
        fat = .88 if i % 3 == 2 else g.uniform(.95, 1.1)                 # the clay, or a pale lump, swells round its root
        b.put("mud", tube(along, np.array((.52 * fat, .68 * fat, .60 * fat, .26)), 7, "bone" if i % 3 == 2 else "mud"), "ware", .60 + .006 * i)
    # three rows of spikes round the front half
    for row, (r, high) in enumerate(((5.25, 1.55), (6.15, 1.75), (7.0, 1.6))):
        for e in (-1, 1):
            for i in range(4):
                a = math.radians(-90 + e * (33.5 - row * 5 + i * (15.5 - row * .6) + 4 * (row % 2)))
                g = rnd(a, r)
                c = vec(math.cos(a), math.sin(a), 0) * r + vec(*g.uniform(-.12, .12, 2), 0)
                if abs(c[0]) < 2.9 - .2 * row or abs(c[0]) > 6.8:
                    continue
                for _ in range(30):               # out of the boulders
                    if all(math.hypot(c[0] - x, c[1] - y) > s * 1.05 + .30 for x, y, s in b.rocks):
                        break
                    c = c + vec(e * .08, -.03 if c[1] > -6.7 else 0, 0)
                h = high * g.uniform(.88, 1.18)
                b.horn(c - UP * .12, c + vec(*(c[:2] / r * .22), h), .36, vec(*g.uniform(-.05, .05, 2), 0), 6, 3, "ware", .76 + .02 * row + .002 * i, sink=.28)
    for i, a in enumerate(beams):
        cage(b, a, i < 2, (.822, .834, .915, .925)[i])
    for p in b.pieces:                            # nothing hangs under the ground
        if p.mat in ("stone", "horn") and p.low() < 0:
            p.faces = [g for g in (f.cut(f.co[:, 2] + .02) for f in p.faces) if g is not None]
    # open in front: door and stair; the cages hang there only when it is gone
    b.scaffolds = [(5.25, -.1, 5.25, 5.25, 0, DECKS, True), (5.25, 5.25, -5.25, 5.25, 0, DECKS, False), (-5.25, 5.25, -5.25, -.1, 0, DECKS, False)]
    b.hull((-3.9, 3.9), (-3.9, 3.9), (0, 9.4), .3)
    b.hull((-3.7, 3.7), (-3.7, 3.7), (9.4, 14.2), .5)
    b.hull((-3.6, 3.6), (-7.0, -3.8), (0, 2.6), (.6, .3))
    for a in beams:
        x, y = math.cos(a) * FAR, math.sin(a) * FAR
        b.hull((x - 1.9, x + 1.9), (y - 1.9, y + 1.9), (LOW, 8.0), .3)
    b.dye = {"share": 1.5, "pure": .85}                        # the band lies in the shade of the logs, and red was lost there
    return b


def laid(b, first, turn, shift, share=1.0):
    """The pieces of b from number `first` on, turned (degrees about x, y, z) and moved. For the ruin."""
    x, y, z = (math.radians(v) for v in turn)
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    m = rz @ ry @ rx * share
    for p in b.pieces[first:]:
        p.faces = [Face(f.co @ m.T + shift, f.uv, None if f.no is None else f.no @ m.T / share, f.mat) for f in p.faces]


def ruin(level):
    """What is left of a destroyed Prison: the ragged foot of the tower, its logs across each other, two cages that fell, the rocks and some spikes."""
    b, thick, wide = Building("Prison"), .75, WIDE
    top = lambda i: 1.5 + 1.25 * math.sin(i * .42 + 1.2) + .55 * math.sin(i * 1.9) + (0 if i % 7 else -.5)  # noqa: E731
    faces = []
    for i in range(SIDES):
        a0, a1, h0, h1 = angle(i), angle(i + 1), max(.35, top(i)), max(.35, top(i + 1 if i + 1 < SIDES else 0))
        if i in (0, 1, SIDES - 1):
            h0, h1 = min(h0, .5), min(h1, .5)
        f = [skin(a0, 0), skin(a1, 0), skin(a1, h1), skin(a0, h0)]
        g = [np.array((*(p[:2] * (1 - thick / math.hypot(*p[:2]))), p[2])) for p in f]
        uv = np.array([(i * wide, 0), ((i + 1) * wide, 0), ((i + 1) * wide, h1 * TALL), (i * wide, h0 * TALL)])
        faces += [*halves(Face(f, uv, None, "mudwall")), *halves(Face(g[::-1], uv[::-1], None, "mudwall")), *halves(Face([f[3], f[2], g[2], g[3]], [(0, 0), (wide, 0), (wide, thick), (0, thick)], None, "mud"))]
    b.put("mudwall", faces)
    floor = [vec(math.cos(a) * 3.2, math.sin(a) * 3.2, .10) for a in np.arange(14) * math.tau / 14]
    b.put("earth", [polygon(floor)])
    for i in range(3):                            # the lower half of the stair
        z, y, w = DOOR[0] * (i + 1) / 6, -7.0 + 3.5 * i / 6, 1.95 - .10 * i
        b.box("mud", (-w, w), (y, -3.5), (z - .46, z), solid=False)
    for x, y, s, h in ((-2.95, -4.45, 1.05, 2.5), (2.95, -4.45, 1.05, 2.5), (2.72, -4.65, .66, 2.9), (-2.95, -5.85, .8, 1.5), (2.95, -5.85, .8, 1.9), (3.95, -3.3, .95, 1.9), (-3.95, -3.3, .95, 1.9)):
        rock(b, x, y, s, h)
    for i in range(0, 19, 2):
        a, g = math.radians(-28 + i * 236 / 18), rnd(i, 5)
        s = g.uniform(.5, 1.05)
        rock(b, math.cos(a) * 4.3, math.sin(a) * 4.3, s, s * g.uniform(1.0, 1.7), 6)
    for i, (x, y, z, turn, lean, long) in enumerate(((-.6, .6, .8, 20, 12, 4.6), (1.0, 1.2, 1.3, 75, 20, 4.4), (-1.6, -.8, 1.5, 118, 9, 4.8), (.9, -1.4, 1.0, 160, 24, 4.2), (-4.6, 2.2, .75, 65, 5, 4.6),
                                                     (.4, 4.9, .7, 8, 4, 4.4), (4.9, 1.0, .8, 100, 6, 4.0), (-.4, -.3, 2.3, 48, 14, 4.6), (1.5, 2.6, 2.3, -35, 17, 4.0))):
        d = vec(math.cos(math.radians(turn)) * math.cos(math.radians(lean)), math.sin(math.radians(turn)) * math.cos(math.radians(lean)), math.sin(math.radians(lean)))
        c = vec(x, y, z)
        b.log(c - d * long / 2, c + d * (long / 2 - 1.2), .52, 1.3, ((long * .55, 2),) if i % 2 else (), n=7)
    for i in range(16):                           # loose lumps of the wall
        g = rnd(i, 77)
        a, r = g.uniform(0, math.tau), g.uniform(.4, 5.6)
        if math.sin(a) * r < -4.6 and abs(math.cos(a) * r) < 2.2:
            continue
        s = g.uniform(.35, .75)
        b.stone((math.cos(a) * r, math.sin(a) * r, .0 if r > 3.6 else .2), (s, s * .8, s), "mud", "base", None, 6)
    first = len(b.pieces)
    cage(b, 0.0, True, 0)
    del b.pieces[first]                           # its chains are torn off
    laid(b, first, (0, 0, 0), vec(-FAR, 0, -LOW))
    laid(b, first, (14, 21, 33), vec(-4.7, -1.6, .75))
    first = len(b.pieces)
    cage(b, 0.0, True, 0)
    del b.pieces[first]
    laid(b, first, (0, 0, 0), vec(-FAR, 0, -LOW))
    laid(b, first, (96, 8, -20), vec(5.0, -1.4, 1.75))
    for i, (x, y, dx, dy, dz) in enumerate(((-2.0, 3.2, -1.5, 2.2, .5), (3.6, 3.6, 2.4, .6, .7), (1.9, -2.4, 2.0, -1.6, .6), (-3.4, -2.9, -.9, -2.0, 1.2), (.2, 2.2, .5, 1.6, 2.4))):
        b.horn((x, y, .5), (x + dx, y + dy, .4 + dz), .42, (0, 0, .3), 6, 4)
    for x, y in ((-5.6, -4.0), (-4.6, -5.4), (5.3, -4.4), (4.4, -5.6), (6.2, -3.6)):
        b.horn((x, y, 0), (x * 1.03, y * 1.03, 1.6), .36, n=6, k=3, sink=.28)
    for p in b.pieces:
        p.faces = [g for g in (f.cut(f.co[:, 2] + .02) for f in p.faces) if g is not None]
    return b
