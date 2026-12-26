"""The Dwarf Workshop going up (T449): every piece of the work and its hours. Plain numpy, on ../foundry/going_up.py.

One number, progress p, 0 (empty ground) to 1 (finished), gives the place of every piece, so the work stops at any moment
or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: there the approved stages stand, piece by piece. Clay, shutters
and crane as in the Foundry. New here:

- a wall with openings: the clay goes over door and window once their centring stands;
- `Hoist`: a mast with an arm that turns, behind the building. The crane does not reach the chimneys, so their lengths are
  pushed round the building on two timbers, lifted, swung and set down by it. A low one before stage 2, a high one after it;
- the two shells of the dome are riveted on the ground and go up plate by plate, each with its inside and its edge.
Arm, rope and load go in straight hops, each a copy that comes from the place of the one before, as `Way` of the Foundry
does: the game needs no new kind of movement.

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
D = np.array((-.5, .5, 0))                       # middle of the drum
RIM, DOME = 4.4, 2.68
DOOR, WINDOW, CHIMNEYS = 45, -45, (225, 118)     # degrees from the front, as in character.py
ONE, TWO = .290, .478                            # the approved walls take over
HUNG = .716                                      # the door is closed: the finished wall takes over
CLOSED = .772                                    # so is the dome


def polar(deg, far, z=0.0):
    return D + (math.sin(math.radians(deg)) * far, -math.cos(math.radians(deg)) * far, z)


# ---------------------------------------------------------------- the crane: that of the Foundry, on its own place
CYCLE = .13
FIRST = STAGES[1] - (1 + r.Crane.AT) * CYCLE
PLATES = FIRST + 4 * CYCLE                       # the last load: plates of the dome
r.Crane.BASE, r.Crane.HEAD = np.array((-9.2, 1.41, 0)), 10.01
r.Crane.WHEEL, r.Crane.SPIN = np.array((-12.515, 1.41, 1.976)), -math.pi / 2 / 5.59
r.Crane.LOAD, r.Crane.PICK = 2.66, -math.radians(38)
r.Crane.HOOK = r.Crane.BASE + np.array((1, -.22, 0)) / math.hypot(1, .22) * 4.953


def crane():
    return r.Crane(FIRST, CYCLE, 5, (1.7, 2.66, 5.0, 8.25, 6.6), (2.4, 3.4, 5.7, 8.75, 7.4))


CRANE = crane()
moves = CRANE.moves


def Works():
    return r.Works(crane())


def eighth(p, mid=None, n=8):
    """Which of n parts round an upright axis each face belongs to."""
    c, m = np.array([p["co"][list(q)].mean(0) for q in p["faces"]]), middle(p) if mid is None else mid
    return np.minimum((np.arctan2(c[:, 0] - m[0], m[1] - c[:, 1]) / math.tau % 1 * n + 1e-6).astype(int), n - 1)


def round_(w, p, a, b, end=AFTER, out=.3, mid=None, dur=.012, lift=0.0, **k):
    """An iron ring riveted together piece by piece."""
    mid = middle(p) if mid is None else mid
    which = eighth(p, mid)
    for i in range(8):
        w.piece(p, a + (b - a) * i / 8, end, r.outward(p, out, mid) + (0, 0, lift), use=which == i, dur=dur, **k)


def roll(w, p, n, a, b, z, end=AFTER):
    """A roll of clay laid piece by piece on the height z."""
    which = eighth(p, D, n)
    for i in range(n):
        w.piece(p, a + (b - a) * i / n, end, (p["co"] - (0, 0, z)) * (0, 0, -.97), use=which == i, dur=.014, leaves=False)


# ---------------------------------------------------------------- the clay
class Raw(r.Raw):
    def __init__(self, data):
        self.top = next(p for p in data["stages"][1] if p["chart"] == "wall-1-top-1")["spot"].reshape(-1, 3, 2)
        self.sheet = data["sheets"]["hollow"]

    def inside(self, along, z):  # there and back over the part without openings
        return np.array((3.7 + abs((along + 4.1) % 8.2 - 4.1), min(max(z, 1.06), 4.38), 1)) @ self.sheet


STEPS = (-160.2, -70.2, -68.6, -21.4, 18.2, 71.8, 110.2)  # where the approved foundation changes its height


def top_of(pieces, G):
    """Height of the approved foundation at each column, from the outer edge of its top."""
    q = np.concatenate([p["co"].reshape(-1, 3, 3)[:, 0] for p in pieces])
    a = np.arctan2(q[:, 0] - D[0], D[1] - q[:, 1])
    k = np.argsort(a)
    return np.interp((G.angle + math.pi) % math.tau - math.pi, a[k], q[k, 2], period=math.tau)


def gap(a):
    """Top of the opening at that angle, 0 where there is none."""
    for deg, half, z, up in ((WINDOW, 1.2 / 2.92, 2.40, .65), (DOOR, math.asin(1.24 / 2.92), 2.12, 1.10)):
        c = ((a - math.radians(deg) + math.pi) % math.tau - math.pi) / half
        if abs(c) < .995:
            return z + up * math.sqrt(1 - c * c)
    return 0.0


def lowered(p, m, top=4.24):
    """A wall of columns of m points that ends at the height `top`, with the picture cut at the same place."""
    co, uv, first = p["co"].copy(), p["uv"].copy(), 0
    share = lambda v: (top - p["co"][v - 1, 2]) / (p["co"][v, 2] - p["co"][v - 1, 2])  # noqa: E731
    for q in p["faces"]:
        for k, v in enumerate(q):
            if v % m == m - 1 and p["co"][v, 2] > top:
                below = p["uv"][first + q.index(v - 1)]
                uv[first + k] = below + (uv[first + k] - below) * share(v)
        first += len(q)
    for v in range(m - 1, len(co), m):
        if co[v, 2] > top:
            co[v] = co[v - 1] + (co[v] - co[v - 1]) * share(v)
    return {**p, "co": co, "uv": uv}


def clay(w, data):
    S = data["stages"]
    of = lambda s, part: [p for p in S[s] if p["part"] == part]  # noqa: E731
    find = lambda s, name: next(p for p in S[s] if p["chart"] == name)  # noqa: E731
    whole = find(3, "wall")
    G = r.Round(whole).with_columns([math.radians(d + e) for d in STEPS for e in (-.3, .3)])
    c = r.Clay(w, Raw(data), G, .37)
    t1 = top_of([p for p in of(1, "drum") if "-top-" in str(p["chart"])], G)
    c.raise_(G.z[:, 0], t1, (.072, .284, 4), ONE, lambda i: ONE, ONE)
    c.gap = lambda i: gap(G.angle[i])
    c.raise_(t1, np.full(G.n, 4.24), (.330, .470, 9), TWO, lambda i: .5295, TWO)  # the top until the rim covers it
    for p in of(1, "drum"):
        n = str(p["chart"])
        w.piece(p, ONE, .346 if "-top-" in n or "-step-" in n else TWO, (0, 0, 0), leaves=False)
    for p in of(2, "drum"):
        if chart(p) == "reveal":  # the worn edges of both openings
            w.piece(p, .462, HUNG, (middle(p) - p["co"]) * .2, dur=.014, leaves=False)
        else:  # what the rim hides is dark on the picture: the wall ends lower until the rim lies on it
            w.piece(lowered(p, 7 if p["chart"] == "wall" else 5), TWO, .5295, (0, 0, 0), leaves=False)
            w.piece(p, .5295, HUNG, (0, 0, 0), leaves=False)
    w.piece(whole, HUNG, AFTER, (0, 0, 0))
    w.piece(find(3, "inside"), HUNG, AFTER, (0, 0, 0))
    roll(w, find(3, ("step", "foot-step")), 12, .040, .078, .0)
    roll(w, find(3, ("roll", "foot-roll")), 12, .078, .112, .5)
    roll(w, find(3, ("roll", "upper-rim")), 12, .486, .528, 4.2)
    roll(w, find(3, ("roll", "in")), 6, .486, .524, 4.2)
    # The floor is filled up to its height, then the first shavings lie on it.
    floor = find(3, "floor")
    w.piece(floor, .078, .300, (0, 0, -1.0), dur=.070, leaves=False)
    w.piece(floor, .690, AFTER, (0, 0, 0))
    w.piece(find(1, "floor shavings"), .232, .500, (0, 0, -.06), dur=.02, leaves=False)
    w.piece(find(2, "floor shavings"), .500, CLOSED, (0, 0, 0), leaves=False)
    curls, few = of(1, "floor"), of(2, "floor")
    for i, p in enumerate(curls):
        w.piece(p, .236 + .036 * (i * 7 % 300) / 300, .310 + .026 * (i * 7 % 300) / 300, (0, 0, .25), dur=.006)
    for i, p in enumerate(few):
        w.piece(p, .536 + .015 * i / len(few), .690 + .03 * i / len(few), (0, 0, .25), dur=.006)
    # Ramp and threshold.
    grow = lambda p: r.rise(p) * .98  # noqa: E731
    for p in of(3, "ramp"):
        w.piece(p, .150, AFTER, grow(p), dur=.050)
    for s, a, b in ((1, .136, TWO), (2, TWO, HUNG)):
        p = next(p for p in S[s] if p["part"] == "ramp" and chart(p) == "brick")
        w.piece(p, a, b, grow(p) if s == 1 else (0, 0, 0), dur=.040, leaves=False)


# ---------------------------------------------------------------- the hoist for the chimneys
POST, FAR = np.array((.119, 4.617, 0)), 3.5
AXIS = [polar(a, 3.5) for a in CHIMNEYS]
angle = lambda q: math.atan2(q[1] - POST[1], q[0] - POST[0])  # noqa: E731
OVER = [angle(AXIS[0]) % math.tau, angle(AXIS[1])]
TAKE = [math.radians(136), math.radians(38)]     # where it takes the lengths of each chimney
assert all(abs(math.hypot(*(q - POST)[:2]) - FAR) < .01 for q in AXIS)
tip = lambda a, z=0.0: POST + (math.cos(a) * FAR, math.sin(a) * FAR, z)  # noqa: E731


def hoist_stand(T, high):
    """Mast on a cross of timbers with four legs."""
    out = [T.beam(POST - q * 1.5 + UP * .1, POST + q * 1.5 + UP * .1, .24, .2) for q in np.eye(3)[:2]]
    out.append(T.beam(POST, POST + UP * (high + .35), .28, .28, (0, 1, 0)))
    return out + [T.beam(POST + q * 1.35 + UP * .15, POST + UP * 2.7 + q * .1, .15, .15) for q in np.array(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)), float)]


def hoist_arm(T, high, a, hook, load):
    """What moves: arm with its strut, the rope, the slings and what hangs in them. load: (pieces, their origin, height of the
    hook over their foot, height and width where the slings hold)."""
    d = np.array((math.cos(a), math.sin(a), 0))
    t = np.array((-d[1], d[0], 0))
    top, end = POST + UP * high, tip(a)
    out = [T.beam(top - d * .9 + s * t * .20, end + UP * high + d * .25 + s * t * .20, .13, .24) for s in (-1, 1)]
    out.append(T.beam(POST + UP * (high - 1.5) + d * .12, top + d * 1.75 - UP * .1, .14, .14, t))
    out += [T.string(top - d * .75 + UP * .2, end + UP * (high + .2)), T.string(end + UP * (high + .2), end + UP * hook)]
    out.append(T.string(top - d * .75 + UP * .2, POST - d * .35 + UP * .6))
    if load:
        pieces, origin, over, grip, wide = load
        foot = end + UP * (hook - over)
        out += [T.string(end + UP * hook, foot + UP * grip + s * t * wide) for s in (-1, 1)]
        out += [{**p, "co": p["co"] - origin + foot} for p in pieces]
    return out


def hoist(w, T, high, rows, up, down):
    """rows: (hour, turn of the arm, height of the hook, load); between two of them it goes straight from one to the other."""
    stand = hoist_stand(T, high)
    sequence(w, stand, up, up + .012, down, down + .012, path=(0, 0, .9), dur=.008)
    first = hoist_arm(T, high, *rows[0][1:3], None)
    sequence(w, first, up + .012, up + .017, 2, 2, path=(0, 0, .6), dur=.005)
    for q in w.rows[-len(first):]:
        q["end"][:], q["final"][:], q["leaves"][:] = rows[0][0], False, False
    for (t0, a0, z0, load), (t1, a1, z1, _) in zip(rows, rows[1:]):
        for old, p in zip(hoist_arm(T, high, a0, z0, load), hoist_arm(T, high, a1, z1, load)):
            w.piece(p, t0, t1, old["co"] - p["co"], dur=(t1 - t0) * .97, leaves=False)
    for p in hoist_arm(T, high, *rows[-1][1:3], None):
        w.piece(p, rows[-1][0], down, (0, 0, 0), leaves=False)
        w.piece({**p, "co": p["co"] + UP * .6}, down, down + .005, -.6 * UP, dur=.005, leaves=False)


def swing(t0, t1, a0, a1, z0, z1, load):
    """Rows of a turn of the arm, in hops of 40 degrees at most; the last place is the next row."""
    n = max(1, math.ceil(abs(a1 - a0) / math.radians(40)))
    return [(t0 + (t1 - t0) * k / n, a0 + (a1 - a0) * k / n, z0 + (z1 - z0) * k / n, load) for k in range(n)]


LIFTS = (.342, .392, .456, .506)                 # when each length of the chimneys leaves the ground
TOPS = (.628, .706)                              # and each top with its band and mouth
HAULS = []                                       # (way, chimney) of everything that is pushed to the hoist


def haul(w, pieces, sled, place, i, t0, t1):
    """On two timbers round the back of the building to the hoist."""
    I, goal = np.eye(3), tip(TAKE[i], .2)
    path = [np.array(place, float), np.array((max(5.9, min(place[0], 7.6)), 5.2, .2))]
    if i == 0:
        path.append(np.array((2.6, 7.6, .2)))
    path.append(goal)
    far = np.cumsum([0, *(np.linalg.norm(b - a) for a, b in zip(path, path[1:]))])
    way = Way([(t0 + (t1 - t0) * d / far[-1], q, I) for d, q in zip(far, path)], far=99)
    way.carry(w, pieces, path[0], t1, None)
    way.carry(w, sled, path[0], t1 + .012, None)
    HAULS.append((way, i))


def chimneys(w, S, T):
    HAULS.clear()
    part = lambda s, name: [p for p in S[s] if p["part"] == name]  # noqa: E731
    stock1, stock2 = part(1, "stock"), part(2, "stock")
    for i in (0, 1):  # their feet, filled with earth
        foot = part(1, f"chimney-{i}")
        assert [chart(p) for p in foot] == ["pipe", "pipe in", "rivets", "rivets", "floor-1"]
        t = .058 + .012 * i
        for p, end in zip(foot[:2], (.536, LIFTS[2 * i] + .034)):  # an inside goes when the next length stands on it
            round_(w, p, t, t + .030, end, mid=AXIS[i], leaves=False)
        for k, p in enumerate(foot[2:4]):
            round_(w, p, t + .036 + .006 * k, t + .044 + .006 * k, .536, .15, AXIS[i], .006, leaves=False)
        w.piece(foot[4], t + .040, LIFTS[2 * i] + .034, (0, 0, -1.0), dur=.040, leaves=False)
    # Four lengths wait in a row, in the order in which they go.
    rows, high = [], 7.75
    rests = [p for p in stock1 if p["mat"] == "post"][-8:]
    iron = [p for p in stock1 if p["mat"] in ("dome iron", "stud")]
    assert len(iron) == 20
    start = [.3015, .334, .392, .442]
    for n in range(4):
        i, k = divmod(n, 2)
        mine, sled = iron[5 * n:5 * n + 5], rests[2 * n:2 * n + 2]
        place = np.array((7.0 + 2.05 * n, .6, .2))
        for m, p in enumerate(sled):
            w.piece(p, .046 + .010 * n + .001 * m, start[n], (0, 0, .4), leaves=False)
        for p in mine[:2]:
            round_(w, p, .052 + .022 * n, .072 + .022 * n, start[n], leaves=False)
        for m, p in enumerate(mine[2:]):
            round_(w, p, .080 + .022 * n + .005 * m, .086 + .022 * n + .005 * m, start[n], .15, place, .006, leaves=False)
        t = LIFTS[n]
        haul(w, mine, sled, place, i, start[n], t)
        load, over, low = (mine, place, 2.95, 1.75, .80), 2.95, (1.48, 3.40)[k]
        up, a, b = low + .30, TAKE[i], OVER[i]
        rows += [(t, a, .2 + over, load), *swing(t + .012, t + .028, a, b, up + over, up + over, load), (t + .028, b, up + over, load)]
        rows.append((t + .034, b, low + over, None))
        if n < 3:
            rows += swing(t + .035, LIFTS[n + 1], b, TAKE[(n + 1) // 2], low + over + .3, .2 + over, None)
        for p in mine:
            w.piece({**p, "co": p["co"] - place + AXIS[i] + UP * low}, t + .034, LIFTS[n + 1] + .034 if k == 0 and chart(p) == "pipe in" else .536, (0, 0, 0), leaves=False)
    rows.append((rows[-1][0] + .001, *rows[-1][1:]))
    hoist(w, T, high, rows, .304, .543)
    # The last ring of stage 2 is riveted on the spot; then the approved chimneys take over.
    for i in (0, 1):
        pipe, inner, *studs = part(2, f"chimney-{i}")
        z = np.array([pipe["co"][list(q)][:, 2].max() for q in pipe["faces"]])
        t, which = (.440, .5412 - .024)[i], eighth(pipe, AXIS[i])
        for e in range(8):
            use = (which == e) & (z > 5.4)
            ring = {**pipe, "co": np.maximum(pipe["co"], (-99, -99, 5.32))}
            w.piece(ring, t + .0013 * e, .5365, r.outward(pipe, .3, AXIS[i]), use=use, dur=.006, leaves=False)
        w.piece(pipe, .536, LAND[i], (0, 0, 0), leaves=False)
        w.piece(inner, .5365, LAND[i], (0, 0, 0), leaves=False)
        for p in studs:
            w.piece(p, .536, LAND[i], (0, 0, 0), leaves=False)
    # Tops: riveted together beside each other, then the same way.
    rows, high = [], 10.1
    rests = [p for p in stock2 if p["mat"] == "post"][17:21]
    iron = [p for p in stock2 if (p["mat"] in ("dome iron", "stud", "paint") or chart(p) == "hole") and not chart(p).startswith("shell")]
    assert len(iron) == 14
    start = (.584, .652)
    for i in (0, 1):
        mine, sled, place = iron[7 * i:7 * i + 7], rests[2 * i:2 * i + 2], np.array(((8.2, 10.9)[i], .8, .2))
        assert [chart(p) for p in mine] == ["pipe", "rivets", "rivets", "rivets", "band", "mouth", "hole"]
        for m, p in enumerate(sled):
            w.piece(p, (.440, .492)[i] + .001 * m, start[i], (0, 0, .4), leaves=False)
        t = (.446, .497)[i]
        round_(w, mine[0], t, t + .016, start[i], mid=place, dur=.008, leaves=False)
        round_(w, mine[4], t + .020, t + .030, start[i], mid=place, dur=.008, leaves=False)
        for p in mine[5:]:
            w.piece(p, t + .022, start[i], middle(mine[5]) * (1, 1, 0) - place * (1, 1, 0), dur=.012, leaves=False)
        for m, p in enumerate(mine[1:4]):
            round_(w, p, t + .024 + .003 * m, t + .030 + .003 * m, start[i], .15, place, .006, leaves=False)
        t = TOPS[i]
        haul(w, mine, sled, place, i, start[i], t)
        load, over, low = (mine, place, 3.55, 1.38, .90), 3.55, 5.96
        up, a, b = low + .25, TAKE[i], OVER[i]
        rows += [(t, a, .2 + over, load), *swing(t + .022, t + .038, a, b, up + over, up + over, load), (t + .038, b, up + over, load)]
        rows.append((LAND[i], b, low + over, None))
        if i == 0:
            rows += swing(LAND[0] + .002, TOPS[1], b, TAKE[1], low + over + .3, .2 + over, None)
        for name in (f"chimney-{i}", f"rivets-{i}", f"band-{i}", f"mouth-{i}"):
            for p in part(3, name):
                w.piece(p, LAND[i], AFTER, (0, 0, 0))
    rows.append((rows[-1][0] + .001, *rows[-1][1:]))
    hoist(w, T, high, rows, .574, .766)


LAND = [t + .044 for t in TOPS]


# ---------------------------------------------------------------- dome, door, window
def shells(w, S):
    """Riveted together on the ground, taken up plate by plate."""
    across = polar(DOOR, 1) - D
    base = D + UP * RIM
    lies = [np.array((-8.0, -5.6, .42)) + across * s * .35 for s in (1, -1)]
    done = [p for p in S[3] if p["part"] == "dome"]
    wait = [p for p in S[2] if p["part"] == "stock" and chart(p).startswith("shell")]
    assert len(done) == len(wait) == 6

    def plate(p):
        """16 plates along the seams of the shell: eight along the slit, in two rows from it."""
        a, b = np.divmod(np.arange(len(p["faces"])), len(p["faces"]) // 28)
        return a * 8 // 28 + 8 * (b >= {"shell": 3, "shell in": 1}.get(chart(p), 9))

    height = [done[0]["co"][np.concatenate([done[0]["faces"][n] for n in np.flatnonzero(plate(done[0]) == i)])][:, 2].mean() for i in range(16)]
    order = np.argsort(height, kind="stable")
    for some, places, hours in ((wait, lies, (.452, .528, .628, .722)), (done, (base, base), (.668, CLOSED - .012, AFTER, AFTER))):
        for k, p in enumerate(some):
            c = places[k // 3]
            which, way = plate(p), (p["co"] - c) * .22 + (0, 0, .05)
            a, b, e0, e1 = hours
            for n, i in enumerate(order):  # from the rim up, one shell half a step behind the other
                if (which == i).any():
                    n = n + .5 * (k // 3)
                    w.piece(p, a + (b - a) * n / 16, AFTER if e0 > 1 else e0 + (e1 - e0) * (15.5 - n) / 16, way, use=which == i, dur=.012)
    # The last load of the crane: five plates in the slings.
    p = done[0]
    use = plate(p) == 2
    mid = np.concatenate([p["co"][list(q)] for q, u in zip(p["faces"], use) if u]).mean(0)
    for i in range(5):
        w.piece(p, PLATES - .010 + .002 * i, PLATES + .58 * CYCLE + .001 * i, (0, 0, .3), lambda c, i=i: c - mid + r.Crane.HOOK + (0, 0, r.Crane.LOAD + .28 + .07 * i), use, KINDS["load"], dur=.004)


def openings(w, S):
    part = lambda s, name: [p for p in S[s] if p["part"] == name]  # noqa: E731
    out = lambda deg: polar(deg, 1) - D  # noqa: E731
    stock = part(2, "stock")
    pile = [p for p in stock if chart(p) == "brick" and p["mat"] == "cream"]
    window, frame = part(3, "window-frame"), part(3, "door-frame")
    blocks, lying = pile[:16], pile[16:]
    assert len(window) == 16 and len(lying) == len(frame) == 13
    order = sorted(range(16), key=lambda i: (round(middle(window[i])[2], 1), i))
    for n, (i, q) in enumerate(zip(order, reversed(blocks))):
        w.piece(blocks[n], .466 + .0024 * n, 0, (0, 0, .35))
        w.rows[-1]["end"][:], w.rows[-1]["final"][:] = .600 + .0030 * (15 - n), False
        w.piece(window[i], .606 + .0030 * n, AFTER, out(WINDOW) * .5, dur=.010)
    heap, *curls = part(3, "shavings")
    w.piece(heap, .690, AFTER, r.rise(heap) * .98, dur=.03)
    for i, p in enumerate(curls):
        w.piece(p, .720 + .0008 * i, AFTER, (0, 0, .2), dur=.006)
    # The arch of the door lies ready on the ground; from both feet to the last block in the middle.
    porch, dark = part(3, "porch")
    w.piece(porch, .620, AFTER, r.rise(porch) * .98, dur=.030)
    w.piece(dark, .650, AFTER, (0, 0, 0))
    order = sorted(range(13), key=lambda i: (round(middle(frame[i])[2], 1), i))
    for n, i in enumerate(order):
        w.piece(lying[i], .412 + .0046 * n, .646 + .0034 * n, (0, 0, .35))
        w.piece(frame[i], .652 + .0034 * n, AFTER, out(DOOR) * .5, dur=.010)
    leaves, planks = part(3, "door"), [p for p in stock if p["mat"] == "leaf"]
    skulls, lie = part(3, "skulls"), [p for p in stock if p["mat"] == "bone"]
    assert len(leaves) == len(planks) == 10 and len(skulls) == len(lie) == 4
    for i, (p, q) in enumerate(zip(leaves, planks)):
        w.piece(q, .480 + .0038 * i, .694 + .0022 * i, (0, 0, .35))
        w.piece(p, .698 + .0022 * i, AFTER, out(DOOR) * .6, dur=.008)
    for i, (p, q) in enumerate(zip(skulls, lie)):
        w.piece(q, .526 + .004 * (i // 2), .686 + .003 * (i // 2), (0, 0, .3))
        w.piece(p, .728 + .004 * (i // 2), AFTER, out(DOOR) * .4)
    racks = [p for p in S[3] if p["group"] == "racks"]
    for k in range(3):
        mine = [p for p in racks if p["part"] == f"rack-{k}"]
        sequence(w, mine, .884 + .020 * k, .902 + .020 * k, AFTER, AFTER, path=(0, 0, .4), dur=.008)


# ---------------------------------------------------------------- the site: comes and goes
class Timber(r.Timber):
    def __init__(self, data):
        S = data["stages"][2]
        works = [p for p in S if p["part"] == "works"]
        self.pole_, self.rope, self.thin = works[0], works[1], works[15]
        self.plank_, self.rung = next(p for p in works if chart(p) == "bar" and p["mat"] == "cap"), next(p for p in works if chart(p) == "pole" and p["mat"] == "cap")
        self.beam_ = next(p for p in S if p["part"] == "stock" and p["mat"] == "post")
        self.string_ = next(p for p in S if p["part"] == "crane" and p["mat"] == "rope" and chart(p) == "pole")

    def beam(self, a, b, wide=.18, thick=.18, up=UP):
        return self.lay(self.beam_, a, b, up, wide, thick)

    def string(self, a, b):
        return self.lay(self.string_, a, b, UP, .055, .055)


def shutters(w, works):
    """They stand on the foundation at stage 1, then climb with the wall; copies of them serve the front and the right.
    Between them are the openings and the chimneys."""
    t0, t1, n = .330, .470, 9
    dt = (t1 - t0) / n
    for k, (pieces, deg, other, late) in enumerate(((works[:34], 171, 0, .5), (works[34:68], 266, 82, 0))):
        assert sum(chart(p) == "fresh" for p in pieces) == 1
        low = min(p["co"][:, 2].min() for p in pieces) + .42
        for turn, wait in ((0, .5 - late), (other - deg, late)):
            old = None
            stops = [(t0 + dt * (2 * j + wait - .30) + .004, dt * .34, 1.75 + (3.86 - 1.75) * min(1, 2 * j / (n - 1))) for j in range(5)]
            if turn == 0:
                stops[0] = .256 + .008 * k, .010, low
            for j, (t, dur, z) in enumerate(stops):
                move = lambda c, z=z, turn=turn: r.turned(c, turn, D[:2]) + (0, 0, z - low)  # noqa: E731
                for m, p in enumerate(pieces):
                    co = move(p["co"])
                    w.piece(p, t + (.008 * m / 34 if j == 0 else 0), stops[j + 1][0] if j < 4 else .470 + .007 * (1 - m / 34), (0, 0, .5) if old is None else old(p["co"]) - co,
                            lambda _, co=co: co, dur=dur, leaves=False, turn=turn)
                old = move


def site(w, data, T):
    S = data["stages"]
    one, two = ([p for p in S[s] if p["part"] == "works"] for s in (1, 2))
    assert len(one) == 83 and len(two) == 187
    shutters(w, one)
    sequence(w, one[68:80], .240, .256, .316, .328)       # gangway over the drum
    sequence(w, one[80:], .262, .274, .312, .318)         # blocks dressed on its floor
    first, second, ladder, across, door, window, front, inner = two[:29], two[29:57], two[57:76], two[76:86], two[86:119], two[119:153], two[153:172], two[172:]
    assert len(inner) == 15
    sequence(w, door, .318, .336, .580, .598, path=(0, 0, .5))
    sequence(w, window, .310, .332, .574, .592, path=(0, 0, .5))
    sequence(w, first, .460, .494, .862, .882)
    sequence(w, second, .455, .489, .866, .886)
    sequence(w, ladder, .488, .498, .858, .868)
    sequence(w, front, .496, .506, .600, .610)
    sequence(w, inner, .500, .510, .590, .600)
    sequence(w, [*across[2:], *across[:2]], .522, .540, .570, .584)
    # After stage 2 the left trestle needs a ladder of its own: no planks lead there any more.
    for p in ladder:
        turn = -186
        w.piece(p, .5645, .858, (0, 0, .5), lambda c: r.turned(c, turn, D[:2]), turn=turn)
    r.crane_pieces(w, [p for p in S[1] if p["group"] == "crane"], .022, .800, PLATES - .008, PLATES + CYCLE - .012)
    stock(w, S)


def stock(w, S):
    one, two = ([p for p in S[s] if p["part"] == "stock"] for s in (1, 2))
    flat = lambda p: r.rise(p) * .97  # noqa: E731
    one = [p for p in one if p["mat"] not in ("dome iron", "stud")]
    heap, trough, blocks, under, beams, under2, boards, under3 = one[0], one[1:7], one[7:27], one[27:29], one[29:37], one[37:39], one[39:54], one[54:56]
    assert len(one) == 64 and {p["mat"] for p in beams} == {"post"} and {p["mat"] for p in boards} == {"cap"}
    w.piece(heap, .012, .436, flat(heap), dur=.04)
    for i, p in enumerate(trough):
        w.piece(p, .024 + .001 * i, .432 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    for some, a, b, e0, e1 in ((under, .020, .021, .404, .405), (blocks, .024, .044, .350, .400), (under2, .016, .017, .350, .351), (beams, .020, .034, .310, .346), (under3, .016, .017, .462, .463), (boards, .020, .044, .400, .458)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .4))
    beds = [p for p in two if p["mat"] == "post"]
    assert len(beds) == 25
    for some, a, b, e0, e1 in ((beds[:4], .440, .448, .738, .746), (beds[4:7], .404, .409, .694, .700), (beds[7:17], .462, .478, .722, .734), (beds[21:23], .462, .463, .652, .653), (beds[23:], .466, .467, .846, .850)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .3))
    planks = [p for p in two if p["mat"] == "cap"]
    assert len(planks) == 6
    sequence(w, planks, .470, .488, .800, .844, path=(0, 0, .35))
    clay_ = next(p for p in two if p["chart"] == ("heap", 1.4))
    w.piece(clay_, .444, .800, flat(clay_), dur=.03)


def without_hidden(S):
    """Leave out faces that are never seen: those hidden in the approved models by what stands there all the time."""
    def cut(p, keep):
        if keep.all():
            return p
        loops = np.repeat(keep, [len(q) for q in p["faces"]])
        return {**p, "faces": [q for q, k in zip(p["faces"], keep) if k], "no": p["no"][loops], "uv": p["uv"][loops]}

    rolls = {}
    for s in S:
        for p in S[s]:
            if chart(p) in ("roll", "step"):
                rolls[p["chart"]] = rolls.get(p["chart"], False) | p["seen"]
    out = {}
    for s in S:
        out[s] = []
        for p in S[s]:
            if chart(p) in ("roll", "step") and s == 3:
                p = cut(p, rolls[p["chart"]])
            elif chart(p) == "band" or p["part"] == "crane" or p["part"] == "floor" or s == 2 and (p["part"] == "works" or p["part"].startswith("chimney")) or s == 3 and p["part"].startswith(("rivets", "chimney")):
                p = cut(p, p["seen"])
            if len(p["faces"]):
                out[s].append(p)
    return out


def everything(path):
    data = pickle.load(open(path, "rb"))
    w, T = Works(), Timber(data)
    data["stages"] = without_hidden(data["stages"])
    clay(w, data)
    chimneys(w, data["stages"], T)
    shells(w, data["stages"])
    openings(w, data["stages"])
    site(w, data, T)
    w.pieces = data["stages"][3]
    return w.close()


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", sorted(((int(tri[w.there(p)].sum()), round(p, 3)) for p in np.linspace(0, 1, 401)), reverse=True)[:8])
    print(" ".join(f"{p:.2f}:{int(tri[w.there(p)].sum())}" for p in np.linspace(0, 1, 51)))
