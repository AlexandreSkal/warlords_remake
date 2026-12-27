"""The Dwarf Brewery going up (T488): every piece of the work and its hours. Plain numpy, on ../foundry/going_up.py.

One number, progress p, 0 (empty ground) to 1 (finished), gives the place of every piece, so the work stops at any moment
or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: there the approved stages stand, piece by piece. Clay, crane
and `Way` (hops of what is moved by hand) as in the Foundry and the Workshop. New here:

- `Wall`: a wall drawn in several sheets, with windows and a door. The copper frames stand first and the clay closes round
  them; the door has its centring. Shutters slide up along the bulging wall (`slide`);
- the timber ring, put together on the ground in stage 2, is pushed whole up a slipway, tips over its crest and slides on
  skids to the middle (`ring_way`). The iron ball is rolled up another one to the turret (`BALL`);
- three roofs of single shingles, laid row by row from the eaves over rafters and boards (`roof`).

    works = everything("places.pickle")     from `make_light.py ... places`, then align_places.py
    co = works.at(p)                        the corners at that progress; what is away lies deep under the ground
"""
import importlib.util
import math
import pickle
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("foundry_going_up", Path(__file__).resolve().parent.parent / "foundry/going_up.py")
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
r = f.r
FIELDS, KINDS, UP, AFTER, smooth = f.FIELDS, f.KINDS, f.UP, f.AFTER, f.smooth
chart, middle, sequence, Way = f.chart, f.middle, f.sequence, f.Way

STAGES = {1: .30, 2: .56}
FIT = .85                                        # character.py is in units of its own
D = np.array((-.7, 0, 0)) * FIT                  # middle of the hall
TOWER, TURRET = D + np.array((4.45, 3.7, 0)) * FIT, D + np.array((6.6, 3.85, 0)) * FIT
DOOR = -46                                       # degrees from the front
ONE, TWO = .290, .462                            # the approved walls take over
CLOSED, ROOFED = .718, .700                      # nobody sees the inside of the hall any more; nor that of the tower


def polar(deg, far, z=0.0, mid=D):
    return mid + (math.sin(math.radians(deg)) * far, -math.cos(math.radians(deg)) * far, z)


def radius(z):
    """Outer line of the hall."""
    return FIT * (6.43 - 1.81 * (np.maximum(0, z) / FIT / 3.4) ** 1.83)


# ---------------------------------------------------------------- the crane: that of the Tower in a mirror, 1.18 times as large
CYCLE = .13
r.TEAM = (*r.TEAM, "arch")                      # the stones of the door arch: the game dyes them (T496)
r.Crane.AT = .625                                # it swings slowly, so it sets down a little earlier than in the other buildings
FIRST = STAGES[1] - (1 + r.Crane.AT) * CYCLE
BUNDLES = FIRST + 4 * CYCLE                      # the last load: shingles
r.Crane.BASE, r.Crane.HEAD = np.array((-9.6, 2.5, 0)), 9.09
r.Crane.WHEEL, r.Crane.SPIN = np.array((-12.609, 2.5, 1.794)), -math.pi / 2 / 5.074
r.Crane.LOAD, r.Crane.PICK = 2.42, -math.radians(70)
r.Crane.HOOK = r.Crane.BASE + np.array((1, -.22, 0)) / math.hypot(1, .22) * 4.496
DECK = 3.29                                      # of the trestles


def crane():
    c = r.Crane(FIRST, CYCLE, 5, (1.7, 2.42, 3.5, 7.494, DECK + .02), (2.4, 3.2, 4.7, 8.0, 4.7))
    c.parts = (.01, .25, .44, .60, .65, .70, .86, 1)
    return c


CRANE = crane()
moves = CRANE.moves


def Works():
    return r.Works(crane())


# ---------------------------------------------------------------- the clay
class Raw(r.Raw):
    def __init__(self, data):
        self.top = next(p for p in data["stages"][1] if p["chart"] == "hall-wall-1-top-4")["spot"].reshape(-1, 3, 2)
        self.sheet = data["sheets"]["hall-wall-2-in-0"]

    def inside(self, along, z):  # there and back over the part without openings, in the units of character.py
        fold = lambda v, a, b: a + abs((v - a + b - a) % (2 * (b - a)) - (b - a))  # noqa: E731
        return np.array((fold(along, -17.8, -6.6), fold(z / FIT, .2, 3.1), 1)) @ self.sheet


class Wall(r.Round):
    """A turned wall in sheets of columns of m points, one after the other from the back round by the left."""
    EPS = 1e-8

    def __init__(self, sheets, m, home):
        self.home = np.asarray(home, float)
        parts = {k: [] for k in ("co", "uv", "no")}
        self.missing, base = [], 0
        for p in sheets:
            faces = [np.array(q) for q in p["faces"]]
            no = np.zeros((len(p["co"]), 3))
            np.add.at(no, np.concatenate(faces), p["no"])
            out = p["co"] - self.home
            bare = np.linalg.norm(no, axis=1) < 1e-6
            no[bare] = (out / np.linalg.norm(out, axis=1, keepdims=True))[bare]
            no /= np.linalg.norm(no, axis=1, keepdims=True)
            for k, v in (("co", p["co"]), ("uv", p["spot"]), ("no", no)):
                parts[k].append(np.asarray(v, float).reshape(-1, m, v.shape[1]))
            there = {(min(q) // m, min(q % m)) for q in faces}
            n = len(p["co"]) // m
            self.missing += [(base + i, j) for i in range(n - 1) for j in range(m - 1) if (i, j) not in there]
            base += n
        self.co, self.uv, self.no = (np.concatenate(parts[k]) for k in ("co", "uv", "no"))
        d = self.co[:, 0] - self.home
        a = np.arctan2(d[:, 0], -d[:, 1])
        a[0] = -math.pi
        for i in range(1, len(a)):
            a[i] = max(a[i] if a[i] > 1e-4 - math.pi else math.pi, a[i - 1] + self.EPS)
        a[a > math.pi - 1e-4] = math.pi
        self.angle, self.gap = a, np.zeros(len(a))
        self.done()

    def done(self):
        super().done()
        self.axis = np.tile(self.home[:2], (self.z.shape[1], 1))

    def like(self, angles):
        new = super().like(angles)
        new.__class__, new.home, new.missing, new.gap = Wall, self.home, [], np.zeros(len(angles))
        new.done()
        return new

    def holes(self):
        """(angles, bottom, top) of the openings: the rows without a face, group by group of columns."""
        rows = {}
        for i, j in self.missing:
            if self.z[i:i + 2, j + 1].max() - self.z[i:i + 2, j].min() > .02:
                rows.setdefault(i, []).append(j)
        out, group = [], []
        for i in sorted(rows):
            if group and self.angle[i] - self.angle[group[-1] + 1] > 1e-6:  # an opening may go over the edge of a sheet
                out.append(group)
                group = []
            group.append(i)
        out += [group] if group else []
        found = []
        for g in out:
            cols, lo, hi = sorted({*g, *(i + 1 for i in g)}), min(min(rows[i]) for i in g), max(max(rows[i]) for i in g) + 1
            found.append((self.angle[cols], self.z[cols, lo], self.z[cols, hi]))
        return found

    def cut(self, holes):
        """With a second column at both edges of every opening, so that the clay beside it ends upright."""
        a = np.sort(np.r_[self.angle, [q for h in holes for q in (h[0][0] - self.EPS / 4, h[0][-1] + self.EPS / 4)]])
        new = self.like(a)
        new.angle = a
        return new

    def set_gap(self, holes, below):
        """The openings that end under the height `below`."""
        self.gap = np.zeros(self.n)
        for a, _, top in holes:
            use = (self.angle >= a[0]) & (self.angle <= a[-1])
            if top.max() < below:
                self.gap[use] = np.interp(self.angle[use], a, top)


def tops(sheets, m, G):
    """Height of an approved wall under work at each column of G."""
    a = Wall(sheets, m, G.home)
    return np.interp(G.angle, a.angle, a.co[:, -1, 2])


def pieces_of(S, part, name=None):
    return [p for p in S if p["part"] == part and (name is None or chart(p) == name)]


def one(S, part, name):
    got = pieces_of(S, part, name)
    assert len(got) == 1, (part, name, len(got))
    return got[0]


def quiet(w, pieces, a, b):
    """Takes the place of something that looks the same."""
    for p in pieces:
        w.piece(p, a, b, (0, 0, 0), leaves=False)


def clay(w, data):
    S, raw = data["stages"], Raw(data)
    bare = lambda s, part: [p for p in S[s] if p["part"] == part and "-top" in str(p["chart"]) or p["part"] == part and "-step-" in str(p["chart"])]  # noqa: E731
    inner = lambda s, part: [p for p in S[s] if p["part"] == part and "-in-" in str(p["chart"])]  # noqa: E731
    # The hall. What the wall of the tower hides is never laid.
    hidden = lambda v: math.hypot(*(v - TOWER)[:2]) < 1.42 - .1 * min(1, v[2] / 4.4)  # noqa: E731
    skin = {s: pieces_of(S[s], "hall-wall", "hall-wall") for s in S}
    G = Wall(skin[3], 8, D)
    holes, low = G.holes(), Wall(skin[1], 8, D)
    assert len(holes) == 7, len(holes)
    known = G.angle
    extra = [a for a in low.angle if abs(known - a).min() > 1e-5]
    G = G.like(np.sort(np.r_[known, extra])).cut(holes)
    t1, t2 = tops(skin[1], 8, G), tops(skin[2], 8, G)
    door = holes[int(np.argmax([h[2].max() - h[1].min() for h in holes]))]
    t1[(t1 < .2) & (G.angle > door[0][0]) & (G.angle < door[0][-1])] = 0
    c = r.Clay(w, raw, G, .527, hidden, lambda i: G.gap[i])
    c.raise_(np.zeros(G.n), t1, (.062, .284, 4), ONE, lambda i: ONE, ONE)
    G.set_gap(holes, 9)
    c.raise_(t1, t2, (.322, .452, 8), TWO, lambda i: TWO, TWO)
    quiet(w, [*skin[1], *inner(1, "hall-wall")], ONE, TWO)
    quiet(w, bare(1, "hall-wall"), ONE, .340)
    quiet(w, [*skin[2], *inner(2, "hall-wall"), *bare(2, "hall-wall")], TWO, CLOSED)
    quiet(w, skin[3], CLOSED, AFTER)
    for p in pieces_of(S[2], "hall-wall", "reveal"):  # the worn edges of the openings
        w.piece(p, .440, CLOSED, (middle(p) - p["co"]) * .2, dur=.014, leaves=False)
    for i in range(6):
        w.piece(one(S[3], f"hall-window-{i}", "slot"), CLOSED, AFTER, (0, 0, 0))
    # Tower and turret
    skin = {s: pieces_of(S[s], "tower-wall", "tower-wall") for s in S}
    G = Wall(skin[3], 7, TOWER)
    holes = G.holes()
    assert len(holes) == 2, len(holes)
    G = G.cut(holes)
    t1, t2, t3 = tops(skin[1], 7, G), tops(skin[2], 7, G), G.z[:, -1]
    c = r.Clay(w, raw, G, .442, None, lambda i: G.gap[i])
    c.raise_(np.zeros(G.n), t1, (.070, .280, 5), ONE, lambda i: ONE, ONE)
    G.set_gap(holes, t2.min())
    c.raise_(t1, t2, (.326, .450, 6), TWO, lambda i: TWO, TWO)
    G.set_gap(holes, 9)
    c.raise_(t2, t3, (.600, .664, 4), .668, lambda i: ROOFED, ROOFED)
    quiet(w, [*skin[1], *inner(1, "tower-wall")], ONE, TWO)
    quiet(w, bare(1, "tower-wall"), ONE, .348)
    quiet(w, skin[2], TWO, .668)
    quiet(w, bare(2, "tower-wall"), TWO, .622)
    quiet(w, inner(2, "tower-wall"), TWO, ROOFED)
    quiet(w, skin[3], .668, AFTER)
    p = one(S[2], "tower-wall", "reveal")
    w.piece(p, .440, ROOFED, (middle(p) - p["co"]) * .2, dur=.014, leaves=False)
    skin = {s: pieces_of(S[s], "turret-wall", "turret-wall") for s in S}
    G = Wall(skin[3], 4, TURRET)
    t1, t2, t3 = tops(skin[1], 4, G), tops(skin[2], 4, G), G.z[:, -1]
    c = r.Clay(w, raw, G, 9)
    c.raise_(np.zeros(G.n), t1, (.084, .276, 3), ONE, lambda i: ONE, ONE)
    c.raise_(t1, t2, (.334, .448, 3), TWO, lambda i: TWO, TWO)
    c.raise_(t2, t3, (.604, .668, 4), .671, lambda i: .690, .690)
    quiet(w, skin[1], ONE, TWO)
    quiet(w, bare(1, "turret-wall"), ONE, .360)
    quiet(w, skin[2], TWO, .671)
    quiet(w, bare(2, "turret-wall"), TWO, .630)
    quiet(w, skin[3], .671, AFTER)
    # Earth beaten in the hall and filled into the foot of the tower.
    hall, foot = pieces_of(S[1], "floor")
    w.piece(hall, .046, CLOSED, (hall["co"] - D) * (-.98, -.98, 0), dur=.03, leaves=False)
    w.piece(foot, .080, .350, (0, 0, -.85), dur=.120, leaves=False)
    w.piece(pieces_of(S[2], "floor")[1], .350, ROOFED, (0, 0, -.72), dur=.080, leaves=False)
    sill = one(S[3], "door-sill", "sill")
    w.piece(sill, .130, AFTER, r.rise(sill) * .98, dur=.030)
    for i, p in enumerate(p for p in S[3] if p["part"].startswith("rail-")):
        w.piece(p, .232 + .003 * i, AFTER, (0, 0, .5), dur=.008)


# ---------------------------------------------------------------- slipways
ALONG = polar(63.4, 1) - D                       # from the hall to where the ring lies
ASIDE = np.cross(UP, ALONG)
WIDE, FOOT, CREST, TOP = 2.86, 9.6, 3.2, 4.11    # half the ring; where its slipway begins and ends, metres from the axis; height under the ring
SLOPE = (TOP - .10) / (FOOT - CREST)


def line(s):
    """Height under the ring on its slipway, s metres from the axis of the hall."""
    return min(TOP, max(.22, (FOOT - s) * SLOPE + .10))


def ring_pose(s):
    """Height of the middle of the ring and its tilt, when its middle is s metres from the axis."""
    full = math.atan(SLOPE)
    if s <= CREST:  # it tips over the crest
        tilt = full * max(0, 1 - (CREST - s) / .6)
        return TOP + (CREST - s) * math.tan(tilt), tilt
    lo, hi = 0.0, full
    if .22 + 2 * WIDE * math.sin(full) <= line(s - WIDE * math.cos(full)):
        return max(.22, (FOOT - s) * SLOPE + .10), full
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if .22 + 2 * WIDE * math.sin(mid) < line(s - WIDE * math.cos(mid)) else (lo, mid)
    return .22 + WIDE * math.sin(lo), lo


def ring_way(start, t0, t1):
    s0 = float((start - D) @ ALONG)
    way = [*np.arange(s0, CREST + .3, -.75), CREST, CREST - .3, CREST - .6, 1.8, .9, 0]
    keys, poses = [], [ring_pose(s) for s in way]
    far = np.cumsum([0, *(a - b + 2.2 * abs(p[1] - q[1]) for a, b, p, q in zip(way, way[1:], poses, poses[1:]))])  # tipping takes its time
    off = start - D - ALONG * s0
    for s, q, (z, tilt) in zip(way, far, poses):
        keys.append((t0 + (t1 - t0) * q / far[-1], D + ALONG * s + off * (1, 1, 0) * (s / s0) + UP * z, f.turn(np.cross(-ALONG, UP), tilt)))
    return Way(keys, far=9)


def slipway(T, foot, head, half, boards, wide, props):
    """Two poles, boards between them and posts under it at parts of its length."""
    foot, head = np.array(foot, float), np.array(head, float)
    d = (head - foot) / np.linalg.norm(head - foot)
    t = np.cross(UP, d)
    t /= np.linalg.norm(t)
    out = []
    for x in props:
        c = foot + (head - foot) * x
        for s in (-1, 1):
            q = c + s * t * half
            out.append(T.pole(q * (1, 1, 0), q - UP * .10, .075))
    out += [T.pole(foot + s * t * half - UP * .07, head + s * t * half - UP * .07, .07) for s in (-1, 1)]
    n = max(1, round(np.linalg.norm(head - foot) / 3.6))
    for k in range(n):
        for j in range(boards):
            e = t * (j - (boards - 1) / 2) * (wide + .02) - UP * .03
            out.append(T.plank(foot + (head - foot) * k / n + e, foot + (head - foot) * ((k + 1) / n + .01) + e, wide))
    return out


RING, BALL, BARRELS = [], [], []                 # the ways, for the Smiths who push
BALL_FOOT, BALL_R = np.array((10.3, 1.75, 0)), .475


def ring(w, S, T):
    RING.clear()
    lying, done = [p for p in S[2] if p["part"] == "stock" and (chart(p) == "plate" or chart(p) == "brick")], [p for p in S[3] if p["part"] == "timber-ring" or p["part"].startswith("spoke-")]
    assert len(lying) == len(done) == 18
    shift = done[0]["co"][0] - lying[0]["co"][0]
    assert all(abs(q["co"] - p["co"] - shift).max() < 1e-3 for p, q in zip(lying, done))
    start = D + UP * TOP - shift
    for i, p in enumerate(lying):  # twelve beams, then the spokes on them
        w.piece(p, .408 + .0045 * i if i < 12 else .470 + .004 * (i - 12), RING_HOURS[0], (0, 0, .5), leaves=False)
    way = ring_way(start, *RING_HOURS)
    RING.append(way)
    way.carry(w, lying, start, AFTER, done)
    for q in w.rows[-18:]:
        q["leaves"][:] = False
    skids = []
    for s in (-1, 1):
        e = ASIDE * s * 1.6
        at = lambda far, z, e=e: D + ALONG * far + e + UP * z  # noqa: E731
        skids += [T.pole(at(far, .07), at(far, TOP - .14), .075) for far in (2.3, -2.3)]
        skids += [T.pole(at(CREST + .1, TOP - .075), at(-2.75, TOP - .075), .07)]
        skids += [T.pole(at(7.3, 0), at(7.3, (FOOT - 7.3) * SLOPE), .075), T.pole(at(FOOT, .03), at(CREST, TOP - .075), .07)]
    skids += [T.pole(D + ALONG * 7.3 + ASIDE * 1.75 + UP * (2.3 * SLOPE - .15), D + ALONG * 7.3 - ASIDE * 1.75 + UP * (2.3 * SLOPE - .15), .055, True)]
    foot, head = D + ALONG * FOOT + UP * .04, D + ALONG * CREST + UP * (TOP - .06)
    for k in (0, 1):
        for j in (-1, 0, 1):
            skids.append(T.plank(foot + (head - foot) * k / 2 + ASIDE * j * .36, foot + (head - foot) * (k + 1.01) / 2 + ASIDE * j * .36, .34))
    sequence(w, skids, .578, .598, .694, .706, path=(0, 0, .7))
    rafters = [T.pole(polar(a, 3.72, 2.98), polar(a, 2.64, 4.03), .06, True) for a in range(15, 360, 30) if a != 135]
    sequence(w, rafters, .584, .602, .7165, .7168, path=(0, 0, .6))


RING_HOURS = (.604, .686)
BALL_HOURS = (.700, .756)


def ball(w, S, T):
    BALL.clear()
    lying, done = pieces_of(S[2], "stock", "ball") + pieces_of(S[2], "stock", "bolt"), [one(S[3], "iron-ball", "ball"), one(S[3], "iron-ball", "bolt")]
    here, goal = middle(lying[0]), middle(done[0])
    I = np.eye(3)
    d = (BALL_FOOT - goal) * (1, 1, 0)
    d /= np.linalg.norm(d)
    top = goal + d * .56 + UP * .26
    ground = BALL_FOOT + UP * .53
    rows = f.rolled([here * (1, 1, 0) + UP * .53, ground + d * .1, top], BALL_R, I, True)
    way = Way(f.timed([(here, rows[0][1]), *rows, (goal, I)], *BALL_HOURS), far=9, angle=60)
    BALL.append(way)
    for p in lying:
        w.piece(p, .505, BALL_HOURS[0], (0, 0, .5), leaves=False)
    # Each copy is turned about its own middle: that of the finished ball.
    way.carry(w, done, goal, AFTER, done)
    for q in w.rows[-2:]:
        q["leaves"][:] = False
    slip = slipway(T, BALL_FOOT + UP * .05, top - UP * .56, .28, 3, .24, (.42, .80))
    sequence(w, slip, .664, .690, .784, .796, path=(0, 0, .7))


def barrels(w, S, T):
    """On two timbers round the front of the hall."""
    BARRELS.clear()
    for i in (0, 1):
        lying, done = [p for p in S[2] if p["part"] == "stock" and chart(p) in ("cask", "lid")][2 * i:2 * i + 2], pieces_of(S[3], f"barrel-{i}")
        here, goal = middle(lying[0]) * (1, 1, 0), middle(done[0]) * (1, 1, 0)
        assert abs(done[0]["co"] - lying[0]["co"] - (goal - here)).max() < 1e-3
        I = np.eye(3)
        points = [here, here + UP * .16, np.array((7.6, -4.6, .16)), np.array((2.6, -7.2, .16)), goal * (1, 0, 0) + np.array((0, -7.1, .16)), goal + UP * .16, goal]
        far = np.cumsum([0, *(max(.4, np.linalg.norm(b - a)) for a, b in zip(points, points[1:]))])
        t0, t1 = (.812, .888) if i == 0 else (.834, .912)
        way = Way([(t0 + (t1 - t0) * q / far[-1], c, I) for q, c in zip(far, points)], far=1.3)
        BARRELS.append(way)
        for p in lying:
            w.piece(p, .520 + .012 * i, t0, (0, 0, .5), leaves=False)
        way.carry(w, lying, here, AFTER, done)
        for q in w.rows[-2:]:
            q["leaves"][:] = False
        sled = [T.beam(here + (-.62, y, -.09), here + (.62, y, -.09), .12, .12) for y in (-.27, .27)]
        for p in sled:
            w.piece(p, t0 - .006, t0, (0, -.6, .09), leaves=False)
        way.carry(w, sled, here, t1 + .006, None)


# ---------------------------------------------------------------- roofs
def roof(w, lining, tiles, home, board, lay):
    """Boards from the eaves to the top, then the shingles, row by row from below. The last piece of a list is the lowest."""
    n, (a, b) = 24, board
    rows = len(lining["faces"]) // n
    for j in range(rows):
        for i in range(n // 3):
            use = np.zeros(len(lining["faces"]), bool)
            use[j * n + 3 * i:j * n + 3 * i + 3] = True
            w.piece(lining, a + (b - a) * ((rows - 1 - j) + i / (n // 3)) / rows, AFTER, r.outward(lining, .35, home) + (0, 0, .15), use=use, dur=.007)
    a, b = lay
    for i, p in enumerate(reversed(tiles)):
        w.piece(p, a + (b - a) * i / len(tiles), AFTER, r.outward(p, .22, home) + (0, 0, .22), dur=.006)


def roofs(w, S, T):
    tiled = lambda part: ([p for p in S[3] if p["part"] == part and p["mat"] == "golden"], one(S[3], part, "lining"))  # noqa: E731
    belt, under = tiled("belt")
    roof(w, under, belt, D, (.690, .714), (.722, .806))
    quiet(w, [one(S[3], "stone-rim", "bed")], .716, AFTER)
    for name, a in (("hollow", .694), ("core", .708)):
        p = one(S[3], "hollow", name)
        which = f_eighth(p, D)
        for i in range(8):
            w.piece(p, a + .0012 * i, AFTER, (0, 0, .4), use=which == i, dur=.007)
    cap, under = tiled("cap")
    sequence(w, [T.pole(polar(a, 2.08, 4.50), polar(a, .08, 5.93), .055, True) for a in range(0, 360, 45)], .706, .716, .7395, .7398, path=(0, 0, .5))
    roof(w, under, cap, D, (.718, .738), (.744, .818))
    tower, under = tiled("tower-roof")
    sequence(w, [T.pole(polar(a, 1.40, 4.36, TOWER), polar(a, .05, 6.55, TOWER), .05, True) for a in range(0, 360, 60)], .668, .680, .7005, .7008, path=(0, 0, .5))
    roof(w, under, tower, TOWER, (.680, .698), (.704, .776))
    for part, t in (("hall-pole", .820), ("tower-pole", .779)):
        for i, p in enumerate(pieces_of(S[3], part)):
            w.piece(p, t + .006 * i, AFTER, (0, 0, .6), dur=.010)
    # Turret
    for name in ("lip", "turret-lid"):
        w.piece(one(S[3], "turret-lip", name), .674, AFTER, (0, 0, .35), dur=.010)


def f_eighth(p, mid, n=8):
    """Which of n parts round an upright axis each face belongs to."""
    c = np.array([p["co"][list(q)].mean(0) for q in p["faces"]])
    return np.minimum((np.arctan2(c[:, 0] - mid[0], mid[1] - c[:, 1]) / math.tau % 1 * n + 1e-6).astype(int), n - 1)


# ---------------------------------------------------------------- windows, stones, door
def openings(w, S):
    stock1, stock2 = pieces_of(S[1], "stock"), pieces_of(S[2], "stock")
    out = lambda deg: polar(deg, 1) - D  # noqa: E731
    # The copper frames of the hall stand in their notches before the clay closes round them.
    lying = [p for p in stock1 if chart(p) == "frame"]
    assert len(lying) == 6
    for i, p in enumerate(lying):
        w.piece(p, .100 + .024 * i, .308 + .004 * i, (0, 0, .4))
        frame = one(S[3], f"hall-window-{i}", "frame")
        w.piece(frame, .314 + .004 * i, AFTER, (middle(frame) - D) * (.1, .1, 0) + (0, 0, .3))
    # The frames of tower and turret.
    for name, t in (("tower-window-blind", .336), ("tower-window-1", .384), ("tower-window-0", .600), ("turret-window", .676)):
        p = one(S[3], name, "frame")
        w.piece(p, t, AFTER, (middle(p) - (TURRET if name == "turret-window" else TOWER)) * (.3, .3, 0) + (0, 0, .2))
    w.piece(one(S[3], "tower-window-blind", "slot-blind"), .340, AFTER, (0, 0, 0))
    quiet(w, [one(S[3], "tower-window-0", "slot"), one(S[3], "tower-window-1", "slot")], ROOFED, AFTER)
    w.piece(one(S[3], "turret-window", "slot"), .680, AFTER, (0, 0, 0))
    lying = [p for p in stock2 if chart(p) == "frame"]
    assert len(lying) == 2
    for i, p in enumerate(lying):
        w.piece(p, .500 + .006 * i, (.594, .668)[i], (0, 0, .4))
    # Stones: those on the floor of the hall go first, then the pile, round the rim from the back.
    floor, pile = [p for p in S[1] if p["part"] == "works" and chart(p) == "cushion"], [p for p in stock1 if chart(p) == "cushion"]
    rim = pieces_of(S[3], "stone-rim", "cushion")
    assert (len(floor), len(pile), len(rim)) == (9, 24, 35)
    for i, p in enumerate(floor):
        w.piece(p, .262 + .003 * i, .448 + .002 * i, (0, 0, .4))
    for i, p in enumerate(pile):
        w.piece(p, .030 + .008 * i, .466 + .0016 * (23 - i), (0, 0, .4))
    order = sorted(range(35), key=lambda i: math.atan2(*(middle(rim[i]) - D)[:2]))
    for n, i in enumerate(order):
        w.piece(rim[i], .464 + .0013 * n, AFTER, (0, 0, .5), dur=.009)
    # The arch of the door lies ready on the ground; from both feet to the last stone in the middle.
    lying, arch = [p for p in stock2 if chart(p) == "arch"], pieces_of(S[3], "door-arch")
    assert len(lying) == len(arch) == 16
    order = sorted(range(16), key=lambda i: (round(middle(arch[i])[2], 1), i))
    for n, i in enumerate(order):
        w.piece(lying[i], .508 + .0026 * n, .600 + .0030 * n, (0, 0, .35))
        w.piece(arch[i], .606 + .0030 * n, AFTER, out(DOOR) * .5, dur=.010)
    behind, leaves = one(S[3], "door", "behind"), one(S[3], "door", "leaves")
    w.piece(one(S[2], "stock", "leaves"), .478, .660, (0, 0, .5))
    w.piece(behind, .668, AFTER, (0, 0, 0))
    w.piece(leaves, .664, AFTER, out(DOOR) * .9 + (0, 0, .2), dur=.016)
    knock, lie = pieces_of(S[3], "knocker-left") + pieces_of(S[3], "knocker-right"), [p for p in stock2 if p["mat"] == "gold"]
    assert len(knock) == len(lie) == 4
    for i, (p, q) in enumerate(zip(knock, lie)):
        w.piece(q, .500 + .004 * i, .656 + .001 * i, (0, 0, .3))
        w.piece(p, .684 + .003 * i, AFTER, out(DOOR) * .4)


# ---------------------------------------------------------------- the site: comes and goes
class Timber(r.Timber):
    def __init__(self, data):
        S = data["stages"][2]
        works = [p for p in S if p["part"] == "works"]
        self.pole_, self.rope, self.thin = works[0], works[1], works[6]
        self.plank_, self.rung = next(p for p in works if chart(p) == "bar" and p["mat"] == "cap"), next(p for p in works if chart(p) == "pole" and p["mat"] == "cap")
        self.beam_ = next(p for p in S if p["part"] == "stock" and p["mat"] == "post")

    def beam(self, a, b, wide=.18, thick=.18, up=UP):
        return self.lay(self.beam_, a, b, up, wide, thick)


def slide(co, dz):
    """Up along the bulging wall."""
    v = co - D
    far = np.hypot(v[:, 0], v[:, 1])
    k = (far + radius(co[:, 2] + dz) - radius(co[:, 2])) / far
    return np.c_[D[:2] + v[:, :2] * k[:, None], co[:, 2] + dz]


def shutters(w, works):
    """They stand on the foundation at stage 1, then climb with the wall in five steps."""
    t0, t1, n = .322, .452, 8
    dt = (t1 - t0) / n
    for k, (pieces, wait) in enumerate(((works[:34], .5), (works[34:68], 0))):
        assert sum(chart(p) == "fresh" for p in pieces) == 1
        old = None
        stops = [(.250 + .010 * k, .010, 0.0)] + [(t0 + dt * (2 * j + wait - .30) + .004, dt * .34, 1.28 * j / 3) for j in range(1, 4)]
        for j, (t, dur, dz) in enumerate(stops):
            for m, p in enumerate(pieces):
                co = slide(p["co"], dz)
                w.piece(p, t + (.008 * m / 34 if j == 0 else 0), stops[j + 1][0] if j < 3 else .452 + .007 * (1 - m / 34), (0, 0, .5) if old is None else old[m] - co, lambda _, co=co: co, dur=dur, leaves=False)
            old = [slide(p["co"], dz) for p in pieces]


def site(w, data, T):
    S = data["stages"]
    one_, two = (pieces_of(S[s], "works") for s in (1, 2))
    assert len(one_) == 109 and len(two) == 181
    shutters(w, one_)
    sequence(w, one_[68:94], .222, .250, .312, .324)     # two gangways behind the wall
    sequence(w, one_[94:100], .176, .186, .311, .316)    # planks through the door
    left, right, ladder, across, horses, centring, front, inner, cross = (two[a:b] for a, b in ((0, 36), (36, 71), (71, 87), (87, 89), (89, 106), (106, 144), (144, 163), (163, 179), (179, 181)))
    assert {p["mat"] for p in cross} == {"rail"}
    sequence(w, centring, .306, .334, .572, .592, path=(0, 0, .5))
    sequence(w, left, .356, .392, .866, .884)
    sequence(w, right, .362, .398, .571, .584)
    sequence(w, ladder, .398, .410, .571, .575)
    sequence(w, front, .492, .504, .856, .866)
    sequence(w, inner, .488, .500, .571, .577)
    sequence(w, horses, .482, .510, .573, .583)
    sequence(w, across, .514, .522, .569, .573, dur=.008)
    sequence(w, cross, .526, .532, .572, .576)
    # After stage 2 the ladder of the right trestle serves the left one, which gets a second bay under the hook of the crane.
    for p in ladder:
        w.piece(p, .5765, .868, (0, 0, .5), lambda c: r.turned(c, -177, D[:2]), turn=-177)
    sequence(w, left, .584, .608, .806, .826, lambda c: r.turned(c, -28.4, D[:2]), turn=-28.4)
    # Round the back of the tower, for its last clay and its roof.
    sets = T.ring(TOWER, lambda z: 1.52 if z < 4 else 1.66, 2.9, (120, 153, 187, 220), (3.0, 4.6))
    for k, (a, b) in enumerate(((.574, .584), (.582, .594), (.660, .674))):
        sequence(w, sets[k], a, b, *((.826, .840), (.812, .826), (.796, .810))[k], path=(0, 0, .6))
    up = T.ladder(polar(170, 4.1, 0, TOWER), polar(170, 2.98, 5.5, TOWER), polar(260, 1) - D)
    sequence(w, up, .588, .596, .802, .808)
    r.crane_pieces(w, [p for p in S[1] if p["part"] == "crane"], .022, .770, BUNDLES - .008, BUNDLES + CYCLE - .012)
    stock(w, S)


def stock(w, S):
    a_, b_ = (pieces_of(S[s], "stock") for s in (1, 2))
    flat = lambda p: r.rise(p) * .97  # noqa: E731
    assert len(a_) == 92
    heap, trough, under, beams, under2, boards, under3, shelf, under4, bundles, under5 = (a_[a:b] for a, b in ((0, 1), (1, 7), (7, 9), (9, 17), (17, 19), (19, 34), (34, 36), (36, 40), (40, 42), (42, 60), (60, 62)))
    assert {p["mat"] for p in beams} == {"rail"} and {p["mat"] for p in boards} == {"cap"} and {p["mat"] for p in bundles} == {"golden"}
    w.piece(heap[0], .012, .440, flat(heap[0]), dur=.04)
    for i, p in enumerate(trough):
        w.piece(p, .024 + .001 * i, .432 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    for some, a, b, e0, e1 in ((under, .024, .026, .503, .505), (under2, .016, .018, .452, .454), (beams, .020, .044, .400, .448), (under3, .016, .018, .400, .402), (boards, .022, .060, .322, .396),
                               (under4, .070, .072, .338, .340), (shelf, .074, .082, .332, .338), (under5, .034, .036, .474, .476), (bundles, .040, .090, .424, .470)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .4))
    find = lambda name, mat: [p for p in b_ if chart(p) == name and p["mat"] == mat]  # noqa: E731
    beds, piles, planks, rails, heaps = find("bar", "post"), [p for p in b_ if p["mat"] == "golden"], find("bar", "cap"), find("bar", "rail"), find("heap", "ochre")
    assert [len(q) for q in (beds, piles, planks, rails, heaps)] == [23, 16, 9, 8, 2]
    w.piece(heaps[0], .420, .800, flat(heaps[0]), dur=.03)
    for i, p in enumerate([*planks[:5], heaps[1]]):
        w.piece(p, .440 + .001 * i, .800 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    sequence(w, planks[5:], .490, .496, .672, .678, path=(0, 0, .3))
    for some, a, b, e0, e1 in ((beds[:2], .506, .507, .652, .654), (beds[2:12], .464, .474, .670, .678), (beds[12:14], .458, .460, .812, .814), (beds[14:17], .398, .402, .690, .700), (beds[17:19], .498, .500, .710, .714),
                               (beds[19:21], .488, .489, .680, .682), (beds[21:], .474, .476, .796, .798), (rails, .478, .500, .572, .600)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .3))
    sequence(w, piles, .462, .496, .724, .806, path=(0, 0, .35))
    # The last load of the crane: four bundles, set down on the second bay and used from there.
    mid, hook = middle(piles[0]) * (1, 1, 0) + (0, 0, piles[0]["co"][:, 2].min()), r.Crane.HOOK
    land = BUNDLES + .625 * CYCLE
    for i in range(4):
        at = lambda c, i=i: c - mid + hook + ((i % 2 - .5) * .37, 0, r.Crane.LOAD + .02 + .46 * (i // 2))  # noqa: E731
        w.piece(piles[i], BUNDLES - .010 + .002 * i, land, (0, 0, .3), at, None, KINDS["load"], dur=.004, leaves=False)
        w.piece(piles[i], land, .762 + .010 * (3 - i), (0, 0, 0), lambda c, at=at: at(c) + (0, 0, DECK + .02 - r.Crane.LOAD), leaves=False)


def without_hidden(S):
    """Leave out faces that are never seen: those hidden in the approved models by what stands there all the time."""
    def cut(p, keep):
        if keep.all():
            return p
        loops = np.repeat(keep, [len(q) for q in p["faces"]])
        return {**p, "faces": [q for q, k in zip(p["faces"], keep) if k], "no": p["no"][loops], "uv": p["uv"][loops]}
    for a, b in zip(pieces_of(S[3], "stone-rim", "cushion"), pieces_of(S[2], "stone-rim", "cushion")):
        a["seen"] = a["seen"] | b["seen"]
    out = {}
    for s in S:
        out[s] = []
        for p in S[s]:
            if p["part"] == "crane" or s == 2 and p["part"] == "works" or s == 3 and p["part"] in ("belt", "tower-roof", "stone-rim", "door-arch") and chart(p) != "lining":
                p = cut(p, p["seen"])
            if len(p["faces"]) or p["part"] == "crane":
                out[s].append(p)
    return out


def everything(path):
    data = pickle.load(open(path, "rb"))
    w, T = Works(), Timber(data)
    data["stages"] = S = without_hidden(data["stages"])
    clay(w, data)
    openings(w, S)
    ring(w, S, T)
    ball(w, S, T)
    barrels(w, S, T)
    roofs(w, S, T)
    site(w, data, T)
    w.pieces = S[3]
    return w.close()


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", sorted(((int(tri[w.there(p)].sum()), round(p, 3)) for p in np.linspace(0, 1, 401)), reverse=True)[:8])
    print(" ".join(f"{p:.2f}:{int(tri[w.there(p)].sum())}" for p in np.linspace(0, 1, 51)))
