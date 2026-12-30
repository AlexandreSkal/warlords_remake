"""The Totem (BWTP) of the Orcs (T691). Metres of the model, twice those of the match: 6 x 5 m, 12 m high.

After the approved sheet (`content/art/orcs/totem/concept/character`) and `wbc2-details.md`: one thick cracked trunk, the skull of an ogre on
it with embers in its eyes, two rings of horn spikes tied round its neck, a blue band round its middle, six great horns out of the ground.
The trunk comes in four lengths that the crane sets on each other; their joints are under the band and the ropes or cannot be seen."""
import math

import numpy as np

from kit import UP, Building, Face, halves, polygon, rnd, tube, unit, vec
from round import ring_tube

GROUND, TALL = .30, 10.25            # top of the trodden earth, end of the trunk inside the skull
JOINTS = (.0, 2.95, 5.75, 8.05, TALL)
CHIN, SKULL = 8.05, 3.95             # height of the tip of the chin, and of the whole skull
SKULL_Y = -.22                       # how far the middle of the brain case stands before the axis
CRACKS = ((-97, .17, 0), (-58, .10, 1.7), (-24, .13, 3.1), (18, .15, .6), (62, .09, 4.4), (97, .16, 2.2), (138, .12, 5.3), (171, .15, 1.1), (214, .11, 3.8), (238, .08, 2.9))
# the great horns: degrees (-90 is the front), how far the root and the tip stand out, height of the tip, thickness, how far the tip turns aside
HORNS = ((-152, 1.55, 3.05, 3.55, .62, 8), (143, 1.45, 2.65, 4.75, .62, -6), (-64, 1.72, 2.38, 3.35, .52, 2), (-17, 1.62, 3.0, 3.35, .60, 6), (36, 1.45, 2.75, 4.65, .62, 0), (98, 1.62, 2.36, 3.4, .55, 4))
# spikes: degrees, height of the root, how far the tip rises, length, thickness
UPPER = ((-14, 9.15, .26, 1.18, .27), (38, 9.45, .52, 1.15, .27), (90, 9.2, .22, 1.2, .27), (142, 9.45, .52, 1.15, .27), (194, 9.15, .26, 1.18, .27))
LOWER = ((-2, 8.1, -.06, 1.2, .26), (45, 7.85, -.38, 1.12, .25), (92, 8.05, -.08, 1.2, .26), (136, 7.85, -.38, 1.12, .25), (182, 8.1, -.06, 1.2, .26), (-126, 7.72, -.45, 1.15, .27), (-54, 7.72, -.45, 1.15, .27), (-90, 7.45, -.62, .62, .17))


def way(deg):
    a = math.radians(deg)
    return vec(math.cos(a), math.sin(a), 0)


def thick(z):
    """Half of the trunk at height z: a little wider at the foot, never quite even."""
    return .80 + .10 * math.exp(-max(z, 0) / 2.2) - .004 * z + .012 * math.sin(z * 1.7) - .50 * min(1, max(0, (z - 9.5) / .5))   # hewn to a peg at the top: the skull sits on it


def ring_at(z):
    """The outline of the trunk at height z: [(place, how deep it lies in a crack 0 or 1, metres round)]."""
    out, r = [], thick(z)
    marks = sorted((c[0] + 3.2 * math.sin(z * .55 + c[2]) + 1.2 * math.sin(z * 1.9 + 2 * c[2]), c) for c in CRACKS)
    for i, (deg, (_, deep, seed)) in enumerate(marks):
        depth = deep * (.55 + .45 * math.sin(z * .8 + seed * 2.3)) + .015
        wide = 2.0 + 2.2 * depth / .17
        for d, k in ((-wide, 0), (0, 1), (wide, 0)):
            out.append((deg + d, r - depth if k else r + .012 * math.sin(deg + z), k))
        follow = marks[(i + 1) % len(marks)][0] + (360 if i == len(marks) - 1 else 0)
        for t in (.36, .68):
            a = deg + wide + (follow - deg - 2 * wide) * t
            out.append((a, r * (1 + .022 * math.sin(i * 2.4 + t * 5 + z * .6)), 0))
    return [(way(a) * q + UP * z, k, math.radians(a) * .84) for a, q, k in out]


def trunk(z0, z1, cap=True):
    """Faces of a length of the trunk with its cut top."""
    levels = np.linspace(z0, z1, max(2, round((z1 - z0) / .95) + 1))
    if z1 == TALL:
        levels = np.array([z0, 8.8, 9.5, 9.8, z1])
    rings, faces = [ring_at(z) for z in levels], []
    n = len(rings[0])
    for lo, hi in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            turn = math.tau * .84 if j == 0 else 0
            co = [lo[i][0], lo[j][0], hi[j][0], hi[i][0]]
            uv = [(q, p[2] + 1.45) for q, p in zip((lo[i][2], lo[j][2] + turn, hi[j][2] + turn, hi[i][2]), co)]   # a mark in the picture comes under the band
            crack = lo[i][1] or lo[j][1]
            no = None if crack else [unit(p * (1, 1, 0)) for p in co]
            faces.append(Face(co, uv, no, "log", .30 if crack else 1.0))
    if cap:
        top = np.array([p for p, _, _ in rings[-1]])
        faces.append(Face(top, .5 + top[:, :2] / (2 * .95), None, "logend"))
    return [h for f in faces for h in (halves(f) if len(f.co) == 4 else [f])]


def earth(b):
    """Trodden earth that swells round the foot, field stones in it: a great round one in front and one behind."""
    ring = [(math.cos(a) * 2.62 * (1 + .05 * math.sin(a * 3 + 1)), math.sin(a) * 2.02 * (1 + .05 * math.sin(a * 5))) for a in np.arange(18) * math.tau / 18]
    b.heap(ring, GROUND, .85, rough=.05, hours=(.02, .04))
    for i, (x, y, w, h) in enumerate(((-.42, -1.62, .56, 1.42), (.42, 1.48, .54, 1.30), (-1.18, -1.72, .33, .62), (1.62, -1.42, .33, .60), (-2.18, -.02, .32, .66), (2.18, .30, .34, .70),
                                      (-1.05, 1.62, .32, .62), (1.55, 1.42, .30, .55), (-2.0, 1.02, .26, .44), (-1.28, -.42, .27, .72), (1.20, -.62, .24, .66), (.25, -2.02, .22, .34), (2.28, -.72, .22, .36))):
        b.stone((x, y, .0), (w, w * .90, h), "stone", "base", .055 + .006 * i, n=11 if w > .5 else 7)
        if w > .5:                       # the two great ones are worn round
            for f in b.pieces[-1].faces:
                q = (f.co - (x, y, h * .42)) / (w, w * .9, h * .6)
                f.no = q / np.linalg.norm(q, axis=1, keepdims=True)


def knot(b, c, d, r, at, turns=2):
    """Rope round the root of a spike."""
    b.put("rope", b.rope(c, d, r, turns, .12, 8), "ware", at)


def neck(b):
    """Two rings of spikes tied to the trunk, and the ropes that hold them, crossed from one to the other."""
    for i, (z, sway, phase) in enumerate(((7.42, .07, .3), (7.62, .10, 2.4), (7.84, .20, 1.0), (7.98, .20, 4.1), (8.30, .09, 5.0), (8.50, .10, 1.9), (8.72, .10, 3.6), (9.02, .20, .4), (9.28, .20, 3.5))):
        k = 22
        a = np.arange(k + 1) * math.tau / k
        waves = 3 if sway > .15 else 1
        path = np.array([way(math.degrees(v)) * (thick(z) + .055 + .012 * (i % 2)) + UP * (z + sway * math.sin(waves * v + phase) - (.62 * max(0, -math.sin(v)) ** .7 if z > 8.9 else 0)) for v in a])   # the last two dip in front, behind the jaw
        path[-1] = path[0]
        b.put("rope", ring_tube(path, .085, 5, "rope"), "ware", .500 + .006 * i)
    for row, at in ((LOWER, .515), (UPPER, .555)):
        for i, (deg, z, rise, long, r) in enumerate(row):
            d = unit(way(deg) + UP * rise / long)
            root = way(deg) * (thick(z) - .16) + UP * z
            tip = way(deg) * (thick(z) + long) + UP * (z + rise)
            b.horn(root, tip, r, UP * .03, 10, 4, "ware", at + .004 * i, .10, .92)
            if r > .2:
                knot(b, way(deg) * (thick(z) + .13) + UP * (z + rise * .12), d, r * .79, at + .004 * i + .002)


def band(b):
    """Worn blue paint, brushed all round by hand: uneven edges."""
    n = 36
    a = np.arange(n + 1) * math.tau / n
    g = rnd(5, 27, 6)
    lo, hi = 5.24 + g.uniform(-.05, .05, n + 1), 6.32 + g.uniform(-.06, .06, n + 1)
    lo[-1], hi[-1] = lo[0], hi[0]
    faces = []
    for i in range(n):
        p, q = way(math.degrees(a[i])), way(math.degrees(a[i + 1]))
        r = thick(5.8) + .035
        co = [p * r + UP * lo[i], q * r + UP * lo[i + 1], q * r + UP * hi[i + 1], p * r + UP * hi[i]]
        u0, u1 = a[i] * .84 * .96, a[i + 1] * .84 * .96
        faces += halves(Face(co, [(u0, co[0][2]), (u1, co[1][2]), (u1, co[2][2]), (u0, co[3][2])], [p, q, q, p], "blue", .66))
        s = .80
        faces.append(Face([co[3], co[2], q * s * .9 + UP * hi[i + 1], p * s * .9 + UP * hi[i]], [(u0, 0), (u1, 0), (u1, .1), (u0, .1)], None, "blue", .7))
        faces.append(Face([p * s * .9 + UP * lo[i], q * s * .9 + UP * lo[i + 1], co[1], co[0]], [(u0, 0), (u1, 0), (u1, .1), (u0, .1)], None, "blue", .5))
    b.put("blue", faces, "ware", .672)


def horns(b, at=.775):
    for i, (deg, near, far, high, r, turn) in enumerate(HORNS):
        root, tip = way(deg) * near - UP * .15, way(deg + turn) * far + UP * high
        b.horn(root, tip, r, -way(deg) * .44 + UP * .20, 12, 13, "top", at + .022 * i, .04, .58, close=1.7)


def head(b, at, foot=None, lit=True):
    foot = vec(0, SKULL_Y, CHIN) if foot is None else foot
    return b.skull(foot, (0, -1, 0), SKULL, "ware", at, ogre=True, lit=lit)


# ---------------------------------------------------------------- the work
FIRST, CYCLE = .10, .09
down_at = lambda k: FIRST + CYCLE * (k + .60)  # noqa: E731   when load k stands in its place
gone_at = lambda k: FIRST + CYCLE * (k + 1)  # noqa: E731
HOOK_AT = 4.6                        # the hook over the foot of a load


def sling(b, foot, hook, high, wide, peg=0):
    """Four ropes from the hook down to the load, and the turns round it; wide: half of the load at a height over its foot.
    peg: the height of the turns under the shoulder of a length that is narrow at its top, where the ropes run free to the hook."""
    if peg:
        for i in range(4):
            b.beam("hay", foot + way(45 + 90 * i) * (wide(peg) + .03) + UP * peg, foot + UP * hook, .06)
        b.put("rope", b.rope(foot + UP * peg, UP, wide(peg) + .01, 2, .12, 12))
        return
    for i in range(4):
        d = way(45 + 90 * i)
        b.beam("hay", foot + d * wide(high) + UP * high, foot + UP * hook, .06)
        b.beam("hay", foot + d * wide(high) + UP * high, foot + d * wide(high * .30) + UP * high * .30, .06)
    b.put("rope", b.rope(foot + UP * high * .30, UP, wide(high * .30) + .01, 2, .12, 12))


def load_of(k):
    def trunk_part(b, foot, hook):
        z0, z1 = JOINTS[k], JOINTS[k + 1]
        p = b.put("log", trunk(z0, z1), None)
        for f in p.faces:
            f.co = f.co + foot - UP * z0
        sling(b, foot, hook, z1 - z0, lambda h: thick(z0 + h) + .035, 1.25 if k == 3 else 0)

    def skull_part(b, foot, hook):
        head(b, None, foot + vec(0, SKULL_Y, 0), False)
        faces = head(Building("skull"), None, vec(0, SKULL_Y, 0), False).faces
        points = np.concatenate([f.co for f in faces])
        turns = np.arange(24) * math.tau / 24
        way_of = np.stack([np.cos(turns), np.sin(turns)], 1)
        middle = np.array((0, SKULL_Y + .02))

        def outside(level, deg):
            """Just outside the bone, on a cut that lies lower behind than in front by the slope of `level`."""
            z, slope = level
            at = points[abs(points[:, 2] - z + slope * (points[:, 1] - SKULL_Y)) < .16][:, :2] - middle
            wide = (at @ way_of.T).max(0) + .05
            d = way(deg)[:2]
            q = middle + d * min(w / (d @ n) for w, n in zip(wide, way_of) if d @ n > .3)
            return foot + vec(*q, z - slope * (q[1] - SKULL_Y))
        levels = ((2.72, .34), (3.25, .10), (3.68, 0))       # over the brow and under the back of the head; the ropes run over the bone
        for i in range(4):
            line = [outside(v, 45 + 90 * i) for v in levels] + [foot + UP * hook]
            for p, q in zip(line, line[1:]):
                b.beam("hay", p, q, .06)
        path = np.array([outside(levels[0], v) for v in np.linspace(0, 360, 25)])
        path[-1] = path[0]
        b.put("rope", ring_tube(path, .07, 5, "rope"))
    return skull_part if k == 4 else trunk_part


def bare(b, foot, hook):
    """Only the hook with two loose ropes."""
    for e in (-1, 1):
        b.beam("hay", foot + UP * (hook - 1.3) + vec(e * .16, .05 * e, 0), foot + UP * hook, .06)


def stock(at, wall=None):
    """What waits in front, each kind for itself: lengths of the trunk, the great horns, spikes and rope. Used up as the work goes on."""
    q, out = Building("stock"), []
    for k in range(4):                   # the lengths of the trunk, each until the crane takes it
        long = JOINTS[k + 1] - JOINTS[k]
        x, y = -7.4 + 2.0 * k, -5.2
        q.log((x, y - long / 2, .86), (x, y + long / 2, .86), .84, 0, ((long * .25, 2), (long * .75, 2)), n=12, thin=.98, wobble=.02)
        out += [(p, .025 + .004 * k, FIRST + CYCLE * k + .004) for p in q.pieces]
        q.pieces.clear()
    p = head(q, None, vec(0, 0, 0), False)      # the skull lies on the back of its head and looks at the sky
    for f in p.faces:
        f.co = np.stack([f.co[:, 0], f.co[:, 2] - .55 * SKULL, -f.co[:, 1]], 1)
        f.no = np.stack([f.no[:, 0], f.no[:, 2], -f.no[:, 1]], 1)
    low = p.low()
    for f in p.faces:
        f.co = f.co + (.75, -5.3, -low - .04)
    out += [(p, .05, FIRST + CYCLE * 4 + .004)]
    q.pieces.clear()
    for i in range(6):
        p = vec(-5.6 + i * 1.12, -9.7, .60)
        q.horn(p, p + (.35, 3.2 - .35 * (i % 2), -.35), .56, (-.32, 0, 0), 10, 5, full=.62, root=True)
    out += [(p, .04 + .003 * i, .770 + .022 * (5 - i)) for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    for i in range(13):
        r, c = divmod(i, 7)
        p = vec(1.6 + c * .50, -9.6 + r * 1.3, .24)
        q.horn(p, p + (.03, 1.15, -.10), .24, (0, 0, .02), 7, 3, full=.92, root=True)
    out += [(p, .05 + .002 * i, .51 + .006 * (12 - i)) for i, p in enumerate(q.pieces)]
    return out


def site(b):
    """Only there during the work: stones and stakes that wedge the trunk, the earth that was dug out."""
    q, out = Building("site"), []
    for i, deg in enumerate((-64, -16, 28, 112, 156, 200, 232)):     # clear of the two great stones
        d = way(deg)
        q.log(d * 1.95 + UP * .15, d * .98 + UP * 2.1, .13, 0, (), mat="darklog", n=6)
    out += [(p, .160 + .004 * i, .725 + .004 * i, "still") for i, p in enumerate(q.pieces)]
    q.pieces.clear()
    ring = [(-4.7 + math.cos(a) * 1.15, 1.7 + math.sin(a) * 1.5) for a in np.arange(10) * math.tau / 10]
    q.heap(ring, .95, .9, rough=.10, hours=(0, .008, .016))
    out += [(p, .03 + p.at, .90 + p.at, "ground") for p in q.pieces]
    return [(p, a, e) for p, a, e, _ in out]


def make(level):
    b = Building("Totem")
    b.smoke = None
    earth(b)
    for k in range(4):
        p = b.put("log", trunk(JOINTS[k], JOINTS[k + 1]), "wall", down_at(k))
        p.way = (0, 0, 0)                # the crane brings it: it is simply there when the load stands
    neck(b)
    p = head(b, down_at(4) + .0)
    p.way = (0, 0, 0)
    band(b)
    horns(b)
    for p in b.pieces:                   # nothing hangs under the ground
        if p.low() < 0:
            p.faces = [g for g in (f.cut(f.co[:, 2] + .01) for f in p.faces) if g is not None]
    for p in b.pieces:                   # the tips of the horns and the eye holes: no ray finds their thin faces, and a gap shows
        for f in p.faces:
            if p.mat == "log":           # cracks of the neck: slits let the light through
                f.stay = f.tint < .5 and f.co[:, 2].min() > 6.8
            elif p.mat == "horn":
                f.stay = f.uv[:, 1].max() > .6
            elif p.mat == "skull":
                x, y, z = f.co.mean(0)       # and the round underside at the back, over the trunk
                f.stay = (y < SKULL_Y - .2 and abs(z - CHIN - .612 * SKULL) < .42) or (y > -.35 and z < CHIN + .7 * SKULL and math.hypot(x, y) > .55)
    S = 2.85
    b.scaffolds = [(S, -.6, S, S, 0, (2.7, 5.2, 7.0), False), (S, S, -S, S, 0, (2.7, 5.2, 7.0), False), (-S, S, -S, -.6, 0, (2.7, 5.2, 7.0), True)]
    b.decks, b.leave = (.115, .235, .33), (.690, .755)
    b.moments = (.205, .415)
    b.dye = {"share": .95, "pure": .85}                       # one narrow band on brown wood: red was lost there
    b.while_working = site(b)
    b.stock = stock
    put = [JOINTS[0], *JOINTS[1:4], CHIN, 9, 9, 9]
    cargo = [(bare, FIRST + .004)]       # the first length leaves the stock as it comes on the hook
    for k in range(5):
        cargo += [(load_of(k), down_at(k)), (bare, gone_at(k))]
    b.crane = dict(at=(5.9, .9), hook=(0, 0), head=17.2, cargo=cargo, sling=HOOK_AT, down=.640, put=put, over=[1.0, 3.8, 6.6, 8.9, 10.9, 11, 11, 11])
    b.hull((-.95, .95), (-.95, .95), (0, 9.4))
    b.hull((-2.3, 2.3), (-1.9, 1.9), (0, 2.4), .4)
    b.hull((-1.2, 1.2), (-1.65, 1.0), (9.0, 12.0), .35)      # the skull, its chin, and the spikes, for the mouse
    b.hull((-.7, .7), (-1.6, -.8), (8.05, 9.4))
    b.hull((-1.7, 1.7), (-1.5, 1.7), (7.3, 9.7), .2)
    return b


def ruin(level=1):
    """What is left of a destroyed Totem (kit/ruin.py): the splintered foot of the trunk, lengths of it that fell, the dark skull on its cheek."""
    b, g = Building("Totem"), rnd(6, 91)
    earth(b)
    stump = trunk(0, 2.85, False)
    for f in stump:                      # broken off aslant, in long splinters
        for p in f.co:
            if p[2] > 2.5:
                a = math.atan2(p[1], p[0])
                p[2] += .55 * math.sin(a + .6) + .30 * math.sin(a * 7 + 1) + .22 * math.sin(a * 11) - .55
    b.put("log", stump, "wall")
    ring = sorted(((math.atan2(p[1], p[0]), p) for f in stump for p in f.co if p[2] > 1.2 and np.hypot(p[0], p[1]) > .5), key=lambda q: q[0])
    top = {}
    for a, p in ring:
        k = round(a, 2)
        top[k] = p if k not in top or p[2] > top[k][2] else top[k]
    rim, heart = [top[k] for k in sorted(top)], vec(.05, .0, 1.35)
    b.put("logend", [Face(np.array([p, q, heart]), .5 + np.array([p, q, heart])[:, :2] / 1.9, None, "logend", .55) for p, q in zip(rim, rim[1:] + rim[:1])], "wall")
    for deg, out, high, r in ((35, .62, 3.75, .20), (62, .55, 3.1, .15), (95, .66, 2.7, .17), (150, .60, 3.2, .16), (12, .60, 2.6, .13), (215, .58, 2.25, .14), (310, .60, 2.5, .15), (70, .22, 2.9, .17)):
        d = way(deg)                     # torn splinters that still stand in it, the long ones on one side
        path = np.array([d * out * .9 + UP * 1.1, d * out + UP * (1.1 + high) / 2, d * (out + .10) + way(deg + 90) * .08 + UP * high])
        b.put("log", tube(path, [r * 1.15, r * .8, 0], 5, "darklog" if deg % 2 else "log"), "wall")

    def fallen(c, turn, up, z0, z1, blue=False):
        """A length of the trunk that lies about, c: its middle."""
        q = Building("fallen")
        q.put("log", trunk(z0, z1), "wall")
        q.put("logend", [Face(np.array([p for p, _, _ in ring_at(z0)])[::-1], .5 + np.array([p for p, _, _ in ring_at(z0)])[::-1][:, :2] / 1.9, None, "logend", .8)], "wall")
        if blue:
            band(q)
        t, u = math.radians(turn), math.radians(up)
        d = vec(math.cos(t) * math.cos(u), math.sin(t) * math.cos(u), math.sin(u))
        s = unit(np.cross(d, UP))
        m = np.stack([s, np.cross(d, s), d], 1)      # the axis of the trunk lies along d
        for p in q.pieces:
            for f in p.faces:
                f.co = (f.co - UP * (z0 + z1) / 2) @ m.T + c
                f.no = None if f.no is None else f.no @ m.T
            b.pieces.append(p)

    fallen(vec(-1.75, -1.55, 1.02), 158, 8, 5.0, 7.3, True)
    fallen(vec(1.55, 1.55, 1.12), 28, -14, 8.05, 10.1)
    p = head(b, None, vec(0, 0, 0), False)           # its fire is out
    lean, roll = math.radians(-34), math.radians(38)
    rx = np.array(((1, 0, 0), (0, math.cos(lean), -math.sin(lean)), (0, math.sin(lean), math.cos(lean))))
    ry = np.array(((math.cos(roll), 0, math.sin(roll)), (0, 1, 0), (-math.sin(roll), 0, math.cos(roll))))
    m = ry @ rx
    for f in p.faces:
        f.co, f.no = f.co @ m.T, f.no @ m.T
    low = p.low()
    mid = np.concatenate([f.co for f in p.faces]).mean(0)
    for f in p.faces:
        f.co = f.co + vec(1.35 - mid[0], -1.75 - mid[1], -low - .12)
    p.phase = "wall"
    for deg, near, high, r, out in ((-152, 1.65, 2.3, .60, 1.7), (143, 1.5, 3.2, .60, 1.5), (36, 1.65, 2.6, .60, 1.5)):       # three horns still stand
        root = way(deg) * near - UP * .1
        b.horn(root, root + way(deg) * out * .8 + UP * high, r, -way(deg) * .3 + UP * .15, 10, 7, "wall", None, .04, .58, close=1.5)
    for x, y, turn, long, r in ((-.2, -2.75, 172, 3.0, .50), (2.75, .2, 74, 2.6, .46), (-1.2, 2.2, 20, 2.7, .50)):              # three lie
        d = way(turn)
        c = vec(x, y, r * .75 + .05)
        b.horn(c - d * long / 2, c + d * long / 2 - UP * r * .5, r, np.cross(UP, d) * .4, 10, 5, "wall", None, .1, .58, True)
    for i in range(10):                  # spikes, and rope that came loose
        a, q = i * 37 + g.uniform(-9, 9), g.uniform(1.7, 2.5)
        p, d = way(a) * q * (1.12, .9, 1) + UP * (.24 if q > 2.1 else .42), way(g.uniform(0, 360))
        b.horn(p - d * .5, p + d * .55 - UP * .12, .22, (0, 0, .02), 6, 3, "wall", None, .1, .92, True)
    for c, r in ((vec(-.3, -2.0, .50), .62), (vec(2.0, -.6, .55), .55)):
        path = np.array([c + way(v) * r * (1 + .12 * math.sin(v / 40)) + UP * (.05 * math.sin(v / 28) + v / 9000) for v in np.linspace(0, 640, 34)])
        b.put("rope", ring_tube(path, .08, 5, "rope"), "wall")
    for p in b.pieces:
        p.phase = "wall" if p.phase in ("ware", "top") else p.phase
        if p.low() < 0:
            p.faces = [h for h in (f.cut(f.co[:, 2] + .01) for f in p.faces) if h is not None]
    return b
