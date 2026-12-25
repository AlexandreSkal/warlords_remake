"""What the five films of the clay Citadel share (T413): walls in layers, domes in plates, scaffolds, the crane. Plain numpy.

One number drives a film, progress p from 0 to 1, as for the Tower and the Armory (../tower-dwarf/going_up.py says how a
piece is there while start <= p < end and comes along `path` during `dur`). New here:

- `pic`: which picture set a face uses. OLD: that of the level below; NEW: that of this level; SITE: that of level 1,
  for timber, crane and stock. In the film that builds level 1 all are the same.
- a wall can be given a new coat (`coat`): each layer slides from the old surface to the new one.
- scaffolds are laid out for any round wall (`Timber`), from the poles and planks of the approved stage.
"""
import importlib.util
import math
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("tower_going_up", Path(__file__).resolve().parent.parent / "tower-dwarf/going_up.py")
tower = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tower)
DEEP, UP, smooth = tower.DEEP, tower.UP, tower.smooth
FIELDS = (*tower.FIELDS, "pic")
OLD, NEW, SITE = 0, 1, 2
KINDS = {"still": 0, "wheel": 1, "jib": 2, "load": 3}
TEAM = ("paint", "cloth")
BEFORE, AFTER = -1.0, 2.0  # stands from the start; stands at the end
MAIN = np.array((0, 2.0))  # middle of the main body


def main_r(z):
    """Radius of the main body."""
    return float(np.interp(z, (0, 6.8), (5.5, 3.76)))


# ---------------------------------------------------------------- the crane: that of the Tower, 1.5 times as large
class Crane:
    BASE, HEAD = np.array((10.2, 4.25, 0)), 11.55
    WHEEL, SPIN = np.array((14.025, 4.25, 2.28)), math.pi / 2 / 6.45  # a quarter turn between the loads of the two stages
    LOAD, AT = 3.07, .66       # height of the tub in stage 1; how far a cycle is when it is set down
    PICK = math.radians(60)    # where it takes its load, beside the planks
    HOOK = np.array((4.62, 3.02, 0))

    def __init__(self, first, cycle, count, put, over, grow=None, raised=0.0, aim=0.0, pick=None, long=1.0, slow=False):
        """count loads from `first`; put, over: height of the tub over the wall and on its way, for each load.
        aim: turn of the jib where it sets down, from HOOK; long: how much longer the jib is; grow: (start and time of
        the mast growing by `raised` metres, and the same for shrinking)."""
        self.first, self.cycle, self.count, self.put, self.over = first, cycle, count, put, over
        self.aim, self.pick, self.long = aim, self.PICK if pick is None else pick, long
        # Parts of a cycle: lifted, swung there, set down, taken off, lifted, swung back. slow: a longer time for the turn.
        self.parts = (.01, .24, .45, .60, .65, .73, .89, 1) if slow else (.02, .36, .48, .55, .67, .71, .81, 1)
        far = self.HOOK - self.BASE
        self.reach = float(np.hypot(*far[:2]))
        self.along = far / self.reach
        self.further = self.along * self.reach * (long - 1)
        self.last, self.grow, self.raised = first + cycle * count, grow, raised

    def at(self, p):
        """Turn of the jib, height of the tub, turn of the wheel, how far the mast has grown."""
        q = min(max(p, self.first), self.last - 1e-9)
        n = (q - self.first) / self.cycle
        c, k = n % 1, int(n)
        put, over = self.put[k], max(self.put[k] + .5, self.over[k])
        t = self.parts
        there = float(smooth((c - t[1]) / (t[2] - t[1])) - smooth((c - t[5]) / (t[6] - t[5])))
        turn = self.pick * (1 - there) + self.aim * there
        lift = float(np.interp(c, t, (0, over, over, put, put, over, over, 0)))
        grown = self.raised * float(smooth((p - self.grow[0]) / self.grow[1]) - smooth((p - self.grow[2]) / self.grow[3])) if self.grow else 0.0
        return turn, lift, self.SPIN * (lift - self.LOAD), grown

    def moves(self, p):
        turn, lift, wheel, grown = self.at(p)
        return {KINDS["wheel"]: (wheel, 1, 0), KINDS["jib"]: (turn, 1, grown), KINDS["load"]: (turn, 1, lift - self.LOAD)}


# ---------------------------------------------------------------- pieces
class Works(tower.Works):
    def __init__(self, crane=None):
        super().__init__()
        self.crane, self.pic_now = crane, NEW

    def faces(self, *a, pic=None, **k):
        super().faces(*a, **k)
        self.rows[-1]["pic"] = np.full(len(self.rows[-1]["size"]), self.pic_now if pic is None else pic)

    def close(self):
        for k in FIELDS:
            setattr(self, k, np.concatenate([r[k] for r in self.rows]))
        self.prepare()
        return self

    def face(self, co, no, uv, start, end, path, dur, leaves=False, pic=None):
        """One face; turned round when it would look the wrong way."""
        co, no, uv, path = (np.asarray(v, float) for v in (co, no, uv, path))
        if len(path.shape) == 1:
            path = np.tile(path, (len(co), 1))
        side = np.cross(co - co.mean(0), np.roll(co, -1, 0) - co.mean(0)).sum(0)
        if np.linalg.norm(side) < 1e-7 or end <= start:
            return
        if side @ no.mean(0) < 0:
            co, no, uv, path = (v[::-1] for v in (co, no, uv, path))
        self.faces(co, no, uv, [len(co)], start, end, path, dur, leaves=leaves, pic=pic)

    def piece(self, p, *a, turn=0, **k):
        """As in the Tower; `turn`: by how many degrees `move` turns the piece, for its normals."""
        super().piece({**p, "mat": "paint" if p["mat"] in TEAM else "other", "no": turned(p["no"], turn) if turn else p["no"]}, *a, **k)

    def at(self, p):
        o = self.owner
        co = self.co + self.path * self.on_way(p)[o][:, None]
        for k, (turn, _, high) in self.crane.moves(p).items():
            use = self.kind == k
            c, s = math.cos(turn), math.sin(turn)
            if k == KINDS["wheel"]:
                d = co[use] - Crane.WHEEL
                co[use] = Crane.WHEEL + np.stack([d[:, 0] * c - d[:, 2] * s, d[:, 1], d[:, 0] * s + d[:, 2] * c], 1)
            else:
                d = co[use] - Crane.BASE
                co[use] = Crane.BASE + np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2] + high], 1)
        co[~self.there(p)[o], 2] -= DEEP
        return co


def turned(co, deg, mid=(0, 0)):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y = co[:, 0] - mid[0], co[:, 1] - mid[1]
    return np.stack([mid[0] + x * c - y * s, mid[1] + x * s + y * c, co[:, 2]], 1)


def chart(p):
    return str(p["chart"][0]) if isinstance(p["chart"], tuple) else p["chart"]


def middle(p):
    return (p["co"].min(0) + p["co"].max(0)) / 2


def outward(p, out, mid=MAIN):
    """Every corner comes from `out` metres further from the axis."""
    d = p["co"][:, :2] - np.asarray(mid)[:2]
    d = d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    return np.c_[d * out, np.zeros(len(d))]


def rise(p, z=None):
    """It comes up out of the height z (its own foot)."""
    return (p["co"] - (p["co"][:, 2].min() if z is None else z)) * (0, 0, -1)


def sequence(w, pieces, a, b, e0, e1, move=None, path=(0, 0, .5), dur=.010, turn=0, **k):
    """One after the other, and away in the opposite order."""
    for i, p in enumerate(pieces):
        t = i / max(1, len(pieces))
        w.piece(p, a + (b - a) * t, e1 - (e1 - e0) * t if e1 < 1 else AFTER, path, move, dur=dur, turn=turn, **k)


# ---------------------------------------------------------------- round walls of clay
class Raw:
    """The bare clay of the approved stages: tops and inside of a wall under work."""

    def __init__(self, data):
        S = data["stages"][2]
        top = next(p for p in S if p["chart"] == "body-2-top-1")
        self.top = top["spot"].reshape(-1, 3, 2)
        self.sheet = data["sheets"]["body-2-inside"]

    def strip(self, i):
        """Places of the corners of quad i across a wall top: outer i, outer i+1, inner i+1, inner i."""
        j = i % (len(self.top) - 1)
        return np.array([self.top[j, 0], self.top[j + 1, 0], self.top[j + 1, 2], self.top[j, 2]])

    def inside(self, along, z):
        x = abs((along + 9) % 18 - 9) - 4.5  # there and back, so that no seam shows
        return np.array((x, .3 + abs((z + 5) % 10 - 5), 1)) @ self.sheet


class Round:
    """A turned wall: n columns of m points going up, with place on the picture and normal."""

    def __init__(self, p):
        m = p["faces"][0][1]
        no = np.zeros((len(p["co"]), 3))
        np.add.at(no, np.concatenate([np.array(f) for f in p["faces"]]), p["no"])
        no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
        self.co, self.uv, self.no = (np.asarray(v, float).reshape(-1, m, v.shape[1]) for v in (p["co"], p["spot"], no))
        half = len(self.co) // 2
        d = self.co[:, 0, :2] - self.co[:half * 2:half, 0, :2].mean(0)  # rough middle, only for the angles
        d = self.co[:, 0, :2] - self.co[:-1, 0, :2].mean(0)
        self.angle = np.unwrap(np.arctan2(d[:, 0], -d[:, 1]))
        self.angle[-1] = self.angle[0] + math.tau
        self.done()

    def done(self):
        self.z = np.maximum.accumulate(self.co[:, :, 2], 1)
        self.n, self.low, self.high = len(self.z), float(self.z[:, 0].min()), float(self.z[:, -1].min())
        self.axis = self.co[:-1, :, :2].mean(0)  # by row

    def like(self, angles):
        """The same surface with other columns; angles from the first one on, a whole turn."""
        new = object.__new__(Round)
        for k in ("co", "uv", "no"):
            v = getattr(self, k)
            setattr(new, k, np.stack([np.stack([np.interp(angles, self.angle, v[:, j, c]) for c in range(v.shape[2])], 1) for j in range(v.shape[1])], 1))
        new.angle = np.asarray(angles)
        new.done()
        return new

    def with_columns(self, extra, close=.004):
        a0 = self.angle[0]
        extra = [(a - a0) % math.tau + a0 for a in extra]
        angles = [a for a in self.angle if min((abs(a - e) for e in extra), default=9) > close or a in (self.angle[0], self.angle[-1])]
        return self.like(sorted([*angles, *extra]))

    def at(self, i, z):
        """Point, place and normal of column i at the height z."""
        r = self.z[i]
        j = int(min(max(np.searchsorted(r, z, "right"), 1), len(r) - 1))
        f = min(max((z - r[j - 1]) / (r[j] - r[j - 1]), 0), 1) if r[j] > r[j - 1] else 0.0
        return tuple(v[i, j - 1] * (1 - f) + v[i, j] * f for v in (self.co, self.uv, self.no))

    def centre(self, z):
        r = self.z.mean(0)
        return np.array([np.interp(z, r, self.axis[:, k]) for k in (0, 1)])

    def inner(self, i, z, thick):
        p = self.at(i, z)[0]
        d = p[:2] - self.centre(z)
        r = np.hypot(*d)
        return np.r_[self.centre(z) + d * max(.05, 1 - thick / r), z]

    def quads(self, i, lo, hi):
        """The faces between columns i and i + 1 from lo to hi (two heights each): (corners as (column, height))."""
        rows = [j for j in range(self.z.shape[1]) if lo[0] < self.z[i, j] < hi[0] or lo[1] < self.z[i + 1, j] < hi[1]]
        line = [[l, *(min(max(self.z[i + e, j], l), h) for j in rows), h] for e, l, h in ((0, lo[0], hi[0]), (1, lo[1], hi[1]))]
        for j in range(len(rows) + 1):
            if max(line[0][j + 1] - line[0][j], line[1][j + 1] - line[1][j]) > 1e-5:
                yield ((i, line[0][j]), (i + 1, line[1][j]), (i + 1, line[1][j + 1]), (i, line[0][j + 1]))


def uneven(i, k, n):
    """Layers are not laid with a ruler."""
    return 0 if k in (0, n) else .035 * math.sin(i * 1.7 + k * 2.3) + .02 * math.sin(i * .6 + k)


class Clay:
    """Layers of one wall. hours: (first, last, count). Two opposite quarters go first, the other two follow."""

    def __init__(self, w, raw, G, thick, hidden=None, gap=None):
        self.w, self.raw, self.G, self.thick = w, raw, G, thick
        self.hidden = hidden or (lambda v: False)
        self.gap = gap or (lambda i: 0.0)
        self.finish = {}
        self.cut = [0, *(i for i in range(1, G.n - 1) if self.quarter(i) != self.quarter(i - 1))]

    def quarter(self, i):
        a = (self.G.angle[i] + self.G.angle[i + 1]) / 2 - self.G.angle[0]
        return int(a / (math.pi / 2)) % 4

    def plan(self, i, hours):
        t0, t1, n = hours
        dt = (t1 - t0) / n
        a = (self.G.angle[i] + self.G.angle[i + 1]) / 2 - self.G.angle[0]
        along = a / (math.pi / 2) % 1
        d = dt * .36
        return [(t0 + dt * (k + .5 * (self.quarter(i) % 2)) + .25 * along * d, d) for k in range(n)]

    def raise_(self, lo, hi, hours, end, over, out):
        """From lo to hi (a height for each column). end: when the finished face takes over; over(i): when the last top is
        covered; out: when the inside is closed from above."""
        w, G, n = self.w, self.G, hours[2]
        lo, hi = (np.broadcast_to(np.asarray(v, float), (G.n,)) for v in (lo, hi))
        level = [lo + (hi - lo) * k / n + np.array([uneven(i % (G.n - 1), k, n) for i in range(G.n)]) for k in range(n + 1)]
        gap = np.array([self.gap(i) for i in range(G.n)])
        plans = [self.plan(i, hours) for i in range(G.n - 1)]
        # Beside a doorway a layer is laid once it is higher than the arch there; it then fills down to the arch.
        laid = np.array([[(level[k + 1][i:i + 2] >= gap[i:i + 2] + .01).all() and (level[k + 1][i:i + 2] - level[k][i:i + 2]).max() >= .01 for k in range(n)] for i in range(G.n - 1)])
        for i, plan in enumerate(plans):
            for k, (start, dur) in enumerate(plan):
                if not laid[i, k]:
                    continue
                l, h = np.maximum(level[k if k == 0 or laid[i, k - 1] else 0][i:i + 2], gap[i:i + 2]), level[k + 1][i:i + 2]
                mid = (G.at(i, h.mean())[0] + G.at(i + 1, h.mean())[0]) / 2
                foot = [G.at(i + e, l[e])[0] for e in (0, 1)]
                if not self.hidden(mid):
                    for q in G.quads(i, l, h):
                        v = [G.at(*c) for c in q]
                        w.face([a[0] for a in v], [a[2] for a in v], [a[1] for a in v], start, end, [foot[c - i] - a[0] for (c, _), a in zip(q, v)], dur)
                a, b = (G.at(i + e, h[e])[0] for e in (0, 1))
                ia, ib = (G.inner(i + e, h[e], self.thick) for e in (0, 1))
                ja, jb = (G.inner(i + e, l[e], self.thick) for e in (0, 1))
                inner = (ia + ib) / 2
                if self.hidden((mid + inner) / 2) and self.hidden(inner):
                    continue
                w.face([a, b, ib, ia], [UP] * 4, self.raw.strip(i), start, plan[k + 1][0] + dur * .8 if k + 1 < n else over(i), [foot[0] - a, foot[1] - b, jb - ib, ja - ia], dur, pic=SITE)
                back = [np.r_[G.centre(h.mean()) - inner[:2], 0]] * 4
                x = [G.angle[i + e] * 3.3 for e in (0, 1)]
                w.face([ja, jb, ib, ia], back, [self.raw.inside(x[0], l[0]), self.raw.inside(x[1], l[1]), self.raw.inside(x[1], h[1]), self.raw.inside(x[0], h[0])],
                       start, out, [np.zeros(3), np.zeros(3), jb - ib, ja - ia], dur, pic=SITE)
                for e, near in ((0, (i - 1) % (G.n - 1)), (1, (i + 1) % (G.n - 1))):  # an upright end, while the next quarter is behind or where the doorway is
                    c = i + e
                    late = plans[near][k][0] + plans[near][k][1]
                    if not laid[near, k]:
                        later = np.flatnonzero(laid[near, k:])
                        late = plans[near][k + later[0]][0] + plans[near][k + later[0]][1] if len(later) else end
                    elif self.quarter(near) == self.quarter(i) or late <= start + dur:
                        continue
                    o, f, ii, jj = (a, foot[0], ia, ja) if e == 0 else (b, foot[1], ib, jb)
                    t = np.cross(UP, (o - np.r_[G.centre(o[2]), o[2]])) * (1 if e else -1)
                    q = self.raw.strip(i)
                    w.face([f, jj, ii, o], [t / max(np.linalg.norm(t), 1e-6)] * 4, [q[0], q[3], q[2], q[1]], start, late, [np.zeros(3), np.zeros(3), jj - ii, f - o], dur, pic=SITE)

    def lower(self, lo, hi, hours, open_):
        """Take the wall of the level below down from hi to lo, the other way round. open_: when it is open from above."""
        w, G, (t0, t1, n) = self.w, self.G, hours
        level = [lo + (hi - lo) * k / n for k in range(n + 1)]
        for i in range(G.n - 1):
            ends = [(t1 - (e - t0), d) for e, d in self.plan(i, hours)]
            for k, (end, dur) in enumerate(ends):
                l, h = [level[k]] * 2, [level[k + 1]] * 2
                foot = [G.at(i + e, l[e])[0] for e in (0, 1)]
                for q in G.quads(i, l, h):
                    v = [G.at(*c) for c in q]
                    w.face([a[0] for a in v], [a[2] for a in v], [a[1] for a in v], BEFORE, end, [foot[c - i] - a[0] for (c, _), a in zip(q, v)], dur, True, OLD)
                a, b = (G.at(i + e, h[e])[0] for e in (0, 1))
                ia, ib = (G.inner(i + e, h[e], self.thick) for e in (0, 1))
                ja, jb = (G.inner(i + e, l[e], self.thick) for e in (0, 1))
                w.face([a, b, ib, ia], [UP] * 4, self.raw.strip(i), open_ if k == n - 1 else ends[k + 1][0] - ends[k + 1][1], end, [foot[0] - a, foot[1] - b, jb - ib, ja - ia], dur, True, SITE)
                back = [np.r_[G.centre(h[0]) - ((ia + ib) / 2)[:2], 0]] * 4
                x = [G.angle[i + e] * 3.3 for e in (0, 1)]
                w.face([ja, jb, ib, ia], back, [self.raw.inside(x[0], l[0]), self.raw.inside(x[1], l[1]), self.raw.inside(x[1], h[1]), self.raw.inside(x[0], h[0])],
                       open_, end, [np.zeros(3), np.zeros(3), jb - ib, ja - ia], dur, True, SITE)


def coat(w, raw, old, new, lo, hi, hours, hidden=None, end=AFTER):
    """New clay over the old wall (or the old one scraped to its new shape), layer by layer from the foot up. Both have
    the same columns. The old faces are here until their layer is done over; below `lo` and above `hi` they are not."""
    clay = Clay(w, raw, new, .3)
    t0, _, n = hours
    level = [lo + (hi - lo) * k / n for k in range(n + 1)]
    hidden = hidden or (lambda v: False)
    for i in range(new.n - 1):
        plan = clay.plan(i, hours)
        for k, (start, dur) in enumerate(plan):
            l, h = [level[k]] * 2, [level[k + 1]] * 2
            if hidden((new.at(i, h[0])[0] + new.at(i + 1, h[0])[0]) / 2):
                continue
            w.pic_now = OLD
            for q in old.quads(i, l, h):
                v = [old.at(*c) for c in q]
                w.face([a[0] for a in v], [a[2] for a in v], [a[1] for a in v], BEFORE, start, (0, 0, 0), .01)
            w.pic_now = NEW
            for q in new.quads(i, l, h):
                v = [new.at(*c) for c in q]
                w.face([a[0] for a in v], [a[2] for a in v], [a[1] for a in v], start, end, [old.at(*c)[0] - a[0] for c, a in zip(q, v)], dur)
            a, b, c, d = new.at(i, h[0])[0], new.at(i + 1, h[1])[0], old.at(i + 1, h[1])[0], old.at(i, h[0])[0]
            for e, near in ((0, (i - 1) % (new.n - 1)), (1, (i + 1) % (new.n - 1))):  # the end of a layer, until the next quarter reaches it
                late = sum(clay.plan(near, hours)[k])
                if clay.quarter(near) == clay.quarter(i) or late <= start + dur:
                    continue
                f, o, g, t = (new.at(i + e, l[0])[0], new.at(i + e, h[0])[0], old.at(i + e, l[0])[0], old.at(i + e, h[0])[0])
                side = np.cross(UP, o - np.r_[new.centre(o[2]), o[2]]) * (1 if e else -1)
                q = raw.strip(i)
                w.face([f, g, t, o], [side / max(np.linalg.norm(side), 1e-6)] * 4, [q[0], q[3], q[2], q[1]], start, late, [g - f, np.zeros(3), np.zeros(3), t - o], dur, pic=SITE)
            w.pic_now = SITE
            w.face([a, b, c, d], [UP] * 4, raw.strip(i), start, plan[k + 1][0] + dur if k + 1 < n else start + 2.5 * dur, [d - a, c - b, np.zeros(3), np.zeros(3)], dur)
            w.pic_now = NEW
    return [clay.plan(i, hours)[-1][0] + clay.plan(i, hours)[-1][1] for i in range(new.n - 1)]


# ---------------------------------------------------------------- iron
def plates(p, sectors, rows, open_=False):
    """Which plate each face of a dome belongs to: rows from the foot, sectors round it."""
    c = np.array([p["co"][list(f)].mean(0) for f in p["faces"]])
    m = middle(p)
    z = (c[:, 2] - c[:, 2].min()) / np.ptp(c[:, 2])
    a = np.arctan2(c[:, 0] - m[0], m[1] - c[:, 1]) / math.tau % 1
    up = np.minimum((np.arcsin(np.clip(z, 0, 1)) / (math.pi / 2) * rows).astype(int), rows - 1)
    return up * sectors + np.minimum((a * sectors + 1e-6).astype(int), sectors - 1)


def dome(w, p, a, b, up=True, sectors=8, rows=3, move=None, dur=.012, start=BEFORE, end=AFTER):
    """Riveted plate by plate from the rim between a and b, or taken down the other way."""
    which, count = plates(p, sectors, rows), sectors * rows
    base = middle(p) * (1, 1, 0) + (0, 0, p["co"][:, 2].min())
    way = (p["co"] - base) * .22 + (0, 0, .05)
    for i in range(count):
        use = which == i
        if not use.any():
            continue
        t = a + (b - a) * (i if up else count - 1 - i) / count
        w.piece(p, t if up else start, end if up else t + dur, way, move, use, dur=dur)


# ---------------------------------------------------------------- timber
class Timber:
    """Poles, planks and ropes of the approved stage 2, laid between any two points."""

    def __init__(self, data):
        S = data["stages"][2]
        self.pole_, self.thin, self.plank_, self.rope = S[4], S[47], S[14], S[9]
        self.rung = S[49]

    def lay(self, p, a, b, up=UP, wide=None, thick=None):
        """The piece from a to b; its width lies across `up`."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        co, n = p["co"], len(p["co"]) // 2
        s0, s1 = co[:n].mean(0), co[n:].mean(0)
        u = (s1 - s0) / np.linalg.norm(s1 - s0)
        d = co - s0 - np.outer((co - s0) @ u, u)
        _, _, axes = np.linalg.svd(d - d.mean(0))
        v = axes[0]
        x = np.cross(u, v)
        long = np.linalg.norm(b - a)
        U = (b - a) / long
        V = np.cross(np.asarray(up, float), U)
        V = V / np.linalg.norm(V) if np.linalg.norm(V) > 1e-6 else np.array((1., 0, 0))
        X = np.cross(U, V)
        q = np.stack([(co - s0) @ u / np.linalg.norm(s1 - s0) * long, d @ v, d @ x], 1)
        for k, size in ((1, wide), (2, thick)):
            if size:
                q[:, k] *= size / np.ptp(q[:, k])
        R = np.stack([U, V, X])
        no = np.stack([p["no"] @ u, p["no"] @ v, p["no"] @ x], 1) @ R
        return {**p, "co": a + q @ R, "no": no}

    def pole(self, a, b, r=.08, thin=False):
        up = UP if abs((np.asarray(b, float) - a)[2]) < .9 * np.linalg.norm(np.asarray(b, float) - a) else (0, 1, 0)
        return self.lay(self.thin if thin else self.pole_, a, b, up, 2 * r, 2 * r)

    def plank(self, a, b, wide=.24, up=UP):
        return self.lay(self.plank_, a, b, up, wide, .055)

    def lashing(self, at):
        return {**self.rope, "co": self.rope["co"] - middle(self.rope) + at}

    def ladder(self, foot, head, across):
        foot, head, t = (np.asarray(v, float) for v in (foot, head, across))
        t = t / np.linalg.norm(t) * .24
        out = [self.pole(foot + s * t, head + s * t, .042, True) for s in (-1, 1)]
        n = max(3, int(np.linalg.norm(head - foot) / .36))
        return out + [self.lay(self.rung, foot + (head - foot) * (k + .6) / n - t * 1.15, foot + (head - foot) * (k + .6) / n + t * 1.15, UP) for k in range(n)]

    def ring(self, mid, wall, out, angles, decks, z0=0.0, planks=3, top=1.0, rails=True, post=None):
        """A scaffold on part of a circle: posts at the angles, at each deck planks from the wall to them.
        wall(z): radius of the wall; out: radius of the posts. Gives [posts and braces, deck 1, deck 2, ...]."""
        polar = lambda deg, r, z: np.array((mid[0] + math.sin(math.radians(deg)) * r, mid[1] - math.cos(math.radians(deg)) * r, z))  # noqa: E731
        low = [self.pole(polar(a, out, z0), polar(a, out, max(decks) + top), post or .08) for a in angles]
        for q, (a, b) in enumerate(zip(angles, angles[1:])):  # one brace in every second bay
            if q % 2 == 0:
                low.append(self.pole(polar(a, out + .07, z0 + .3), polar(b, out + .07, decks[0] - .3), .045, True))
        sets = [low]
        for z in decks:
            deck = []
            r0 = wall(z) + .08
            for a in angles:
                deck.append(self.pole(polar(a, r0, z - .10), polar(a, out + .16, z - .10), .05, True))
                deck.append(self.lashing(polar(a, out, z - .06)))
            for q, (a, b) in enumerate(zip(angles, angles[1:])):
                deck.append(self.pole(polar(a, out + .08, z - .20), polar(b, out + .08, z - .20), .055, True))
                m = math.radians((b - a) / 2)
                wide = (out - r0) / planks
                for k in range(planks):
                    far = (r0 + wide * (k + .5)) * math.cos(m)
                    half = (r0 + wide * (k + .5)) * math.sin(m) + (.08 if q % 2 else -.03)
                    d, t = polar((a + b) / 2, 1, 0) - polar(0, 0, 0), polar((a + b) / 2 + 90, 1, 0) - polar(0, 0, 0)
                    c = np.array((mid[0], mid[1], z - .025 + .012 * (q % 2))) + d * far
                    deck.append(self.plank(c - t * half, c + t * half, wide - .02))
                if rails:
                    deck.append(self.pole(polar(a, out + .06, z + .85), polar(b, out + .06, z + .85), .04, True))
            sets.append(deck)
        return sets


def scaffold(w, sets, hours, last):
    """hours: when each set of Timber.ring goes up (start); last: (start of the first to go, of the posts). From the top down."""
    w.pic_now = SITE
    n = len(sets)
    for k, (pieces, t) in enumerate(zip(sets, hours)):
        e = last[1] if k == 0 else last[0] + (last[1] - last[0]) * (n - 1 - k) / max(1, n - 1)
        sequence(w, pieces, t, t + .028, e, e + .022, path=(0, 0, .6 if k else .9))
    w.pic_now = NEW


# ---------------------------------------------------------------- the crane and its load
def crane_pieces(w, c, a, off, load_out, back):
    """c: the 125 pieces of the approved crane. a: when it begins to go up; off: when it comes down; load_out: when the tub
    leaves the hook; back: when the slings do."""
    assert len(c) == 125
    w.pic_now = SITE
    wheel, jib, load = (KINDS[k] for k in ("wheel", "jib", "load"))
    C = w.crane
    longer = None if C.long == 1 else lambda v: v + np.maximum((v - C.BASE) @ C.along, 0)[:, None] * C.along * (C.long - 1)
    further = None if C.long == 1 else lambda v: v + C.further
    for i in (4, 5, 0, 1, 2, 3, 17, 18, 19, 20):
        w.piece(c[i], a + .0012 * i, off + .030 - .0008 * i, (0, 0, .6))
    w.piece(c[6], a + .008, off + .017, (0, 0, .8), dur=.010)
    for n, i in enumerate((21, 22, 23, 24, 25, 26, 27, 28, 9, 10, 7, 8, 11, 12, 13, 14, 15, 16)):
        w.piece(c[i], a + .034 + .0012 * n, off + .008 - .0004 * n, (0, 0, .6), further if i in (11, 12, 13) else longer if i in (7, 8, 9, 10) else None, kind=jib)
    if w.crane.grow:  # a thinner mast waits inside the first and lifts the jib
        w.piece(c[6], w.crane.grow[0] - .002, off - .0025, (0, 0, 0), lambda v: (v - Crane.BASE) * (.68, .68, 1) + Crane.BASE, kind=jib, leaves=False)
    for n, i in enumerate(range(29, 97)):
        w.piece(c[i], a + .018 + .022 * n / 68, off + .010 + .016 * (1 - n / 68), (0, 0, .5), kind=wheel)
    for i in range(97, 102):
        w.piece(c[i], a + .012, off + .031 if i in (98, 99) else off + .016, (0, 0, .5))
    n = len(c[102]["co"]) // 2
    w.piece(c[102], a + .056, off - .003, (0, 0, 0), kind=np.repeat((0, jib), n), leaves=False)
    w.piece(c[103], a + .056, off - .003, (0, 0, 0), longer, kind=jib, leaves=False)
    w.piece(c[104], a + .057, back, (0, 0, 0), further, kind=np.repeat((jib, load), n), leaves=False)
    for n, i in enumerate(range(105, 125)):
        ropes = i > 121
        w.piece(c[i], a + .044 + .0006 * n if not ropes else a + .057, load_out if not ropes else back, (0, 0, .4) if not ropes else (0, 0, 0), further, kind=load, dur=.006, leaves=not ropes)
    w.pic_now = NEW


def stack_of_plates(w, p, sector, t, gone, sectors=8, rows=3):
    """Plates of a dome in the slings, instead of the tub."""
    use = plates(p, sectors, rows) == sector
    mid = np.concatenate([p["co"][list(f)] for f, u in zip(p["faces"], use) if u]).mean(0)
    for i in range(5):
        w.piece(p, t - .010 + .002 * i, gone + .001 * i, (0, 0, .3), lambda c, i=i: c - mid + Crane.HOOK + w.crane.further + (0, 0, Crane.LOAD + .28 + .07 * i), use, KINDS["load"], dur=.004)
