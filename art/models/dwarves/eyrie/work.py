"""What the three films of the Dwarf Eyrie share (T456): rock that grows, nests that are wound, a crane that follows a list
of places, big things moved by hand. Plain numpy, on ../foundry/going_up.py and ../citadel-wbc2/raising.py.

One number drives a film, progress p from 0 to 1: a piece is there while start <= p < end and comes along `path` during
`dur` (../tower-dwarf/going_up.py). New here:

- `Rock`: a rock given in several shapes, one after the other, all with the same corners. A face gets a new copy only where
  its shape changes, and each copy comes from the place of the last one, so the rock never opens;
- `wind`: the ring of a nest, wound in layers from a thin wreath to the finished one, each layer laid piece by piece;
- `Hook`: the crane follows a list of (hour, turn, height) instead of equal rounds, and carries something else each time.
"""
import importlib.util
import math
import pickle
from pathlib import Path

import numpy as np

from holes import GAME, holes

spec = importlib.util.spec_from_file_location("foundry_going_up", Path(__file__).resolve().parent.parent / "foundry/going_up.py")
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
r = f.r
FIELDS, KINDS, UP, AFTER, BEFORE, smooth = f.FIELDS, r.KINDS, f.UP, r.AFTER, r.BEFORE, f.smooth
OLD, NEW, SITE = r.OLD, r.NEW, r.SITE
middle, sequence, Way, turn, timed, between = r.middle, r.sequence, f.Way, f.turn, f.timed, f.between
STAGES = {1: .30, 2: .56}
HOME = np.array((0, .6, 0))
NEST, NEST_2 = np.array((-.37, .6, 6.2)), np.array((2.72, -1.12, 6.36))  # middle of the rings at level 1 and at level 3
WIDE, WIDE_2 = 1.80, 1.46                                                # radius of their middle lines


def chart(p):
    return str(p["chart"][0]) if isinstance(p["chart"], tuple) else p["chart"]


def load(folder, level):
    """The pieces of a level, by stage. `name`: which building part it is; `use`: the faces its approved model has."""
    data = pickle.load(open(Path(folder) / f"places-{level}.pickle", "rb"))
    for pieces in data["stages"].values():
        for p in pieces:
            p["name"] = chart(p)
    return data["stages"]


def named(pieces, *names):
    return [p for p in pieces if p["name"] in names and p["group"] == "wall"]


def seen(w, p, *a, **k):
    """Only the faces the approved model has: the others lie against something."""
    w.piece(p, *a, use=p["seen"], **k)


def mirrored(p):
    """The same piece seen in a mirror, left for right."""
    size = [len(q) for q in p["faces"]]
    first = np.cumsum([0, *size[:-1]])
    back = np.concatenate([np.arange(a, a + n)[::-1] for a, n in zip(first, size)])
    return {**p, "co": p["co"] * (-1, 1, 1), "faces": [q[::-1] for q in p["faces"]], "uv": p["uv"][back], "no": p["no"][back] * (-1, 1, 1)}


def moved(p, to):
    """The piece with the middle of its foot at `to`."""
    m = middle(p)
    return {**p, "co": p["co"] - (m[0], m[1], p["co"][:, 2].min()) + to}


# ---------------------------------------------------------------- rock
def field(xy, spots):
    return f.field(xy, spots)


def pressed(co, spots, before=None, low=None):
    """The rock laid as high as the spots say, what is above pressed flat; it starts under the ground, or at `low`."""
    z = co[:, 2]
    L = field(co[:, :2], spots)
    if low is not None:
        L = low + L * (L > .01)
    out = np.c_[co[:, :2], f.cap(z, L)]
    if low is None:
        out[:, 2] = np.where(L < .02, z * .02 - .06, out[:, 2])
    if before is not None:
        out[:, 2] = np.maximum(out[:, 2], before[:, 2])
    out[abs(out[:, 2] - z) < .006, 2] = z[abs(out[:, 2] - z) < .006]
    return out


class Rock:
    def __init__(self, pieces):
        self.co = np.concatenate([p["co"] for p in pieces]).astype(float)
        first = np.cumsum([0, *(len(p["co"]) for p in pieces)])
        self.faces = [tuple(int(a + i) for i in q) for a, p in zip(first, pieces) for q in p["faces"]]
        self.uv, self.no = (np.concatenate([p[k] for p in pieces]) for k in ("uv", "no"))
        self.seen = np.concatenate([p["seen"] for p in pieces])
        self.size = np.array([len(q) for q in self.faces])
        self.loop = np.concatenate([np.array(q) for q in self.faces])
        self.first = np.r_[0, np.cumsum(self.size)[:-1]]
        self.owner = np.repeat(np.arange(len(self.faces)), self.size)
        _, point = np.unique(self.co.round(3), axis=0, return_inverse=True)
        self.point = point = point.reshape(-1)
        order = np.argsort(point[self.loop], kind="stable")  # which faces meet in a corner, for the shading
        key = point[self.loop][order]
        start, stop = (np.searchsorted(key, point[self.loop], side) for side in ("left", "right"))
        self.pair = np.repeat(np.arange(len(self.loop)), stop - start), np.concatenate([self.owner[order[a:b]] for a, b in zip(start, stop)])

    def backs(self, co):
        """The faces of which the game camera sees the back."""
        corner = np.stack([self.first, self.first + 1, self.first + 2], 1)
        more = np.flatnonzero(self.size == 4)
        corner = np.concatenate([corner, np.stack([self.first, self.first + 2, self.first + 3], 1)[more]])
        face = np.r_[np.arange(len(self.size)), more]
        out = np.zeros(len(self.size), bool)
        out[face[np.unique(holes(co[self.loop[corner]], .05, GAME, True)[1])]] = True
        return out

    def normals(self, co):
        q = co[self.loop]
        n = np.cross(q[self.first + 1] - q[self.first], q[self.first + 2] - q[self.first])
        unit = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        a, g = self.pair
        near = (unit[self.owner[a]] * unit[g]).sum(1) > .64
        out = np.zeros((len(self.loop), 3))
        np.add.at(out, a[near], n[g[near]])
        size = np.linalg.norm(out, axis=1, keepdims=True)
        out = np.where(size > 1e-9, out / np.maximum(size, 1e-9), UP)
        same = np.linalg.norm(co - self.co, axis=1)[self.loop] < 1e-6
        return np.where(same[:, None], self.no, out)

    def grow(self, w, shapes, times, end, begin=None, dur=.02):
        """shapes[0], and shapes[k + 1] from times[k] on. begin: hour at which shapes[0] appears (None: it is hidden).
        end: when the last copy goes, for all or for each face."""
        assert len(shapes) == len(times) + 1
        n, count = len(times), len(self.faces)
        end = np.broadcast_to(np.asarray(end, float), (count,))
        moves = np.array([np.linalg.norm(b - a, axis=1) > 1e-6 for a, b in zip(shapes, shapes[1:])]).reshape(n, -1)
        change = np.array([np.logical_or.reduceat(m[self.loop], self.first) for m in moves]).reshape(n, count)
        later = np.empty((n + 1, count))
        later[n] = end
        for k in range(n - 1, -1, -1):
            later[k] = np.where(change[k], times[k], later[k + 1])
        folded = [self.backs(q) & (later[i] < AFTER) for i, q in enumerate(shapes)]
        for k in range(-1, n):
            use = change[k] if k >= 0 else np.ones(count, bool)
            if k < 0 and begin is None:
                continue
            t = times[k] if k >= 0 else begin
            use = use & (later[k + 1] > t)
            if not use.any():
                continue
            loops = use[self.owner]
            at = self.loop[loops]
            path = shapes[k][at] - shapes[k + 1][at] if k >= 0 else np.zeros((len(at), 3))
            no = self.normals(shapes[k + 1])
            w.faces(shapes[k + 1][at], no[loops], self.uv[loops], self.size[use], t, later[k + 1][use], path, dur if k >= 0 else .001, leaves=False)
            if k + 1 == n:
                continue
            # Under an overhang the pressed rock is folded over: where a back would be seen for a while it gets a second side.
            use = use & folded[k + 1]
            if use.any():
                loops = np.concatenate([np.arange(a, a + m)[::-1] for a, m in zip(self.first[use], self.size[use])])
                at = self.loop[loops]
                path = shapes[k][at] - shapes[k + 1][at] if k >= 0 else np.zeros((len(at), 3))
                w.faces(shapes[k + 1][at], -no[loops], self.uv[loops], self.size[use], t, later[k + 1][use], path, dur if k >= 0 else .001, leaves=False)

    def height(self, x, y, near=.30, shape=None):
        co = self.co if shape is None else shape
        q = co[self.loop[np.hypot(*(co[self.loop][:, :2] - (x, y)).T) < near]]
        return float(q[:, 2].max()) if len(q) else 0.0


def outline(pieces, mid=HOME, steps=(72, 48), top=12.0):
    """How far from the axis `mid` some rock reaches, by direction and height."""
    rng = np.random.default_rng(3)
    q = np.concatenate([rng.dirichlet((1, 1, 1), 40) @ p["co"][list(t)[:3]] for p in pieces for t in p["faces"]])
    a = ((np.arctan2(q[:, 1] - mid[1], q[:, 0] - mid[0]) / math.tau % 1) * steps[0]).astype(int)
    z = np.clip((q[:, 2] / top * steps[1]).astype(int), 0, steps[1] - 1)
    out = np.zeros(steps)
    np.maximum.at(out, (a, z), np.hypot(q[:, 0] - mid[0], q[:, 1] - mid[1]))

    def far(co):
        a = ((np.arctan2(co[:, 1] - mid[1], co[:, 0] - mid[0]) / math.tau % 1) * steps[0]).astype(int)
        z = np.clip((co[:, 2] / top * steps[1]).astype(int), 0, steps[1] - 1)
        around = np.stack([out[(a + i) % steps[0], np.clip(z + j, 0, steps[1] - 1)] for i in (-1, 0, 1) for j in (-1, 0, 1)])
        return around.min(0)
    return far


# ---------------------------------------------------------------- nests
def wreath(p, part):
    """The ring of a nest with only this part of its thickness, on the same bed."""
    grid = p["co"].reshape(17, 81, 3)
    mid = grid[:-1].mean(0)
    low = grid[..., 2].min(0)
    out = mid + (grid - mid) * part
    out[..., 2] = low + (grid[..., 2] - low) * part
    return out


HEADS, SECTORS = 2, 5  # two men wind it, each half of the round in five goes


def wind(w, p, layers, end=AFTER, start=0.0):
    """layers: (hour, how thick it is then), ...; the last one is the finished ring, of which only what can be seen stays.
    start: where the winding begins, as part of the round. Gives the hour at which it is done."""
    grid = p["co"].reshape(17, 81, 3)
    spot = p["spot"].reshape(17, 81, 2)
    normal = np.zeros((17 * 81, 3))
    np.add.at(normal, np.concatenate([np.array(q) for q in p["faces"]]), p["no"])
    normal = (normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)).reshape(17, 81, 3)
    first = np.r_[0, np.cumsum([len(q) for q in p["faces"]])]
    shapes = [wreath(p, .02)] + [wreath(p, k) for _, k, _ in layers]
    span = 80 // (HEADS * SECTORS)

    def hour(k, i):
        t0, _, t1 = layers[k]
        s = ((i - round(start * 80)) % 80) // span
        return t0 + (t1 - t0) * (s % SECTORS) / SECTORS, (t1 - t0) / SECTORS
    for n, q in enumerate(p["faces"]):
        j, i = divmod(min(q), 81)
        i = min(v % 81 for v in q)
        rows = first[n], first[n + 1]
        for k in range(len(layers)):
            t, dur = hour(k, i)
            last = k + 1 == len(layers)
            stop = hour(k + 1, i)[0] if not last else end if p["seen"][n] else layers[-1][2] + .002
            at = [divmod(v, 81) for v in q]
            co, old = (np.array([s[a, b] for a, b in at]) for s in (shapes[k + 1], shapes[k]))
            w.faces(co, p["no"][rows[0]:rows[1]], p["uv"][rows[0]:rows[1]], [len(q)], t, stop, old - co, dur * .97, leaves=False)
    for k in range(len(layers)):  # the end of a layer, until the next part is laid
        for s in range(HEADS * SECTORS):
            i = (round(start * 80) + s * span) % 80
            t, dur = hour(k, i)
            for c, side in (((i + span) % 80, 1), (i, -1)):
                if side < 0 and s % SECTORS:
                    continue  # there the layer goes on
                stop = t + dur if side > 0 and s % SECTORS < SECTORS - 1 else layers[k][2]
                stop = stop + dur * .97 if side > 0 and s % SECTORS < SECTORS - 1 else stop
                along = np.cross(UP, grid[:-1, c].mean(0) - grid[:-1, :80].mean((0, 1)))
                along *= side / np.linalg.norm(along)
                for j in range(16):
                    a, b, g, h = shapes[k][j, c], shapes[k + 1][j, c], shapes[k + 1][j + 1, c], shapes[k][j + 1, c]
                    if np.linalg.norm(b - a) < .004 and np.linalg.norm(g - h) < .004:
                        continue
                    uv = [spot[j, c], spot[j, min(c + 2, 80)], spot[j + 1, min(c + 2, 80)], spot[j + 1, c]]
                    w.face([a, b, g, h], [along] * 4, uv, t, stop, [np.zeros(3), a - b, h - g, np.zeros(3)], dur * .97)
    return layers[-1][2]


# ---------------------------------------------------------------- the crane: that of the Tower, 1.3 times as large
class Hook:
    """keys: (hour, turn in degrees from its place in the approved stages, height of the hook), in order."""
    BASE, WHEEL = np.array((-6.95, .91, 0)), np.array((-10.265, .91, 1.976))
    LOAD = 8.255                     # height of the hook in both stages
    REACH, AIM = 4.953, math.atan2(-.22, 1)
    long, further, grow = 1.0, np.zeros(3), None

    def __init__(self, keys, side=-1, high=0.0):
        """side: -1 the crane stands on the left, 1 on the right; high: how much taller its mast is."""
        self.keys, self.side, self.raised = sorted(keys), side, high
        self.first, self.last = self.keys[0][0], self.keys[-1][0]
        C = r.Crane
        C.BASE, C.WHEEL = Hook.BASE * (-side, 1, 1), Hook.WHEEL * (-side, 1, 1)
        C.LOAD, C.SPIN = Hook.LOAD, side * math.pi / 2 / 5.59
        self.zero = Hook.AIM if side < 0 else math.pi - Hook.AIM
        C.HOOK = self.place(0)
        self.along = (C.HOOK - C.BASE) / Hook.REACH

    def place(self, deg):
        """Where the hook hangs over the ground at that turn."""
        a = self.zero + math.radians(deg)
        return r.Crane.BASE + Hook.REACH * np.array((math.cos(a), math.sin(a), 0))

    def aim(self, y):
        """Turn at which the hook hangs over the line y."""
        a = math.asin((y - r.Crane.BASE[1]) / Hook.REACH)
        return math.degrees((a if self.side < 0 else math.pi - a) - self.zero)

    def at(self, p):
        k = self.keys
        i = int(np.clip(np.searchsorted([q[0] for q in k], p, "right") - 1, 0, len(k) - 2))
        a, b = k[i], k[i + 1]
        u = float(smooth((p - a[0]) / (b[0] - a[0])))
        lift = a[2] + (b[2] - a[2]) * u
        return math.radians(a[1] + (b[1] - a[1]) * u), lift, r.Crane.SPIN * (lift - Hook.LOAD), self.raised

    def moves(self, p):
        angle, lift, wheel, high = self.at(p)
        return {KINDS["wheel"]: (wheel, 1, 0), KINDS["jib"]: (angle, 1, high), KINDS["load"]: (angle, 1, lift - Hook.LOAD)}

    def hung(self, co, deg, lift):
        """Where something drawn on the hook of the approved stage is at that turn and height."""
        out = r.turned(np.atleast_2d(co) - r.Crane.BASE, deg) + r.Crane.BASE + (0, 0, lift - Hook.LOAD)
        return out if np.ndim(co) > 1 else out[0]

    def unhung(self, co, deg, lift):
        out = r.turned(np.atleast_2d(co) - r.Crane.BASE, -deg) + r.Crane.BASE - (0, 0, lift - Hook.LOAD)
        return out if np.ndim(co) > 1 else out[0]


def round_trip(t, pick, put, up=.05, swing=.05, down=.035, stay=.035, home=.05, low=.02, over=None):
    """Keys of one load: (turn, height) where it is taken and where it is set down. It hangs over its place at t; how long
    the crane lifts, swings there, lowers, waits, swings back and lowers its hook."""
    over = Hook.LOAD if over is None else over
    (a, za), (b, zb) = pick, put
    landed = t + .006 + down
    free = landed + stay + .004 + .6 * down
    return [(t - swing - up, a, za), (t - swing, a, over), (t, b, over), (t + .006, b, over), (landed, b, zb), (landed + stay, b, zb),
            (free, b, over), (free + home, a, over), (free + home + low, a, za)]


def crane(w, stages, a, off, mirror=False, extra=.0):
    """The approved crane without its load goes up from a on and comes down from off on. Gives its loads: (slab and its
    ropes, sheaves and theirs)."""
    one, two = ([mirrored(p) if mirror else p for p in stages[s] if p["group"] == "crane"] for s in (1, 2))
    assert len(one) == 117 and len(two) == 119
    c, jib = one[:105], KINDS["jib"]
    w.pic_now = SITE
    put = lambda p, *q, **k: seen(w, p, *q, **k)  # noqa: E731
    for i in (4, 5, 0, 1, 2, 3, 17, 18, 19, 20):
        put(c[i], a + .0012 * i, off + .030 - .0008 * i, (0, 0, .6))
    put(c[6], a + .008, off + .017, (0, 0, .8), dur=.010)
    for n, i in enumerate((21, 22, 23, 24, 25, 26, 27, 28, 9, 10, 7, 8, 11, 12, 13, 14, 15, 16)):
        put(c[i], a + .034 + .0012 * n, off + .008 - .0004 * n, (0, 0, .6), kind=jib)
    if extra:  # a thinner mast stands inside the first and carries the jib
        mast = c[6]
        put(mast, a + .012, off + .012, (0, 0, .6), lambda v: (v - r.Crane.BASE) * (.72, .72, 1) + r.Crane.BASE - (0, 0, .02), kind=jib)
    for n, i in enumerate(range(29, 97)):
        put(c[i], a + .018 + .022 * n / 68, off + .010 + .016 * (1 - n / 68), (0, 0, .5), kind=KINDS["wheel"])
    for i in range(97, 102):
        put(c[i], a + .012, off + .031 if i in (98, 99) else off + .016, (0, 0, .5))
    n = len(c[102]["co"]) // 2
    w.piece(c[102], a + .056, off - .003, (0, 0, 0), kind=np.repeat((0, jib), n), leaves=False)
    w.piece(c[103], a + .056, off - .003, (0, 0, 0), kind=jib, leaves=False)
    w.piece(c[104], a + .057, off - .003, (0, 0, 0), kind=np.repeat((jib, KINDS["load"]), n), leaves=False)
    w.pic_now = NEW
    return (one[116], one[105:116]), (two[113:], two[105:113])


def on_hook(w, pieces, start, end, path=(0, 0, 0), dur=.012, leaves=False, pic=SITE):
    """Pieces drawn on the hook of the approved stages, while they hang there."""
    old, w.pic_now = w.pic_now, pic
    for p in pieces:
        w.piece(p, start, end, path, kind=KINDS["load"], dur=dur, leaves=leaves)
    w.pic_now = old


# ---------------------------------------------------------------- timber
class Timber(r.Timber):
    def __init__(self, stages):
        S = stages[2]
        self.pole_, self.thin, self.plank_, self.rope, self.rung = S[0], S[6], S[27], S[1], S[35]
        self.beam_ = next(p for p in S if p["part"] == "stock" and p["mat"] == "post" and np.ptp(p["co"][:, 0]) > 3)
        self.cord = [p for p in S if p["group"] == "crane"][104]
        self.board = next(p for p in S if p["part"] == "stock" and p["mat"] == "cap" and np.ptp(p["co"][:, 0]) > 3)

    def beam(self, a, b, wide=.18, thick=.18, up=UP):
        return self.lay(self.beam_, a, b, up, wide, thick)

    def line(self, a, b, r=.024):
        return self.lay(self.cord, a, b, (0, 1, 0), 2 * r, 2 * r)


def bay(w, pieces, t, off, step=.040):
    """One scaffold of the approved stages: posts, ties, deck, ladder; it goes the other way round."""
    low = [p for p in pieces if p["mat"] != "cap"]
    high = [p for p in pieces if p["mat"] == "cap"]
    w.pic_now = SITE
    for some, a, b, e0, e1 in ((low, t, t + step * .7, off + step * .3, off + step), (high, t + step * .65, t + step, off, off + step * .35)):
        for i, p in enumerate(some):
            k = i / len(some)
            seen(w, p, a + (b - a) * k, e1 - (e1 - e0) * k, (0, 0, .7), dur=.010)
    w.pic_now = NEW


def push(w, pieces, keys, end, origin=None, final=None, far=1.3, pic=None, come=None):
    """Something heavy moved by hand. keys: (hour, middle, turn). come: when it first lies at the first place."""
    old = w.pic_now
    w.pic_now = old if pic is None else pic
    origin = np.mean([middle(p) for p in pieces], 0) if origin is None else np.asarray(origin, float)
    way = Way(keys, far=far)
    if come is not None:
        for p in pieces:
            co = (p["co"] - origin) @ way.R[0].T + way.c[0]
            w.piece({**p, "co": co, "no": p["no"] @ way.R[0].T}, come, way.t[0], (0, 0, .4), leaves=False)
    way.carry(w, pieces, origin, end, final)
    w.pic_now = old
    return way


def eggs_in(w, eggs, starts, hours, over, end=AFTER, pic=None):
    """Eggs go from where they lie (`starts`: the way from the nest to there) over the rim into the nest."""
    old = w.pic_now
    w.pic_now = old if pic is None else pic
    I = np.eye(3)
    for n, (p, d) in enumerate(zip(eggs, starts)):
        t0 = hours[0] + (hours[1] - hours[0]) * n / len(eggs)
        t1 = t0 + (hours[1] - hours[0]) / len(eggs)
        c = middle(p)
        a = c + d
        high = max(a[2] + .25, over)
        way = Way([(t0, a, I), (t0 + .25 * (t1 - t0), (a[0], a[1], high), I), (t0 + .7 * (t1 - t0), (c[0], c[1], high), I), (t1, c, I)], far=2.0)
        way.carry(w, [p], c, t1 + .0005)
        w.piece(p, t1 + .0005, end, (0, 0, 0), use=p["seen"])
    w.pic_now = old


def restock(w, one, two, t0, t1, on, off):
    """The rows of the first stage become those of the second: what is alike is moved, the rest goes or comes.
    on: (first, last) hour at which the first rows come; off: at which the last ones go."""
    w.pic_now = SITE
    left, pairs = list(range(len(two))), {}
    for i, p in enumerate(one):
        same = [j for j in left if two[j]["name"] == p["name"] and two[j]["mat"] == p["mat"] and len(two[j]["co"]) == len(p["co"]) and abs(np.ptp(two[j]["co"], 0) - np.ptp(p["co"], 0)).max() < .9]
        near = min(same, key=lambda j: np.linalg.norm(middle(two[j]) - middle(p)), default=None)
        if near is not None and np.linalg.norm(middle(two[near]) - middle(p)) < 1.4:
            pairs[i] = near
            left.remove(near)
    n = len(one)
    when = lambda i: t0 + (t1 - t0) * (n - 1 - i) / n  # noqa: E731
    gone = lambda j: off[1] - (off[1] - off[0]) * j / len(two)  # noqa: E731
    for i, p in enumerate(one):
        a = on[0] + (on[1] - on[0]) * i / n
        if i not in pairs:
            seen(w, p, a, when(i), (0, 0, .4))
            continue
        q = two[pairs[i]]
        w.piece(p, a, when(i), (0, 0, .4), leaves=False)
        w.piece(q, when(i), gone(pairs[i]), middle(p) - middle(q), dur=.016, leaves=False)
    for k, j in enumerate(left):
        seen(w, two[j], t0 + (t1 - t0) * (.3 + .7 * k / max(1, len(left))), gone(j), (0, 0, .4))
    w.pic_now = NEW
