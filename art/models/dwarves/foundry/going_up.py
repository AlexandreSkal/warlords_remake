"""The Dwarf Foundry going up (T442): every piece of the work and its hours. Plain numpy, on ../citadel-wbc2/raising.py.

One number, progress p, 0 (empty ground) to 1 (finished), gives the place of every piece, so the work stops at any moment
or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: there the approved stages stand, piece by piece. The clay
rises in layers as in the Citadel. New here:

- the crag (`Crag`) grows by spots: a height over the ground says how far its finished face is reached, above it the rock
  is pressed flat, as the approved stage 1 is. A face is a new copy only where the height changes;
- `Way`: big pieces go to their place by hand, in short hops: boulders are rolled up the crag, the axle and the hoop are
  hauled up a slipway, the saw blade is rolled round the building and into its frame from behind. Every hop is a copy that
  comes from the place of the one before, so the game needs no new kind of movement.

    works = everything("places.pickle")     from `make_light.py ... places`, then align_places.py
    co = works.at(p)                        the corners at that progress; what is away lies deep under the ground
"""
import importlib.util
import math
import pickle
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("citadel_raising", Path(__file__).resolve().parent.parent / "citadel-wbc2/raising.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
FIELDS, KINDS, UP, AFTER, smooth = r.tower.FIELDS, r.KINDS, r.UP, r.AFTER, r.smooth
chart, middle, sequence = r.chart, r.middle, r.sequence

STAGES = {1: .30, 2: .56}
U, V = np.array((.8, -.6, 0)), np.array((.6, .8, 0))        # as in character.py: wheel, arch and saw frame look along U
D, C, G = np.array((-3.47, .4, 0)), np.array((-.05, -2.80, 5.2)), np.array((3.75, .95, 0))  # drum, wheel, arch
B = np.array((3.75, 5.40, 4.35))                             # blade
ONE, TWO = .290, .478             # the approved walls take over
CLOSED = .782                     # the dome is closed: nobody sees the inside any more

# ---------------------------------------------------------------- the crane: that of the Armory, seen in a mirror
CYCLE = .13
FIRST = STAGES[1] - (1 + r.Crane.AT) * CYCLE
PLATES = FIRST + 4 * CYCLE        # the last load: plates of the dome
r.Crane.BASE, r.Crane.HEAD = np.array((-11.67, 1.31, 0)), 10.01
r.Crane.WHEEL, r.Crane.SPIN = np.array((-14.985, 1.31, 1.976)), -math.pi / 2 / 5.59
r.Crane.LOAD, r.Crane.PICK = 2.66, -math.radians(38)
r.Crane.HOOK = r.Crane.BASE + np.array((1, -.22, 0)) / math.hypot(1, .22) * 4.953


def crane():
    return r.Crane(FIRST, CYCLE, 5, (1.7, 2.66, 5.0, 8.25, 6.4), (2.4, 3.4, 5.7, 8.75, 7.2))


CRANE = crane()
moves = CRANE.moves


def Works():
    return r.Works(crane())


# ---------------------------------------------------------------- turning and hauling
def turn(axis, a):
    """Rotation by a radians round an axis, as a matrix."""
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    k = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0)))
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def between(R0, R1, f):
    """Part f of the way from one turn to another."""
    R = R1 @ R0.T
    a = math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if a < 1e-6:
        return R0
    if a > math.pi - 1e-3:
        w, v = np.linalg.eigh((R + R.T) / 2)
        axis = v[:, -1]
    else:
        axis = np.array((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]))
    return turn(axis, a * f) @ R0


class Way:
    """Where a big piece is while it is moved. keys: (hour, middle, turn). Cut into hops, each a copy of the piece."""

    def __init__(self, keys, angle=42, far=1.3, disc=None):
        self.t, self.c, self.R = [keys[0][0]], [np.array(keys[0][1], float)], [keys[0][2]]
        for (t0, c0, R0), (t1, c1, R1) in zip(keys, keys[1:]):
            c0, c1 = np.array(c0, float), np.array(c1, float)
            a = math.degrees(math.acos(np.clip((np.trace(R1 @ R0.T) - 1) / 2, -1, 1)))
            n = max(1, math.ceil(a / angle - .01), math.ceil(np.linalg.norm(c1 - c0) / far - .01))
            for k in range(1, n + 1):
                self.t.append(t0 + (t1 - t0) * k / n)
                self.c.append(c0 + (c1 - c0) * k / n)
                self.R.append(between(R0, R1, k / n))
        if disc:  # (radius, its axis): a disc that is stood up rests on its edge
            for c, R in zip(self.c, self.R):
                c[2] = max(c[2], disc[0] * math.sqrt(max(0, 1 - (R @ disc[1])[2] ** 2)))

    def at(self, p):
        """Middle of the piece at that progress and the way it goes (the last one while it rests)."""
        k = int(np.clip(np.searchsorted(self.t, p, "right") - 1, 0, len(self.t) - 2))
        f = float(smooth((p - self.t[k]) / (self.t[k + 1] - self.t[k])))
        d = (self.c[k + 1] - self.c[k]) * (1, 1, 0)
        while np.linalg.norm(d) < .05 and k > 0:
            k -= 1
            d = (self.c[k + 1] - self.c[k]) * (1, 1, 0)
        return self.c[k] + (self.c[k + 1] - self.c[k]) * f if self.t[0] <= p else self.c[0], d / max(np.linalg.norm(d), 1e-6)

    def carry(self, w, pieces, origin, end, final=None):
        """pieces stand at `origin`, unturned; end: when the last copy goes; final: the pieces that then stay."""
        for i, p in enumerate(pieces):
            old = None
            for k, (c, R) in enumerate(zip(self.c, self.R)):
                co = (p["co"] - origin) @ R.T + c
                if k:
                    last = k + 1 == len(self.c)
                    q = {**p, "co": co, "no": p["no"] @ R.T}
                    if last and final:
                        q = final[i]
                    # A hop ends just before the next one begins.
                    w.piece(q, self.t[k - 1], self.t[k] if not last else end, old - q["co"], dur=(self.t[k] - self.t[k - 1]) * .97, leaves=False)
                old = co


def rolled(points, radius, R, back=False, step=.62, slip=1.0):
    """(middle, turn) along a line on the ground; R: the turn at its first point, or at its last one (back)."""
    points = [np.array(q, float) for q in (points[::-1] if back else points)]
    out = [(points[0], R)]
    for a, b in zip(points, points[1:]):
        far = np.linalg.norm(b - a)
        d = (b - a) / far
        axis = np.cross(UP, d * (1, 1, 0) / np.linalg.norm(d[:2]))
        n = max(1, math.ceil(far / radius / step))
        for k in range(1, n + 1):
            out.append((a + (b - a) * k / n, turn(axis, far / radius * k / n * slip) @ R))
        R = out[-1][1]
    return out[::-1] if back else out


def timed(rows, t0, t1, lever=.6):
    """Hours by the length of the way, that of a turn on the spot at its rim."""
    turned = lambda a, b: math.acos(np.clip((np.trace(b[1] @ a[1].T) - 1) / 2, -1, 1))  # noqa: E731
    far = np.r_[0, np.cumsum([max(np.linalg.norm(b[0] - a[0]), lever * turned(a, b), .1) for a, b in zip(rows, rows[1:])])]
    return [(t0 + (t1 - t0) * f / far[-1], c, R) for f, (c, R) in zip(far, rows)]


def blade_way():
    """Up from its bed, round the back of the building, along U into the open end of the frame, then lifted."""
    I, R, low = np.eye(3), 2.36, 2.47
    behind, corner, up = np.array((*(B - 4.3 * U)[:2], low)), np.array((9.4, 8.3, low)), np.array((11.3, 1.5, low))
    rows = [(B, I), (np.array((*B[:2], low + .9)), I)]
    slip = SLIP
    into = rolled([behind, (*B[:2], low)], R, I, True, slip=slip)
    d1, d0 = behind - corner, corner - up
    head = lambda d: math.atan2(d[1], d[0])  # noqa: E731
    yaw = head(-d1) - head(U)
    along = rolled([corner, behind], R, turn(UP, yaw) @ into[0][1], True, slip=slip)
    yaw = (head(d0) - head(-d1) + math.pi / 2) % math.pi - math.pi / 2 + FLIP  # its plane turns by the shorter way
    first = rolled([up, corner], R, turn(UP, yaw) @ along[0][1], True, slip=slip)
    lying = np.array((U, -UP, V))
    bed = np.array((11.2, -.6, .36))
    return [(bed, lying), *first, *along, *into, *rows[::-1]]


SLIP, FLIP = 1.0, math.pi
BLADE_HOURS = (.590, .768)


def slope(s):
    """Height of the slipway at s metres along U before the wheel."""
    return .10 + max(0, min(7.0 - s, 5.7)) * TAN


TAN = 4.29 / 5.7
SIN, COS = TAN / math.hypot(1, TAN), 1 / math.hypot(1, TAN)


def on_slope(s, high):
    """Middle of something whose axis is `high` over the slipway where it touches it at s."""
    return np.array((*(C + (s + high * SIN) * U)[:2], slope(s) + high * COS))


def axle_way():
    line = lambda s, z: np.array((*(C + s * U)[:2], z))  # noqa: E731
    I, tilt = np.eye(3), turn(V, math.atan(TAN))
    lying = np.array((U, V, UP))
    return [(.582, (7.4, -7.2, 1.06), lying), (.597, line(8.5, 1.06), I), (.611, on_slope(6.3, .807), tilt), (.624, on_slope(5.1, .807), tilt),
            (.638, on_slope(3.8, .807), tilt), (.652, on_slope(2.5, .807), tilt), (.664, line(1.9, 5.24), I), (.680, C, I)]


def hoop_way():
    I, R = np.eye(3), 1.605
    side = turn(UP, math.pi / 2)
    line = lambda s, z: np.array((*(C + s * U)[:2], z))  # noqa: E731
    return [(.678, (11.1, -6.6, .26), np.array((V, UP, U))), (.700, line(9.0, R), side), (.711, line(6.9, R + .1), side), (.722, on_slope(4.4, R), side),
            (.732, on_slope(2.2, R), side), (.739, line(1.7, 5.9), side), (.747, line(1.5, 5.5), I), (.754, C + .6 * U, I)]


# ---------------------------------------------------------------- the crag
def cap(T, L):
    """The finished height pressed down above L."""
    return np.where(T <= L, T, L + .12 * np.minimum(L, 1) * (T - L))


def field(xy, spots):
    """How high the crag is laid over each point, with broken edges."""
    L = np.zeros(len(xy))
    x, y = xy.T
    rough = .16 * np.sin(3.1 * x + 1.3 * y) * np.sin(2.7 * y - 1.1 * x + 1) + .07 * np.sin(7.3 * x) * np.sin(6.1 * y)
    for sx, sy, R, h in spots:
        L = np.maximum(L, (h + rough * min(1, h)) * smooth((R + .8 * rough - np.hypot(x - sx, y - sy)) / 1.1))
    return L


# (x, y, how wide, how high) in the order in which they are laid
LOW = ((1.0, 1.9, 3.2, .9), (.6, -2.0, 1.9, .9), (.0, -3.6, 1.5, 1.4), (2.7, 1.8, 2.3, 1.9), (.5, 3.3, 2.7, 2.1), (1.2, .4, 2.1, 2.2), (.6, -1.8, 1.8, 2.1), (.9, 2.6, 2.6, 3.2))
HIGH = ((2.9, 1.5, 1.9, 3.1), (.9, .3, 2.1, 3.6), (2.3, 2.1, 2.1, 4.3), (-.2, 4.0, 1.9, 4.2), (.8, 3.0, 2.6, 5.0), (1.7, 2.5, 2.0, 5.7), (.7, 3.0, 2.0, 6.4))
LOW_HOURS, HIGH_HOURS, SET = (.098, .262), (.345, .505), .020
# which boulder of the pile goes to which spot, the way in between
ROLLS = {"low": ((0, 0, ((5.4, .2),)), (2, 1, ((3.4, -3.4),)), (1, 3, ((6, .4),)), (4, 4, ((6.6, .3), (4.2, .9))), (3, 5, ((5.6, -.3),)), (5, 7, ((6.6, .3), (4.2, 1.2)))),
         "high": ((0, 0, ((5.4, -.4),)), (2, 1, ((5.0, -.9),)), (1, 2, ((5.6, .1), (4.6, .6))), (4, 3, ((6.6, .1), (4.7, .6), (1.4, 1.9))), (3, 4, ((5.6, .1), (4.7, .6))), (5, 6, ((6.6, .1), (4.7, .6))))}


class Crag:
    def __init__(self, pieces, base, spots, hours):
        """pieces: the rock as it is in the end; base(co): height of every point before the first spot."""
        self.co = np.concatenate([p["co"] for p in pieces])
        first = np.cumsum([0, *(len(p["co"]) for p in pieces)])
        self.faces = [tuple(int(a + i) for i in f) for a, p in zip(first, pieces) for f in p["faces"]]
        self.uv, self.no = (np.concatenate([p[k] for p in pieces]) for k in ("uv", "no"))
        self.size = np.array([len(f) for f in self.faces])
        self.loop = np.concatenate([np.array(f) for f in self.faces])
        self.owner = np.repeat(np.arange(len(self.faces)), self.size)
        T, B0 = self.co[:, 2], base(self.co)
        self.times = [*np.linspace(*hours, len(spots) + 1)]
        self.z = [B0]
        for s in range(1, len(spots) + 2):
            z = T.copy() if s > len(spots) else np.maximum(self.z[-1], cap(T, field(self.co[:, :2], spots[:s])))
            z = np.where(abs(z - self.z[-1]) < .006, self.z[-1], z) if s <= len(spots) else z
            self.z.append(z)
        # corners that are one point, for the shading and to find the open edge
        _, self.point = np.unique(np.c_[self.co, B0].round(3), axis=0, return_inverse=True)
        self.point = self.point.reshape(-1)
        order = np.argsort(self.point[self.loop], kind="stable")
        key = self.point[self.loop][order]
        start, stop = np.searchsorted(key, self.point[self.loop], "left"), np.searchsorted(key, self.point[self.loop], "right")
        self.pair = np.repeat(np.arange(len(self.loop)), stop - start), np.concatenate([self.owner[order[a:b]] for a, b in zip(start, stop)])
        edges = {}
        for n, f in enumerate(self.faces):
            for a, b in zip(f, f[1:] + f[:1]):
                edges.setdefault(frozenset((self.point[a], self.point[b])), []).append((a, b))
        far = np.hypot(*(self.co[:, :2] - D[:2]).T)
        self.edge = [e[0] for e in edges.values() if len(e) == 1 and abs(far[list(e[0])] - 2.95).max() < .09]

    def normals(self, s):
        co = np.c_[self.co[:, :2], self.z[s]]
        first = np.r_[0, np.cumsum(self.size)[:-1]]
        q = co[self.loop]
        n = np.cross(q[first + 1] - q[first], q[first + 2] - q[first])
        four = self.size > 3
        n[four] += np.cross(q[first + 2] - q[first], q[np.minimum(first + 3, len(q) - 1)] - q[first])[four]
        unit = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        a, g = self.pair
        near = (unit[self.owner[a]] * unit[g]).sum(1) > .64
        out = np.zeros((len(self.loop), 3))
        np.add.at(out, a[near], n[g[near]])
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
        same = abs(self.z[s] - self.co[:, 2])[self.loop] < 1e-6
        return np.where(same[:, None], self.no, out)

    def grow(self, w, end, shown, side, floor):
        """shown: when the rock as it was before the first spot appears (None: it is under the ground). Gives the hour at
        which each face first moves."""
        n = len(self.times)
        moved = np.array([abs(self.z[s + 1] - self.z[s]) > 1e-9 for s in range(n)])
        by_face = np.array([np.logical_or.reduceat(m[self.loop], np.r_[0, np.cumsum(self.size)[:-1]]) for m in moved])
        first = np.where(by_face.any(0), by_face.argmax(0), n)
        for s in range(-1, n):
            use = by_face[s] if s >= 0 else np.ones(len(self.faces), bool)
            if s < 0 and shown is None or not use.any():
                continue
            later = np.array([next((self.times[k] for k in range(s + 1, n) if by_face[k, f]), end) for f in range(len(self.faces))])
            loops = use[self.owner]
            at = self.loop[loops]
            path = np.zeros((len(at), 3))
            if s >= 0:
                path[:, 2] = (self.z[s] - self.z[s + 1])[at]
            w.faces(np.c_[self.co[at, :2], self.z[s + 1][at]], self.normals(s + 1)[loops], self.uv[loops], self.size[use], self.times[s] if s >= 0 else shown,
                    later[use], path, SET if s >= 0 else .001, leaves=False)
        # The open edge towards the drum is closed down to the floor.
        for k, (a, b) in enumerate(self.edge):
            q = side["uv"][4 * (k % 40):4 * (k % 40) + 4]
            for s in range(n):
                if not (moved[s, a] or moved[s, b]):
                    continue
                z, old = self.z[s + 1], self.z[s]
                if max(z[a], z[b]) < floor + .05:
                    continue
                stop = next((self.times[m] for m in range(s + 1, n) if moved[m, a] or moved[m, b]), end)
                pa, pb = self.co[a, :2], self.co[b, :2]
                co = [np.r_[pa, z[a]], np.r_[pb, z[b]], np.r_[pb, min(floor, z[b])], np.r_[pa, min(floor, z[a])]]
                no = [np.r_[D[:2] - (pa + pb) / 2, 0] / 2.95] * 4
                down = lambda i: np.array((0, 0, min(0, old[i] - z[i])))  # noqa: E731
                w.face(co, no, q, self.times[s], stop, [down(a), down(b), np.zeros(3), np.zeros(3)], SET)
        return np.array([*self.times, 9.0])[first]

    def height(self, s, x, y):
        near = np.hypot(self.co[:, 0] - x, self.co[:, 1] - y) < .35
        return max(0.0, float(self.z[s][near].max())) if near.any() else 0.0


def foundation_height(low):
    """Height in the approved stage 1 of every point of the whole crag: the same place, pressed down."""
    top = np.concatenate([p["co"] for p in low if chart(p) == "crag-1"])

    def base(co):
        z = co[:, 2].copy()
        for i in np.flatnonzero(z > 1.9 + 1e-4):
            guess = 1.9 + .34 * (z[i] - 1.9) + .30 * (1 - math.exp(-(z[i] - 1.9) / .45))
            d = np.hypot(top[:, 0] - co[i, 0], top[:, 1] - co[i, 1]) + .02 * abs(top[:, 2] - guess)
            z[i] = top[d.argmin(), 2]
        return z
    return base


ROLLED = []  # the way of every boulder


def crag(w, S):
    rock = lambda s: [p for p in S[s] if p["part"] == "rock"]  # noqa: E731
    solid = lambda s: [p for p in rock(s) if chart(p) != "crag side"]  # noqa: E731
    side = next(p for p in S[1] if p["chart"] == ("crag side", 1))
    low = Crag(solid(1), lambda co: co[:, 2] * .02 - .06, LOW, LOW_HOURS)
    high = Crag(solid(2), foundation_height(rock(1)), HIGH, HIGH_HOURS)
    # Stage 1 as approved, until the spot begins to grow. A face of it is found by the closest one of the whole crag.
    before = w.rows
    w.rows = []
    begins = high.grow(w, CLOSED, .302, side, 1.25)
    grown, w.rows = w.rows, before
    first = np.r_[0, np.cumsum(high.size)[:-1]]
    mids = np.add.reduceat(np.c_[high.co[:, :2], high.z[0]][high.loop], first) / high.size[:, None]
    low.grow(w, .285, None, side, 0.0)
    for p in solid(1):
        c = np.array([p["co"][list(f)].mean(0) for f in p["faces"]])
        d = np.linalg.norm(c[:, None] - mids[None], axis=2)
        ends = np.array([np.where(q < max(.30, q.min() + .01), begins, 0).max() for q in d])
        w.piece(p, .285, np.where(ends > 1, .306, ends + SET * .8), (0, 0, 0), leaves=False)
    w.rows += grown
    w.piece(side, .285, HIGH_HOURS[0] + .03, (0, 0, 0), leaves=False)
    w.piece(next(p for p in rock(2) if chart(p) == "crag side"), HIGH_HOURS[1] + SET, CLOSED, (0, 0, 0), leaves=False)
    for p in rock(3):
        w.piece(p, CLOSED, AFTER, (0, 0, 0))
    boulders(w, [p for p in S[1] if chart(p) == "boulder"], low, high)


def boulders(w, pile, low, high):
    """They wait in the pile, are rolled up the crag one by one, and the next rock is laid round them."""
    ROLLED.clear()
    I = np.eye(3)
    left = {}
    for which, rock in (("low", low), ("high", high)):
        for n, (k, s, via) in enumerate(ROLLS[which]):
            p, spots = pile[k], LOW if which == "low" else HIGH
            size = np.ptp(p["co"], axis=0)
            origin, radius = middle(p), float(size[:2].mean() / 2)
            goal = spots[s][:2]
            set_at = rock.times[s]
            flat = [origin[:2], *map(np.array, via), np.array(goal, float)]
            line = []
            for a, b in zip(flat, flat[1:]):
                m = max(1, math.ceil(np.linalg.norm(b - a) / .8))
                line += [a + (b - a) * i / m for i in range(m)]
            line.append(flat[-1])
            line = [np.r_[q, max(radius * .82, rock.height(s, *q) + radius * .7)] for q in line]
            line[0] = origin
            rows, R = [(line[0], I)], I
            for a, b in zip(line, line[1:]):
                d = (b - a) * (1, 1, 0)
                R = turn(np.cross(UP, d / np.linalg.norm(d)), min(np.linalg.norm(b - a) / radius, 1.05)) @ R
                rows.append((b, R))
            far = sum(np.linalg.norm(b - a) for a, b in zip(line, line[1:]))
            t0 = max(set_at - max(.064, .0055 * far), .036 if which == "low" else .302)
            way = Way(timed(rows, t0, set_at - .001), 63, 2)
            ROLLED.append(way)
            come = .020 + .002 * n if which == "low" else left[k]
            w.piece(p, come, t0, (0, 0, .4), leaves=False)
            left[k] = min(.285, max(.215 + .010 * n, t0 + .03))
            way.carry(w, [p], origin, set_at + SET * 1.2)


# ---------------------------------------------------------------- the clay
class Raw(r.Raw):
    def __init__(self, data):
        S = data["stages"][2]
        self.top = next(p for p in S if p["chart"] == "wall-2-top-0")["spot"].reshape(-1, 3, 2)
        self.sheet = data["sheets"]["wall-2-inside"]

    def inside(self, along, z):
        return np.array((abs((along + 9) % 18 - 9) - 4.5, min(max(z, .05), 3.9), 1)) @ self.sheet


def top_of(pieces, G):
    """Height of the approved foundation at each column, from the outer edge of its top."""
    q = np.concatenate([p["co"].reshape(-1, 3, 3)[:, 0] for p in pieces])
    a = np.arctan2(q[:, 0] - D[0], D[1] - q[:, 1])
    k = np.argsort(a)
    return np.interp((G.angle + math.pi) % math.tau - math.pi, a[k], q[k, 2], period=math.tau)


def roll(w, p, sectors, a, b, z, end=AFTER):
    """A roll of pale clay laid piece by piece on the height z."""
    per = len(p["faces"]) // sectors
    for i in range(sectors):
        w.piece(p, a + (b - a) * i / sectors, end, (p["co"] - (0, 0, z)) * (0, 0, -.97), use=np.arange(len(p["faces"])) // per == i, dur=.014, leaves=False)


def clay(w, data):
    S = data["stages"]
    drum = lambda s: [p for p in S[s] if p["part"] == "drum"]  # noqa: E731
    find = lambda s, name: next(p for p in S[s] if p["chart"] == name)  # noqa: E731
    whole = find(3, ("wall", "drum"))
    G_ = r.Round(whole).with_columns([math.radians(d + e) for d in (20, 110, 200, 290) for e in (-.3, .3)])
    c = r.Clay(w, Raw(data), G_, .5)
    t1 = top_of([p for p in drum(1) if "-top-" in str(p["chart"])], G_)
    last = np.full(G_.n, 3.97)
    c.raise_(G_.z[:, 0], t1, (.072, .284, 4), ONE, lambda i: ONE, ONE)
    c.raise_(t1, last, (.326, .470, 9), TWO, lambda i: TWO, TWO)
    for p in drum(1):
        n = str(p["chart"])
        w.piece(p, ONE, .342 if "-top-" in n or "-step-" in n else TWO, (0, 0, 0), leaves=False)
    for p in drum(2):
        if p["chart"] != ("wall", "drum"):
            w.piece(p, TWO, CLOSED, (0, 0, 0), leaves=False)
    w.piece(whole, TWO, AFTER, (0, 0, 0))
    floor, floor2 = find(1, "floor-1"), find(2, "floor-2")
    w.piece(floor, .040, TWO, (floor["co"] - middle(floor)) * (-.98, -.98, 0), dur=.03, leaves=False)
    w.piece(floor2, TWO, CLOSED, (0, 0, 0), leaves=False)
    roll(w, find(3, ("roll", "foot-rim")), 12, .050, .086, .02)
    roll(w, find(3, ("roll", "upper-rim")), 12, .482, .530, 3.8)
    roll(w, find(3, ("roll", "upper-rim", "in")), 6, .482, .526, 3.8)


# ---------------------------------------------------------------- iron, timber and stone of the building
def parts(w, S):
    part = lambda s, name: [p for p in S[s] if p["part"] == name]  # noqa: E731
    down = (0, 0, .5)
    legs, bolts = part(3, "saw-legs"), part(3, "saw-bolts")
    sequence(w, legs, .100, .140, AFTER, AFTER, path=(0, 0, .7), dur=.012)
    sequence(w, part(3, "saw-frame"), .150, .176, AFTER, AFTER, path=(0, 0, .6), dur=.012)
    sequence(w, bolts, .182, .190, AFTER, AFTER, path=(0, 0, .2))
    sequence(w, part(3, "table-legs"), .196, .222, AFTER, AFTER, path=(0, 0, .7), dur=.012)
    # Table: beams, ties, boards, bolts.
    beams, table = part(3, "table-beams"), part(3, "table")
    sequence(w, beams[:2], .332, .348, AFTER, AFTER, path=(0, 0, .6), dur=.012)
    sequence(w, table[8:], .352, .366, AFTER, AFTER, path=down)
    sequence(w, table[:8], .370, .402, AFTER, AFTER, path=down)
    w.piece(beams[2], .404, AFTER, U * .3)
    # Arch: its two feet, the centring (site), then the round from both sides, the last block in the middle.
    stones = part(3, "arch")
    for k, t in zip((0, 1, 2, 6, 3, 5, 4), (.392, .400, .428, .436, .444, .452, .462)):
        p = stones[k]
        w.piece(p, t, AFTER, (0, 0, .45) if k < 2 else .5 * (middle(p) - G - 1.42 * UP) / np.linalg.norm(middle(p) - G - 1.42 * UP), dur=.012)
    dark, *bars = part(3, "grate")
    w.piece(dark, .408, AFTER, (dark["co"] - G) * (0, 0, -.97), dur=.02)
    lying = [p for p in S[2] if p["part"] == "stock" and p["mat"] == "iron" and chart(p) == "brick"]
    assert len(lying) == len(bars) == 10
    for i, (p, q) in enumerate(zip(bars, lying)):
        w.piece(q, .466 + .0030 * i, .596 + .0034 * i, (0, 0, .35))
        w.piece(p, .602 + .0034 * i, AFTER, U * .6, dur=.010)
    # Shaft of the saw, from its frame into the rock; the nut closes the blade.
    shaft, nut = part(3, "saw-shaft")
    w.piece(shaft, .508, AFTER, V * .9, dur=.022)
    w.piece(nut, .774, AFTER, V * .5, dur=.012)
    # Dome: riveted together on the ground, then taken up plate by plate.
    stock = [p for p in S[2] if p["part"] == "stock"]
    lies = lambda name, k=0: [p for p in stock if chart(p) == name][k]  # noqa: E731
    r.dome(w, lies("dome"), .452, .512, end=AFTER)
    taken = w.rows[-24:]
    for i, row in enumerate(taken):
        row["end"][:] = .640 + .094 * (len(taken) - 1 - i) / len(taken)
        row["final"][:] = False
    r.dome(w, part(3, "dome")[0], .684, .772)
    r.stack_of_plates(w, part(3, "dome")[0], 12, PLATES, PLATES + .58 * CYCLE)
    ring, ring2 = part(3, "ring")[0], lies("ring")
    where = eighth
    for i in range(8):
        w.piece(ring2, .520 + .002 * i, .620 + .002 * (7 - i), r.outward(ring2, .3, middle(ring2)) + (0, 0, .25), use=where(ring2) == i)
        w.piece(ring, .780 + .0032 * i, AFTER, r.outward(ring, .3, D) + (0, 0, .25), use=where(ring) == i, dur=.012)
    studs, studs2 = part(3, "ring-rivets")[0], [p for p in stock if p["chart"] == ("rivets", "ring-rivets", 0)][0]
    for i in range(8):
        w.piece(studs2, .538 + .0012 * i, .608 + .0012 * (7 - i), (0, 0, .2), use=where(studs2) == i, dur=.006)
        w.piece(studs, .808 + .0026 * i, AFTER, (0, 0, .2), use=where(studs) == i)
    # Axle and hub go up the slipway in one piece, then the hoop.
    axle = [*part(3, "axle"), *part(3, "hub")]
    bed = [lies("axle"), lies("hub"), lies("hole")]
    t = AXLE.t[0]
    for p, a in zip(bed, (.474, .488, .488)):
        w.piece(p, a, t, (0, 0, .5), dur=.012, leaves=False)
    AXLE.carry(w, axle, C, AFTER, axle)
    w.piece(lies("wheel hoop"), .500, HOOP.t[0], (0, 0, .5), dur=.012, leaves=False)
    HOOP.carry(w, part(3, "hoop"), C + .6 * U, AFTER, part(3, "hoop"))
    # Twelve pairs of boards, one after the other round the hub.
    boards = part(3, "paddles")
    assert len(boards) == 24
    pile = [p for p in stock if p["mat"] == "plank"]
    assert len(pile) == 24
    order = sorted(range(24), key=lambda i: (middle(pile[i])[2], i))
    for n, i in enumerate(order):
        w.piece(pile[i], .468 + .0018 * n, PADDLES[0] - .006 + (PADDLES[1] - PADDLES[0]) * (23 - n) / 24, (0, 0, .35))
    for i, p in enumerate(boards):
        d = middle(p) - C
        d -= U * (d @ U)
        w.piece(p, PADDLES[0] + (PADDLES[1] - PADDLES[0]) * (i // 2 + .4 * (i % 2)) / 12, AFTER, .6 * d / np.linalg.norm(d) + (0 if i % 2 else .0), dur=.011)
    # Saw blade.
    blade, bed = part(3, "saw-blade"), [p for p in stock if chart(p) in ("blade", "blade edge")]
    assert len(blade) == len(bed) == 3
    for p in bed:
        w.piece(p, .490, BLADE.t[0], (0, 0, .5), dur=.014, leaves=False)
    BLADE.carry(w, blade, B, AFTER, blade)


def eighth(p):
    c, m = np.array([p["co"][list(f)].mean(0) for f in p["faces"]]), middle(p)
    return (np.arctan2(c[:, 0] - m[0], m[1] - c[:, 1]) / math.tau % 1 * 8).astype(int)


PADDLES = (.762, .838)


# ---------------------------------------------------------------- the site: comes and goes
class Timber(r.Timber):
    def __init__(self, data):
        S = data["stages"][2]
        self.pole_, self.thin, self.plank_, self.rope, self.rung = S[4], S[22], S[28], S[5], S[36]
        self.beam_ = next(p for p in S if p["part"] == "stock" and p["mat"] == "post")

    def beam(self, a, b, wide=.18, thick=.18, up=UP):
        return self.lay(self.beam_, a, b, up, wide, thick)


def slipway(w, T):
    """Two rails from the ground over the table, on posts: for the axle, the hub and the hoop."""
    p = lambda s, v, z: np.array((*(C + s * U + v * V)[:2], z))  # noqa: E731
    top, sets = 4.30, []
    posts = [T.beam(p(s, v, z0), p(s, v, z1), .17, .17, U) for s, z0, z1 in ((.75, 2.80, top - .09), (-.81, 2.70, top - .09), (1.45, 0, top - .12), (3.2, 0, slope(3.2) - .2)) for v in (-.62, .62)]
    ties = [T.pole(p(s, -.85, z), p(s, .85, z), .055, True) for s, z in ((1.45, 1.4), (1.45, 3.4), (3.2, 1.3))]
    ties += [T.pole(p(1.45, s * .74, .4), p(3.2, s * .74, slope(3.2) - .5), .045, True) for s in (-1, 1)]
    rails = [T.beam(p(7.05, v, .02), p(1.3, v, top), .20, .16) for v in (-.52, .52)] + [T.beam(p(1.42, v, top), p(-1.0, v, top), .20, .16) for v in (-.52, .52)]
    rungs = [T.pole(p(s, -.8, slope(s) - .20), p(s, .8, slope(s) - .20), .05, True) for s in np.arange(1.9, 6.6, .75)]
    for some in (posts, ties, rails, rungs):
        sets += some
    sequence(w, sets, .562, .592, .750, .764)


def shutters(w, S):
    """They stand on the foundation at stage 1, then climb with the wall; copies of them serve the other two quarters."""
    works = [p for p in S[1] if p["part"] == "works"]
    pairs = (works[:34], 300), (works[34:68], 36)
    t0, t1, n = .326, .470, 9
    dt = (t1 - t0) / n
    for k, (pieces, deg) in enumerate(pairs):
        assert sum(chart(p) == "fresh" for p in pieces) == 1
        sequence(w, pieces, .256 + .006 * k, .272 + .006 * k, .3125, .3225)
        low = min(p["co"][:, 2].min() for p in pieces) + .42
        for other, late in ((0, 0), (90, .5)):
            old = None
            stops = [(t0 + dt * (2 * j + late - .30) + .006, dt * .34, 1.62 + (3.72 - 1.62) * min(1, 2 * j / (n - 1))) for j in range(5)]
            for j, (t, dur, z) in enumerate(stops):
                move = lambda c, z=z, other=other: r.turned(c, other + 10, D[:2]) + (0, 0, z - low)  # noqa: E731
                for m, p in enumerate(pieces):
                    co = move(p["co"])
                    w.piece(p, t + (.008 * m / 34 if j == 0 else 0), stops[j + 1][0] if j < 4 else .478 + .008 * (1 - m / 34), (0, 0, .5) if old is None else old(p["co"]) - co,
                            lambda _, co=co: co, dur=dur, leaves=False, turn=other + 10)
                old = move


def site(w, data):
    S = data["stages"]
    one, two = ([p for p in S[s] if p["part"] == "works"] for s in (1, 2))
    assert len(one) == 85 and len(two) == 136
    shutters(w, S)
    sequence(w, one[68:80], .236, .250, .314, .326)       # planks across the drum
    sequence(w, one[80:], .256, .274, .390, .440)         # blocks of the arch, dressed on its floor
    # Stage 2: two trestles, two gangways over the drum, the centring of the arch, a ladder to the table.
    first, second, across, back, centre, ladder = two[:49], two[49:98], two[98:108], two[108:118], two[118:125], two[125:]
    for bay, t in ((first, .398), (second, .410)):
        sequence(w, bay[:30], t, t + .030, .872, .892)
        sequence(w, bay[30:], t + .034, t + .044, .858, .870)
    sequence(w, [*across[2:], *across[:2]], .532, .543, .578, .590)
    sequence(w, [*back[2:], *back[:2]], .538, .549, .572, .584)
    sequence(w, centre, .404, .424, .582, .594, path=U * .5)
    sequence(w, ladder, .412, .422, .852, .862)
    slipway(w, Timber(data))
    r.crane_pieces(w, [p for p in S[1] if p["group"] == "crane"], .022, .790, PLATES - .008, PLATES + CYCLE - .012)
    stock(w, S)
    w.pic_now = r.NEW


def stock(w, S):
    one, two = ([p for p in S[s] if p["part"] == "stock"] for s in (1, 2))
    flat = lambda p: r.rise(p) * .97  # noqa: E731
    heap, trough, blocks, under, beams, under2, boards, under3 = one[0], one[1:7], one[7:23], one[23:25], one[25:31], one[31:33], one[33:51], one[51:53]
    w.piece(heap, .012, .436, flat(heap), dur=.04)
    for i, p in enumerate(trough):
        w.piece(p, .024 + .001 * i, .432 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    for some, a, b, e0, e1 in ((under, .020, .021, .458, .459), (blocks, .024, .044, .386, .452), (under2, .016, .017, .372, .373), (beams, .020, .034, .322, .366), (under3, .016, .017, .426, .427), (boards, .020, .044, .336, .420)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .4))
    # What the iron waits on.
    beds = [p for p in two if p["mat"] == "post"]
    assert len(beds) == 19
    for some, a, b, e0, e1 in ((beds[:4], .438, .446, .738, .746), (beds[4:7], .482, .487, .640, .648), (beds[7:13], .464, .471, .626, .634), (beds[13:15], .494, .497, .722, .726),
                               (beds[15:17], .462, .464, .640, .644), (beds[17:], .460, .463, .846, .850)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .3))
    pale = next(p for p in two if p["chart"] == ("heap", 1.0))
    w.piece(pale, .446, .830, flat(pale), dur=.03)


AXLE, HOOP = Way(axle_way(), far=1.6), Way(hoop_way(), far=2.0, disc=(1.6, U))
BLADE = Way(timed(blade_way(), *BLADE_HOURS, 2.4), 45, 2.2, (2.47, V))


def everything(path):
    data = pickle.load(open(path, "rb"))
    w = Works()
    clay(w, data)
    crag(w, data["stages"])
    parts(w, data["stages"])
    site(w, data)
    w.pieces = data["stages"][3]
    return w.close()


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", max((int(tri[w.there(p)].sum()), round(p, 2)) for p in np.linspace(0, 1, 201)))
    print("blade: hops", len(BLADE.t), "| axle", len(AXLE.t), "| hoop", len(HOOP.t), "| boulders", [len(q.t) for q in ROLLED])
    a = math.degrees(math.acos(np.clip((np.trace(BLADE.R[0].T @ blade_way()[1][1]) - 1) / 2, -1, 1)))
    print("blade turns", round(a), "degrees while it is stood up")
