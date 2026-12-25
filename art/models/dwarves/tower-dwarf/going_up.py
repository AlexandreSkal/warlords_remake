"""The Dwarf Tower going up (T364): every piece of the work and its hours. Plain numpy.

One number drives everything: progress p, 0 (empty ground) to 1 (finished). A piece is there while start <= p < end, comes
from `path` during `dur` and most leave the same way. Shutters and crane follow p too (`moves`). Nothing remembers the
past, so the work can stop at any moment or run backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: the approved ones.
The clay rises layer by layer: a cell of wall grows out of the one below, cut from the faces of the finished tower.

    works = everything("places.pickle")     from `make_light.py ... places`
    co = works.at(p)                        the corners at that progress; what is away lies deep under the ground
"""
import math
import pickle

import numpy as np

STAGES = {1: .30, 2: .56}
DEEP = 50.0
KINDS = {"still": 0, "form 1": 1, "form 2": 2, "wheel": 3, "jib": 4, "load": 5}
FIELDS = ("co", "no", "uv", "path", "kind", "start", "end", "dur", "leaves", "final", "team", "size")
UP = np.array((0., 0, 1))

# ---------------------------------------------------------------- hours of the walls
# Three stretches of wall: up to stage 1, up to stage 2, up to the dome. (first hour, last hour, layers)
SPANS = ((.062, .296, 4), (.308, .548, 12), (.566, .786, 13))
CUT = (-.16, .86, 5.02, 9.64)  # where they end, at the front (quadrant 0)
QUADRANT = (2, 3, 0, 1)        # of the four blocks of wall, from the back round by the right
TOP = 9.64


def layer(s, k, q):
    """Start and duration of layer k of stretch s in a quadrant: opposite quadrants rise together, the others wait."""
    t0, t1, n = SPANS[s]
    dt = (t1 - t0) / n
    return t0 + dt * (k + .5 * (q % 2)), dt * .36


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def radius(z):
    return float(np.interp(z, (-.15, 1.54, 2.0, 5.84, 6.2, 9.64), (2.10, 2.0856, 2.055, 1.9285, 1.878, 1.68)))


# ---------------------------------------------------------------- what moves: shutters and crane
BASE, HEAD = np.array((5.0, .7, 0)), 7.7
WHEEL, SPIN = np.array((7.55, .7, 1.52)), math.pi / 2 / 4.3  # a quarter turn between the loads of the two stages: it looks the same
LOAD = 2.05                    # height of the tub at stage 1
CYCLE, AT_STAGE = .13, .66     # share of the work for one load; both stages catch the crane at the same moment of it
PICK = math.radians(60)        # where it takes the clay
RAISE = 4.3                    # the mast grows in the middle of the work
CRANE = (STAGES[1] - (1 + AT_STAGE) * CYCLE, STAGES[1] + (5 - AT_STAGE) * CYCLE)  # first load leaves the ground, last hook is back
FORM_HOME = {1: .86, 2: 5.02}


def shutters(p):
    """Height of the wall under the shutters and their turn round the tower, in degrees."""
    z, turn, moves = None, 0.0, []
    for s, (t0, t1, n) in enumerate(SPANS):
        dt, step = (t1 - t0) / n, .34 if s == 0 else (CUT[s + 1] - CUT[s]) / n
        for k in range(n if s < 2 else n - 1):  # they climb while the other two quadrants rise
            top = CUT[1] - step * (n - 1 - k) if s == 0 else CUT[s] + step * (k + 1)
            moves.append((t0 + dt * (k + .44), t0 + dt * (k + .96), max(top, .45)))
    first = SPANS[0][2]
    z = .45
    for i, (a, b, to) in enumerate(moves):
        u = float(smooth((p - a) / (b - a)))
        if p <= a:
            break
        old = 28 if (i - first) % 2 else 0
        z, turn = z + (to - z) * u, old + (28 - 2 * old) * u
    return z, turn


def crane(p):
    """Turn of the jib, height of the load, turn of the wheel, how far the mast has grown."""
    q = min(max(p, CRANE[0]), CRANE[1] - 1e-9)
    n = (q - CRANE[0]) / CYCLE
    c = n % 1
    put = float(np.interp(q, (CRANE[0], .17, .30, .43, .56, .69, .82), (1.1, 1.3, LOAD, 4.5, 6.35, 8.9, 11.1)))
    poles = 0 if n < 2 else 6.5 if n < 4 else 11.3  # it must pass over the scaffolding
    over = max(put + .5, poles)
    turn = PICK * float(1 - smooth((c - .36) / .12) + smooth((c - .71) / .11))
    lift = float(np.interp(c, (.02, .36, .48, .55, .67, .71, .81, 1), (0, over, over, put, put, over, over, 0)))
    grown = RAISE * float(smooth((p - .574) / .026) - smooth((p - .872) / .02))
    return turn, lift, SPIN * (lift - LOAD), grown


def moves(p):
    """For each kind: turn, about which point, scale from the axis of the tower, way up."""
    z, a = shutters(p)
    turn, lift, wheel, grown = crane(p)
    out = {k: (math.radians(a), radius(z) / radius(h), z - h) for k, h in ((KINDS["form 1"], FORM_HOME[1]), (KINDS["form 2"], FORM_HOME[2]))}
    out.update({KINDS["wheel"]: (wheel, 1, 0), KINDS["jib"]: (turn, 1, grown), KINDS["load"]: (turn, 1, lift - LOAD)})
    return out


# ---------------------------------------------------------------- pieces
class Works:
    def __init__(self):
        self.rows, self.count = [], 0

    def faces(self, co, no, uv, size, start, end=2.0, path=(0, 0, 0), dur=.008, kind=0, leaves=True, team=False):
        """Faces given corner by corner; start and end for all or for each face, path and kind for all or for each corner."""
        n, size = len(co), np.asarray(size, int)
        f = len(size)
        face = lambda v: np.broadcast_to(np.asarray(v, float), (f,)).copy()
        end = face(end)
        self.rows.append(dict(co=np.asarray(co, float), no=np.asarray(no, float), uv=np.asarray(uv, float), path=np.broadcast_to(np.asarray(path, float), (n, 3)).copy(),
                              kind=np.broadcast_to(np.asarray(kind, int), (n,)).copy(), start=face(start), end=end, dur=face(dur), leaves=face(leaves) > 0, final=end > 1, team=face(team) > 0, size=size))

    def piece(self, p, start, end=2.0, path=(0, 0, .45), move=None, use=None, kind=0, **k):
        """A piece of pieces.py; `use`: only these of its faces; `kind` may be given for each of its points."""
        size = np.array([len(f) for f in p["faces"]])
        at = np.concatenate([np.array(f) for f in p["faces"]])
        keep = np.ones(len(size), bool) if use is None else use
        loops = np.repeat(keep, size)
        pick = lambda v: np.asarray(v)[keep] if np.ndim(v) else v
        co = p["co"] if move is None else move(p["co"])
        path = np.asarray(path, float)
        kind = np.asarray(kind)
        self.faces(co[at[loops]], p["no"][loops], p["uv"][loops], size[keep], pick(start), pick(end), path if path.ndim == 1 else path[at[loops]],
                   kind=kind if kind.ndim == 0 else kind[at[loops]], team=p["mat"] == "paint", **k)

    def close(self):
        for k in FIELDS:
            setattr(self, k, np.concatenate([r[k] for r in self.rows]))
        self.prepare()
        return self

    def prepare(self):
        self.owner = np.repeat(np.arange(len(self.size)), self.size)

    def there(self, p):
        return (self.start <= p) & (p < self.end)

    def on_way(self, p):
        """How far each face still is from its place, 1 to 0."""
        far = 1 - smooth((p - self.start) / self.dur)
        return np.maximum(far, np.where(self.leaves & (self.end < 1.5), smooth((p - self.end + self.dur) / self.dur), 0))

    def at(self, p):
        o = self.owner
        co = self.co + self.path * self.on_way(p)[o][:, None]
        for k, (turn, scale, high) in moves(p).items():
            use = self.kind == k
            c, s = math.cos(turn), math.sin(turn)
            d = co[use]
            if k == KINDS["wheel"]:
                d = d - WHEEL
                co[use] = WHEEL + np.stack([d[:, 0] * c - d[:, 2] * s, d[:, 1], d[:, 0] * s + d[:, 2] * c], 1)
                continue
            mid = BASE if k in (KINDS["jib"], KINDS["load"]) else 0 * BASE
            d = (d - mid) * (scale, scale, 1)
            co[use] = mid + np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2] + high], 1)
        co[~self.there(p)[o], 2] -= DEEP
        return co


def radial(co, out, up=0.0):
    r = np.maximum(np.hypot(co[:, 0], co[:, 1]), 1e-6)
    return np.stack([co[:, 0] / r * out, co[:, 1] / r * out, np.full(len(co), up)], 1)


def angle(p):
    """Where a piece stands round the tower, 0 (back, over its own right) to 1."""
    c = p["co"].mean(0)
    return math.atan2(c[0], -c[1]) / (2 * math.pi) + .5


# ---------------------------------------------------------------- the clay
class Skin:
    """The outer face of a finished wall: points, places and normals by edge (0..60) and height."""

    def __init__(self, p):
        n = 61
        self.co = p["co"].reshape(-1, n, 3)
        self.uv = p["spot"].reshape(-1, n, 2)
        no = np.zeros((len(p["co"]), 3))
        np.add.at(no, np.concatenate([np.array(f) for f in p["faces"]]), p["no"])
        self.no = (no / np.linalg.norm(no, axis=1, keepdims=True)).reshape(-1, n, 3)
        self.z = self.co[:, 0, 2]

    def at(self, i, z):
        return tuple(np.array([np.interp(z, self.z, v[:, i, k]) for k in range(v.shape[2])]) for v in (self.co, self.uv, self.no))


class Walls:
    def __init__(self, data):
        S, sheets = data["stages"], data["sheets"]
        named = lambda s, name: next(p for p in S[s] if p["chart"] == name and p["part"] in ("open", "foot", "middle", "upper"))
        self.S, self.sheets = S, sheets
        self.skins = [Skin(named(3, k)) for k in ("foot", "middle", "upper")]
        self.rows = sorted({round(float(z), 3) for s in self.skins for z in s.z} | {.06, 4.37})
        self.raw, self.ring, self.step = {}, {}, {}
        for s, whole in ((1, "foot"), (2, "middle")):
            p = named(s, whole + "-raw")
            self.raw[s] = p["co"].reshape(64, -1, 3), p["spot"].reshape(64, -1, 2)
            tops = [named(s, f"{whole}-top-{b}") for b in range(4)]
            self.ring[s] = np.concatenate([t["co"].reshape(16, 3, 3) for t in tops]), np.concatenate([t["spot"].reshape(16, 3, 2) for t in tops])
            self.step[s] = [named(s, f"{whole}-step-{n}") for n in range(3)]
        self.top = {s: self.raw[s][0][:, -1, 2] for s in (1, 2)}
        self.hours()

    def bounds(self, s, t):
        """Heights between the layers of stretch s at turn t of the 64 of a stage wall."""
        n = SPANS[s][2]
        if s == 0:
            return np.maximum(self.top[1][t] - .34 * np.arange(n, -1, -1), -.15)
        low, high = self.top[s][t], self.top[2][t] if s == 1 else TOP
        return low + (high - low) * np.arange(n + 1) / n

    def hours(self):
        """For each of the 20 columns: (top of the layer, hour at which it is laid)."""
        self.laid = {}
        for b in range(4):
            for g in range(5):
                rows = []
                for s in range(3):
                    top = np.mean([self.bounds(s, 16 * b + 3 * g + i) for i in range(4)], 0)
                    for k in range(SPANS[s][2]):
                        t, d = layer(s, k, QUADRANT[b])
                        rows.append((top[k + 1], t + d * (.3 * g / 4) + d))
                self.laid[b * 5 + g] = np.array(rows)

    def reached(self, z):
        """The hour at which the whole ring stands up to z."""
        return max(next(t for h, t in rows if h >= z - .02) for rows in self.laid.values())

    def outer(self, b, i, z, zone):
        """Point, place and normal of the outer face at edge i of block b; zone: the height that tells which picture."""
        foot, middle, upper = self.skins
        e = 15 * b + i
        for low, high in ((foot, middle), (middle, upper)):
            z0, z1 = low.z[-1], high.z[0]
            if z0 < zone < z1:  # behind a band: no picture of its own, it borrows the wall under it
                (a, _, n), (c, _, _) = low.at(e, z0), high.at(e, z1)
                return a + (c - a) * (z - z0) / (z1 - z0), low.at(e, 2 * z0 - z)[1], n
        return (foot if zone < 1.6 else middle if zone < 6 else upper).at(e, z)

    def ring_at(self, s, t, z, last):
        """The three points across the top of a layer: rough as the top of the stage."""
        co, uv = self.ring[s]
        k = 1 if last else radius(z) / radius(self.top[s][t])
        return np.stack([co[t, :, 0] * k, co[t, :, 1] * k, co[t, :, 2] - self.top[s][t] + z], 1), uv[t]

    def build(self, w):
        for s in range(3):
            pic, whole = (1, "foot") if s == 0 else (2, "middle")
            n = SPANS[s][2]
            t0, t1 = (.325, .40) if s == 0 else (.580, .640)  # rain and damp come to the bare clay
            for b in range(4):
                for g in range(5):
                    turns = [16 * b + 3 * g + i for i in range(4)]
                    B = np.array([self.bounds(s, t) for t in turns])
                    column = b * 5 + g
                    swap = t0 + (t1 - t0) * ((column * 7) % 20) / 20
                    for k in range(n):
                        lo, hi = B[:, k], B[:, k + 1]
                        if (hi - lo).min() < .01:
                            continue
                        start, dur = layer(s, k, QUADRANT[b])
                        start += dur * .3 * g / 4
                        self.cell(w, s, pic, whole, b, g, turns, lo, hi, start, dur, swap, k == n - 1, column, k)
        self.gaps(w)

    def cell(self, w, s, pic, whole, b, g, turns, lo, hi, start, dur, swap, last, column, k):
        grow = lambda z, i: (0, 0, -(z - lo[i]))
        cuts = [r for r in self.rows if lo.min() < r < hi.max()]
        levels = [lo.min(), *cuts, hi.max()]
        for i in range(3):
            left, right = ([l, *(min(max(c, l), h) for c in cuts), h] for l, h in ((lo[i], hi[i]), (lo[i + 1], hi[i + 1])))
            for j in range(len(left) - 1):
                corners = ((3 * g + i, left[j]), (3 * g + i + 1, right[j]), (3 * g + i + 1, right[j + 1]), (3 * g + i, left[j + 1]))
                if max(left[j + 1] - left[j], right[j + 1] - right[j]) < 1e-6:
                    continue
                zone = (levels[j] + levels[j + 1]) / 2
                bare = s < 2 and (.06 if s == 0 else 4.37) < zone
                q = [self.outer(b, e, z, zone) for e, z in corners]
                path = [grow(z, e - 3 * g) for e, z in corners]
                hidden = 1.54 < zone < 2.0 or 5.84 < zone < 6.2
                put = lambda co, uv, a, e, way: w.faces(co, [v[2] for v in q], uv, [4], a, e, way, dur, leaves=False)
                put([v[0] for v in q], [v[1] for v in q], swap if bare else start, .90 if hidden else 2.0, (0, 0, 0) if bare else path)
                if bare:
                    co, uv = self.raw[pic]
                    rows = co[0, :, 2].copy()
                    r = []
                    for e, z in corners:
                        t = 16 * b + e
                        rows = np.r_[co[t, :-1, 2], co[t, -1, 2]]
                        r.append([[np.interp(z, rows, v[t, :, m]) for m in range(v.shape[2])] for v in (co, uv)])
                    put([v[0] for v in r], [v[1] for v in r], start, swap, path)
        rings = [self.ring_at(pic, t, z, last and s < 2) for t, z in zip(turns, hi)]
        high = [(0, 0, -(h - l)) for h, l in zip(hi, lo)]
        after = self.laid[column]
        nxt = after[:, 1][after[:, 0] > hi.mean() + .05]
        over = nxt.min() - dur * .5 if len(nxt) else .885
        flat = np.tile(UP, (4, 1))
        inside = lambda i, z: self.sheets[whole + "-in"].T @ (((turns[i] - turns[i] // 16) * math.tau / 60 - math.pi) * 1.5, z - (4.64 if s == 2 else 0), 1)
        for i in range(3):
            for m in (0, 1):
                w.faces([rings[i][0][m], rings[i + 1][0][m], rings[i + 1][0][m + 1], rings[i][0][m + 1]], flat, [rings[i][1][m], rings[i + 1][1][m], rings[i + 1][1][m + 1], rings[i][1][m + 1]],
                        [4], start, over, [high[i], high[i + 1], high[i + 1], high[i]], dur, leaves=False)
            low = [np.r_[rings[e][0][2][:2] * radius(max(lo[e], 0)) / radius(hi[e]), lo[e]] for e in (i, i + 1)]
            co = [low[1], low[0], rings[i][0][2], rings[i + 1][0][2]]
            no = [-np.array((v[0], v[1], 0)) / math.hypot(v[0], v[1]) for v in co]
            w.faces(co, no, [inside(i + 1, max(lo[i + 1], 0)), inside(i, max(lo[i], 0)), inside(i, hi[i]), inside(i + 1, hi[i + 1])], [4], start, self.reached(min(hi.mean() + 3.2, TOP)) + .02, [(0, 0, 0), (0, 0, 0), high[i], high[i + 1]], dur, leaves=False)
        step = self.step[pic][b % 3]["spot"]
        for i, near, sign in ((0, (column - 1) % 20, -1), (3, (column + 1) % 20, 1)):
            rows = self.laid[near]
            stop = rows[:, 1][rows[:, 0] >= hi[i] - .03]
            stop = stop.min() if len(stop) else .885
            if stop <= start:
                continue
            a = self.outer(b, 3 * g + i, lo[i], (lo[i] + hi[i]) / 2)[0]
            c, in_ = rings[i][0][0], rings[i][0][2]
            low = np.r_[in_[:2] * radius(max(lo[i], 0)) / radius(hi[i]), lo[i]]
            way = np.cross(UP, a * (1, 1, 0)) * sign
            co, uv, path = [a, low, in_, c], [step[0], step[2], step[5], step[3]], [(0, 0, 0), (0, 0, 0), high[i], high[i]]
            turn = slice(None, None, sign)
            w.faces(co[turn], np.tile(way / np.linalg.norm(way), (4, 1)), uv[turn], [4], start, max(stop, start + .001), path[turn], dur, leaves=False)

    def gaps(self, w):
        """At a stage the layers step: a narrow slope and an upright end, from its approved model."""
        for s, whole, a, b, c in ((1, "foot", .2965, SPANS[1][0] + .012, .325), (2, "middle", .5505, SPANS[2][0] + .010, .580)):
            for p in self.S[s]:
                name = p["chart"]
                if p["part"] != "open" or name == whole:
                    continue
                if "-step-" in name:
                    w.piece(p, a, b, (0, 0, 0), leaves=False)
                elif name.endswith(("-raw", "-in")):
                    m = len(p["co"]) // 64
                    column = np.array([min(f) // m for f in p["faces"]])
                    narrow = column % 16 == 15
                    w.piece(p, a, c, (0, 0, 0), use=narrow, leaves=False)


# ---------------------------------------------------------------- the parts of the tower
def tower(w, S, walls):
    by = lambda s, part, group="wall": [p for p in S[s] if p["part"] == part and p["group"] == group]
    ready = walls.reached
    # Bands in eight bent bars; each waits on the ground, fitted together, until the wall is high enough.
    lower, upper = ready(2.55), ready(6.75)
    for part, s, came, taken, up in (("lower-band", 1, .030, lower - .028, lower), ("upper-band", 2, .418, upper - .026, upper)):
        for pieces, here in ((by(s, part, "stock"), False), (by(3, part), True)):
            hoop, rivets = pieces[0], pieces[1:]
            bar = np.arange(len(hoop["faces"])) % 48 // 6
            for i in range(8):
                t, e, d = (up + .0022 * i, 2.0, .009) if here else (came + .0025 * i, taken + .0022 * i, .007)
                way = lambda p: radial(p["co"], .45) if here else (0, 0, .5)
                w.piece(hoop, t, e, way(hoop), use=bar == i, dur=d)
                for p in rivets[3 * i:3 * i + 3]:
                    w.piece(p, t, e, way(p), dur=d)
    # Posts of the crowns, one after the other round the tower, each with its pale block.
    for part, t in (("lower-crown", ready(3.75)), ("upper-crown", ready(7.95))):
        for i, p in enumerate(by(3, part)):
            w.piece(p, t + .032 * (i // 2) / 24 + .004 * (i % 2), 2.0, radial(p["co"], .4, .1) if i % 2 == 0 else (0, 0, .4), dur=.008)
    for part, t in (("lower-windows", ready(4.60)), ("upper-windows", ready(8.75))):
        for i, p in enumerate(by(3, part)):
            w.piece(p, t + .0015 * i, 2.0, radial(p["co"], .4), dur=.007)
    w.piece(by(3, "joint")[0], .790, 2.0, (0, 0, .3))
    # The dome: 24 bent plates in three rows. It is fitted together on a cradle, taken apart and riveted on the tower.
    dome = by(3, "dome")[0]
    k = np.arange(len(dome["faces"]))
    sector, row = k % 48 // 6, np.select([k < 48, k < 48 * 8], [2, np.minimum((k // 48 - 1) // 3, 2)], 0)
    here, wait = by(3, "dome")[0], by(2, "dome", "stock")[0]
    away = lambda p: 1.0 * (p["co"] - (p["co"].min(0) + p["co"].max(0)) / 2 * (1, 1, 0) - (0, 0, p["co"][:, 2].min())) * .22
    for i in range(24):
        use = sector + 8 * row == i
        w.piece(wait, .455 + .0020 * i, .690 + .0014 * (23 - i), away(wait), use=use, dur=.009)
        w.piece(here, .820 + .0021 * i, 2.0, away(here), use=use, dur=.010)
    # The plates travel in a stack on the last load of the crane.
    hook = BASE + np.array((-1, -.22, 0)) / math.hypot(1, .22) * 3.81
    use = (sector == 0) & (row == 1)
    mid = np.concatenate([here["co"][list(f)] for f, u in zip(here["faces"], use) if u]).mean(0)
    first, last = STAGES[1] + (4 - AT_STAGE) * CYCLE, STAGES[1] + 4 * CYCLE
    for i in range(5):
        w.piece(here, first - .010 + .002 * i, last + .002 + .001 * i, (0, 0, .3), lambda c, i=i: c - mid + hook + (0, 0, LOAD + .20 + .06 * i), use, KINDS["load"], dur=.004)
    return first


# ---------------------------------------------------------------- the site: comes and goes
def shift(z=0.0, out=0.0):
    def move(co):
        c = co.mean(0)
        r = math.hypot(c[0], c[1])
        return co + np.array((c[0] / r * out, c[1] / r * out, z))
    return move


LEAN = np.array((-.42, .42, 0)) * math.sqrt(.5)  # the ladders of the platforms stand closer to the wall


def quarter(co):
    """A quarter turn round the tower, from the back to the front; the ladder at 135 degrees comes to 45."""
    return np.stack([co[:, 1], -co[:, 0], co[:, 2]], 1)


def site(w, S, stack):
    floor = next(p for p in S[1] if p["chart"] == "floor")
    w.piece(floor, .045, .60, floor["co"] * (-.98, -.98, 0), dur=.03, leaves=False)
    works = {s: [p for p in S[s] if p["group"] == "works"] for s in (1, 2)}
    # Shutters: 34 pieces each, those of stage 1 for the lower half and those of stage 2 for the upper.
    change = SPANS[1][0] + (SPANS[1][1] - SPANS[1][0]) * 6 / 12 - .001
    for s, a, b in ((1, .046, change), (2, change, .790)):
        for i, p in enumerate(works[s][:68]):
            t = i % 34 / 34
            fresh = p["chart"][0] == "fresh"
            come = (0, 0, 0) if s == 2 else (0, 0, -.2) if fresh else (0, 0, .5)  # the second set takes over in its place
            w.piece(p, a + .014 * t if s == 1 else a, b if s == 1 else b + .010 * (1 - t), come, kind=KINDS[f"form {s}"], leaves=False)
    # Scaffolding: poles, two platforms, ladders; copies of them higher up for the upper half.
    rest = works[2][68:]
    poles, one, two, braces, ladders, floor_ = rest[:8], rest[8:72], rest[72:136], rest[136:140], rest[140:-9], rest[-9:]
    cut = next(i for i in range(3, len(ladders)) if ladders[i]["co"][:, 2].max() < ladders[i - 1]["co"][:, 2].max() - 1 or np.ptp(ladders[i]["co"][:, 2]) > 1.5)
    long, short = ladders[:cut], ladders[cut:]

    def platform(pieces, a, b, e0, e1, move=None):
        order = (2, 3, 4, 5, 1, 6, 7, 8)  # of the eight pieces of a side: rails, ropes, joist, planks
        for i, p in enumerate(pieces):
            t = .7 * (i // 8) / 8 + .3 * order[i % 8] / 8
            w.piece(p, a + (b - a) * t, e1 - (e1 - e0) * t, (0, 0, .5), move, dur=.007)
    for i, p in enumerate(poles):
        w.piece(p, .331 + .0016 * i, .955 - .001 * i, (0, 0, .8), dur=.008)
        w.piece(p, .606 + .0010 * i, .920 - .001 * i, (0, 0, .8), shift(4.6, -.10), dur=.008)
    platform(one, .342, .372, .936, .946)
    platform(two, .392, .428, .924, .936)
    for p in braces:
        w.piece(p, .432, .923, (0, 0, .5))
    for height, a, e in ((5.60, .616, .904), (7.75, .672, .892)):
        platform(two, a, a + .022, e, e + .010, shift(height - 3.56))
    for i, p in enumerate(long):
        w.piece(p, .430 + .0006 * i, .936 - .0006 * i, (0, 0, .5))
    for i, p in enumerate(short):
        w.piece(p, .374 + .0006 * i, .946 - .0006 * i, (0, 0, .5))
        for low, a, e in ((3.62, .640, .902), (5.66, .696, .890)):  # a quarter turn to the front, beside the work
            w.piece(p, a + .0006 * i, e - .0006 * i, (0, 0, .5), lambda c, low=low: quarter(c) + LEAN + (0, 0, low))
    # The floor inside, and one more higher up: nobody looks into an empty shaft.
    for i, p in enumerate(floor_):
        w.piece(p, .528 + .0018 * i, .74, (0, 0, .5), leaves=False)
        w.piece(p, .716 + .0018 * i, .90, (0, 0, .5), lambda c: c * (.93, .93, 1) + (0, 0, 3.75), leaves=False)
    crane_pieces(w, [p for p in S[1] if p["group"] == "crane"], stack)
    stock(w, S)


def crane_pieces(w, c, stack):
    assert len(c) == 125
    still, wheel, jib, load = (KINDS[k] for k in ("still", "wheel", "jib", "load"))
    a, off = CRANE[0], .895
    for i in (4, 5, 0, 1, 2, 3, 17, 18, 19, 20):
        w.piece(c[i], .022 + .0012 * i, .925 - .0008 * i, (0, 0, .6))
    w.piece(c[6], .030, .912, (0, 0, .8), dur=.010)
    for n, i in enumerate((21, 22, 23, 24, 25, 26, 27, 28, 9, 10, 7, 8, 11, 12, 13, 14, 15, 16)):
        w.piece(c[i], .056 + .0012 * n, off + .008 - .0004 * n, (0, 0, .6), kind=jib)
    # A thinner mast waits inside the first and lifts the jib; three ropes hold it.
    w.piece(c[6], .572, .8925, (0, 0, 0), lambda v: (v - BASE) * (.68, .68, 1) + BASE, kind=jib, leaves=False)
    for x, y in ((2.6, 4.9), (-1.0, 5.6), (4.6, -3.4)):
        rope = c[102]
        n = len(rope["co"]) // 2
        head, foot = BASE + (0, 0, HEAD + .15), BASE + (x, y, 0)
        ring = rope["co"][:n] - rope["co"][:n].mean(0)
        w.piece(rope, .601, .871, (0, 0, 0), lambda v: np.concatenate([ring + foot, ring + head]), kind=np.repeat((still, jib), n), leaves=False)
    for n, i in enumerate(range(29, 97)):
        w.piece(c[i], .040 + .022 * n / 68, .905 + .016 * (1 - n / 68), (0, 0, .5), kind=wheel)
    for i in range(97, 102):
        w.piece(c[i], .034, .926 if i in (98, 99) else .911, (0, 0, .5))
    n = len(c[102]["co"]) // 2
    w.piece(c[102], .078, off - .003, (0, 0, 0), kind=np.repeat((still, jib), n), leaves=False)
    w.piece(c[103], .078, off - .003, (0, 0, 0), kind=jib, leaves=False)
    w.piece(c[104], .079, .870, (0, 0, 0), kind=np.repeat((jib, load), n), leaves=False)
    for n, i in enumerate(range(105, 125)):
        ropes = i > 121
        w.piece(c[i], .066 + .0006 * n if not ropes else .079, stack - .010 if ropes else stack - .008, (0, 0, .4) if not ropes else (0, 0, 0), kind=load, dur=.006, leaves=not ropes)
        if ropes:
            w.piece(c[i], stack - .010, STAGES[1] + 4 * CYCLE + .008, (0, 0, 0), kind=load, leaves=False)


def stock(w, S):
    one, two = ([p for p in S[s] if p["part"] == "stock"] for s in (1, 2))
    flat = lambda p: (p["co"] - p["co"].min(0)) * (0, 0, -1)
    trough = one[1:7]
    w.piece(one[0], .012, .815, flat(one[0]), dur=.05)
    for i, p in enumerate(trough):
        w.piece(p, .026 + .001 * i, .800 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    posts, sleepers, blocks, cross = one[7:25], one[25:27], one[27:51], one[51:53]
    few, short, _, more = two[7:15], two[15:17], two[17:35], two[35:]
    for p in sleepers:
        w.piece(p, .014, .490, (0, 0, .4))
    for p in short:
        w.piece(p, .489, .742, (0, 0, 0), dur=.002)
    for n, p in enumerate(posts):  # rows of three; eight of them are left at stage 2
        i, j = divmod(n, 3)
        stays = i < 4 and j < 2
        w.piece(p, .018 + .0010 * i + .006 * j, .488 if stays else .452 + .006 * (2 - j) + .0022 * (5 - i), (0, 0, .4), leaves=not stays)
        if stays:
            q = few[i * 2 + j]
            w.piece(q, .488, .708 + .012 * (1 - j) + .0025 * (3 - i) , p["co"] - q["co"], dur=.012, leaves=False)
    for n, p in enumerate(blocks):
        i, j, k = n // 4, n // 2 % 2, n % 2
        gone = k == 1 and i >= 3
        w.piece(p, .024 + .0010 * i + .002 * j + .006 * k, .470 + .003 * (5 - i) + .001 * j if gone else .716 + .008 * (1 - k) + .0015 * (5 - i), (0, 0, .4))
    for p in cross:
        w.piece(p, .022, .672, (0, 0, .4))
    more = more[2:]
    for i, p in enumerate(more):
        cradle = i < 8
        w.piece(p, (.440 if cradle else .505) + .001 * i, (.735 if cradle else .776) - .001 * i, (0, 0, .4), dur=.007)
    for i, p in enumerate(p for p in S[2] if p["part"] == "upper-windows"):
        w.piece(p, .520 + .003 * i, .738 + .003 * i, (0, 0, .4), dur=.007)


def everything(path):
    data = pickle.load(open(path, "rb"))
    w, walls = Works(), Walls(data)
    walls.build(w)
    stack = tower(w, data["stages"], walls)
    site(w, data["stages"], stack)
    w.close()
    w.ready = {z: round(float(walls.reached(z)), 3) for z in (2.55, 3.75, 4.9, 6.75, 7.95, 8.75, 9.6)}
    return w


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", max((tri[w.there(p)].sum(), round(p, 2)) for p in np.linspace(0, 1, 201)), w.ready)
