"""The Quarry coming back by itself (T379): every piece and its way. Plain numpy, no Blender.

One number drives everything: progress p, 0 (empty ground) to 1 (finished). Stage 1, the ruin, is p = 0.30 and stage 2,
half restored, is p = 0.56: the approved stages, piece by piece. Nothing remembers the past, so it can stop at any
moment or run backwards. No builders, scaffolding or crane: the fallen stones fly back into the brow and the rock closes.

    back = Return("pieces.npz")     pieces.npz: make_mine.py <work> <out> pieces
    co = back.at(p)                 all corners at that progress; what is away lies DEEP under the ground

Parts, ways and hours work as in ../gold-mine and ../ore-mine/coming_back.py, whose engine is used here. The rock of the
hill is a set of skins. All of them follow one ground, whose height at any p is a mix of the heights of the stages; a rock
that belongs to another stage lies under that ground, and where one gives way to the next they cross corner by corner.
"""
import importlib.util
import math
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("ore_return", Path(__file__).resolve().parents[1] / "ore-mine/coming_back.py")
ore = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ore)
gold, up = ore.gold, ore.up
smooth, q_mul, q_axis, q_of, q_turn, UNIT, STAGES, DEEP = (getattr(gold, n) for n in "smooth q_mul q_axis q_of q_turn UNIT STAGES DEEP".split())

RISE = .150                               # each spot of the hill needs so long to come up
FAN = (.15, 1.85)                         # top of the fallen rock, as in character.py
FOOT = (1.89, -2.57, 0)                   # of the sign
FALL, GROW = {1: .060, 2: .070}, {1: .070, 2: .085}  # how long fallen rock needs to drain and the brow to grow
SPAN = {1: (.312, .556), 2: (.575, .930)}  # the rock changes within these hours
KEYS = [*np.linspace(.01, .225, 13), *np.linspace(*SPAN[1], 19), *np.linspace(*SPAN[2], 23)]
CART = (.335, .405), (.598, .640)         # it turns over; it stands level


def placed(m):
    """Matrix as place, turn and size along its own axes."""
    size = np.linalg.norm(m[:3, :3], axis=0)
    return m[:3, 3].copy(), q_of(m[:3, :3] / size), size


def on_way(seg, p):
    """The place on one way of a Part, as gold.Return.pose gives it."""
    t0, t1, ac, aq, as_, bc, bq, bs, p1, p2, even = seg
    u = np.clip((p - t0) / (t1 - t0), 0, 1)
    u = float(u if even else smooth(u))
    v = 1 - u
    c = v ** 3 * ac + 3 * v * v * u * p1 + 3 * v * u * u * p2 + u ** 3 * bc
    return c, gold.slerp(aq[None], bq[None], np.array([smooth((u - .08) / .84)]))[0], as_ * v + bs * u


class Skin:
    """Points that change shape: shapes[n] at the hour keys[n], straight between them."""

    def __init__(self, part, keys, shapes, home):
        self.part, self.keys, self.shapes, self.home, self.rows = part, np.asarray(keys), shapes, home, None

    def weights(self, p):
        w = np.zeros(len(self.keys))
        n = int(np.clip(np.searchsorted(self.keys, p, "right") - 1, 0, len(w) - 2))
        k = float(np.clip((p - self.keys[n]) / (self.keys[n + 1] - self.keys[n]), 0, 1))
        w[n], w[n + 1] = 1 - k, k
        return w

    def at(self, p):
        return sum(w * s for w, s in zip(self.weights(p), self.shapes) if w)


class Return(ore.Return):
    spin = staticmethod(lambda p: 0.0)
    pose = gold.Return.pose
    HIGH, SUNK = 3.2, 2.9                 # top of the finished hill; how deep the hill of the ruin waits under the ground
    TUCK = False                          # rock of another stage also keeps clear of steep sides

    def __init__(self, path):
        d = self.d = np.load(path)
        self.rnd = np.random.default_rng(379)
        cut = lambda a, n: np.split(a, np.cumsum(n)[:-1])
        self.co_, self.base, sizes = cut(d["co"], d["verts"]), cut(d["base"], d["verts"]), cut(d["sizes"], d["faces"])
        loops = [int(s.sum()) for s in sizes]
        self.faces = list(zip(sizes, cut(d["corner"], loops), cut(d["uv"], loops)))
        self.mat = np.where(d["team"], "blue", "")
        self.kind, self.ground = d["kind"], d["ground"]
        self.gx, self.gy = d["gx"], d["gy"]
        self.where = [{1: [], 2: [], 3: []} for _ in self.kind]  # piece -> stage -> its matrices, the fallen copies last
        for i, s, m in zip(d["at_piece"], d["at_stage"], d["at"]):
            self.where[i][int(s)].append(m)
        self.parts, self.bits, self.skins, self.holes, self.soft_ = [], [], [], [], []
        self.hill()
        self.still()
        self.wood()
        self.load()
        self.fallen()
        self.close()
        for s in self.skins:
            s.rows = np.where(self.owner == self.parts.index(s.part))[0]
        self.soft = np.concatenate([np.full(len(b[2]), k) for b, k in zip(self.bits, self.soft_)])

    def new(self, name, rows, pivot=None, stage=3, co=None):
        n = len(self.bits)
        part = super().new(name, rows, pivot, stage, co)
        self.soft_ += [bool(self.d["soft"][i]) for i in rows]
        assert len(self.bits) == n + len(rows)
        return part

    # -------------------------------------------------------- the ground of the hill
    def grid(self, a, x, y):
        """Value of a grid at places x, y."""
        i = np.clip((np.asarray(x, float) - self.gx[0]) / .02, 0, len(self.gx) - 1.001)
        j = np.clip((np.asarray(y, float) - self.gy[0]) / .02, 0, len(self.gy) - 1.001)
        a0, b0 = i.astype(int), j.astype(int)
        u, v = i - a0, j - b0
        return (a[b0, a0] * (1 - u) + a[b0, a0 + 1] * u) * (1 - v) + (a[b0 + 1, a0] * (1 - u) + a[b0 + 1, a0 + 1] * u) * v

    def height(self, s, x, y):
        return self.grid(self.ground[s - 1], x, y)

    def hour(self, s, x, y):
        """When the ground at x, y starts to change from stage s to the next, and how long it needs."""
        a, b = self.height(s, x, y), self.height(s + 1, x, y)
        wild = .012 * np.sin(np.asarray(x) * 5.1 + 1.3 * np.sin(np.asarray(y) * 4.3))
        down = b < a - .03
        far = np.hypot(np.asarray(x) - FAN[0], np.asarray(y) - FAN[1])
        lo = SPAN[s][0]
        t = np.where(down, lo + .012 + (.095 if s == 1 else .110) * np.minimum(far / 3, 1),
                     (.385 if s == 1 else .665) + (.075 if s == 1 else .150) * np.clip(b / self.HIGH, 0, 1)) + wild
        return t, np.where(down, FALL[s], GROW[s])

    def phase(self, s, x, y, p):
        t, long = self.hour(s, x, y)
        return np.clip((p - t) / long, 0, 1)

    def under(self, x, y, p, near=.10):
        """A height that is inside the rock at x, y: under the lowest of the ground round it."""
        out = np.full(len(x), 9.)
        for a in np.r_[0, np.arange(8) * math.pi / 4]:
            i, j = x + near * math.cos(a), y + near * math.sin(a)
            h = self.height(1, i, j)
            for s in (1, 2):
                h = h + (self.height(s + 1, i, j) - self.height(s, i, j)) * smooth(self.phase(s, i, j, p))
            out = np.minimum(out, h)
        return out - .06

    def sunk(self, x, y, p):
        """How deep the hill still is on its way out of the empty ground: the middle comes first."""
        t = .012 + .055 * np.clip(np.hypot(np.asarray(x) - 1.0, np.asarray(y) - 1.6) / 3.6, 0, 1)
        return self.SUNK * (1 - smooth((p - t) / RISE))

    def into(self, s, x, y):
        """Direction into the rock of stage s."""
        h, e = self.ground[s - 1], .12
        gx, gy = ((self.grid(h, x + a, y + b) - self.grid(h, x - a, y - b)) / (2 * e) for a, b in ((e, 0), (0, e)))
        n = np.stack([gx, gy, -np.ones_like(gx)], -1)
        return n / np.linalg.norm(n, axis=-1, keepdims=True)

    def hill(self):
        shown = {"hill12": (1, 2, 3), "hill1": (1, 3), "hill2": (2, 3), "hill": (3,), "patch1": (1,), "patch2": (2,)}
        for i in (i for i, k in enumerate(self.kind) if k in shown):
            kind, co, (x, y) = self.kind[i], self.co_[i], self.base[i].T
            on = shown[kind]
            own = 3 if kind.startswith("hill") else on[0]

            high = {s: self.height(own if s in on else s, x, y) for s in (1, 2, 3)}  # where it is shown it is exact
            down = lambda s: self.into(s, x, y) * .4 - up(.8)

            def shape(p):
                if kind == "hill12":  # the rock that is the same in all stages
                    return co - up(1) * self.sunk(x, y, p)[:, None]
                h, deep, dig = high[1], 0, np.zeros((len(co), 3)) if 1 in on else self.into(1, x, y) * .12 + down(1) * .6
                for s in (1, 2):
                    if p < SPAN[s][0]:
                        break
                    u = self.phase(s, x, y, p)
                    h = high[s] + (high[s + 1] - high[s]) * smooth(u)
                    here, then = s in on, s + 1 in on
                    side = self.into(s, x, y) * (1 - u[:, None]) + self.into(s + 1, x, y) * u[:, None]
                    if here and not then:
                        near, deep = smooth((u - .3) / .4), smooth((u - .7) / .3)
                    elif then and not here:
                        near, deep = 1 - smooth((u - .3) / .4), 1 - smooth(u / .3)
                    else:
                        near = deep = np.full(len(co), 0. if here else 1.)
                    dig = side * .12 * near[:, None] + down(s) * .6 * deep[:, None]
                out = co + up(1) * (h - high[own] - self.sunk(x, y, p))[:, None] + dig
                if self.TUCK and p >= SPAN[1][0]:
                    out[:, 2] -= deep * np.maximum(0, out[:, 2] - self.under(out[:, 0], out[:, 1], p))
                return out
            first = 0 if 1 in on else SPAN[1][0] if 2 in on else SPAN[2][0]
            last = 2.0 if 3 in on else SPAN[on[0]][1]
            keys = [k for k in KEYS if first - 1e-9 <= k <= last + 1e-9 and (kind != "hill12" or k < .23)]
            shapes = [shape(k) for k in keys]
            home = next(n for n, k in enumerate(keys) if (k > .22 if own == 1 or kind == "hill12" else k >= SPAN[own - 1][1] - 1e-9))
            part = self.new("rock " + kind, [i], (0, 0, 0), own, shapes[home])
            part.start, part.end = first or .010, last
            self.skins.append(Skin(part, keys, shapes, home))
        self.skins.sort(key=lambda k: self.parts.index(k.part))

    # -------------------------------------------------------- places
    def ride(self, part, b, x, y):
        """Up with the hill at x, y, to its place in the ruin."""
        part.start, t = .010, [k for k in KEYS if k < .23]
        deep = [float(self.sunk(x, y, k)) for k in t]
        for k in range(len(t) - 1):
            if deep[k] != deep[k + 1]:
                part.go(t[k], t[k + 1], (b[0] - up(deep[k]), *b[1:]), (b[0] - up(deep[k + 1]), *b[1:]), even=True)

    def low(self, part, b):
        """How far the part reaches above its middle when turned so."""
        return q_turn(np.asarray(b[1])[None], (part.co - part.pivot) * b[2])[:, 2].max()

    def emerge(self, part, b, t0, long, lean=0.0, more=.12):
        a = self.rnd.uniform(0, math.tau)
        turn = q_mul(q_axis((math.cos(a), math.sin(a), 0), math.radians(lean)), b[1])
        deep = b[0][2] + self.low(part, (b[0], turn, b[2])) + more
        part.start = t0
        part.go(t0, t0 + long, (b[0] - up(deep), turn, b[2]), b)

    def toss(self, part, b, t0, long=.030):
        """Out of the ground in a bow, to lie at b."""
        r = self.rnd
        a = b[0] * (1, 1, 0) + (*r.normal(0, .3, 2), -.25 - np.max(b[2]) * .1)
        turn, high = q_mul(q_axis(r.normal(size=3), r.uniform(1.5, 3)), b[1]), r.uniform(.4, 1.2)
        part.start = t0
        part.go(t0, t0 + long, (a, turn, b[2]), b, up(high), up(high), True)

    def rigid(self, name, rows, frame, stage=3, pivot=None):
        """A part of pieces that move together. frame: stage -> matrix of the space it is drawn in."""
        world = {s: m for s, m in frame.items()}
        back = np.linalg.inv(world[3])
        co = []
        for i in rows:
            m = back @ self.where[i][3][0]
            co.append(self.co_[i] @ m[:3, :3].T + m[:3, 3])
        co = np.concatenate(co)
        c = (co.min(0) + co.max(0)) / 2 if pivot is None else back[:3, :3] @ np.asarray(pivot, float) + back[:3, 3]
        part = self.new(name, rows, c, stage, co)
        place = {}
        for s, m in world.items():
            at, q, size = placed(m)
            place[s] = at + m[:3, :3] @ c, q, size
        return part, place

    def alone(self, i, name=None):
        return self.rigid(name or str(self.kind[i]), [i], {s: m[0] for s, m in self.where[i].items() if m})

    # -------------------------------------------------------- what stays where it is
    def still(self):
        r = self.rnd
        for i, k in enumerate(self.kind):
            if k not in ("boulder", "floor", "block"):
                continue
            part, at = self.alone(i)
            b = at[3]
            wide = np.ptp(part.co, axis=0).max()
            if k == "boulder":
                self.emerge(part, b, .030 + .03 * r.random(), .150)
            elif k == "floor":
                self.emerge(part, b, .205, .060)
            elif wide > .24:
                x, y = b[0][:2]
                if self.height(3, x, y) > .1 or self.height(1, x, y) > .1:  # it leans on the hill
                    self.ride(part, b, x, y)
                else:
                    self.emerge(part, b, r.uniform(.085, .185), .075, r.uniform(5, 14))
            else:
                self.toss(part, b, r.uniform(.13, .262))

    # -------------------------------------------------------- wood and iron
    def family(self, kind, frame=None):
        """The pieces of a kind: those that keep together in all stages, and the loose ones."""
        rows = [i for i, k in enumerate(self.kind) if k == kind]
        if frame is None:
            count = lambda i: sum(self.same(i, j, rows[0]) for j in rows)
            lead = max(rows, key=lambda i: sum(self.together(i, j) for j in rows))
            frame = {s: self.where[lead][s][0] for s in (1, 2, 3)}
        fast = [i for i in rows if self.fast(i, frame)]
        return fast, [i for i in rows if i not in fast], frame

    def fast(self, i, frame):
        rel = [np.linalg.inv(frame[s]) @ self.where[i][s][0] for s in (1, 2, 3)]
        return all(abs(m - rel[2]).max() < 1e-3 for m in rel)

    def together(self, i, j):
        return self.fast(i, {s: self.where[j][s][0] for s in (1, 2, 3)})

    def carried(self, part, rel, t0, t1, seg, steps=10):
        """The part keeps its place on the cart while the cart is on its way."""
        t = np.linspace(t0, t1, steps + 1)

        def at(p):
            c, q, _ = on_way(seg, p)
            return c + q_turn(q, rel[0]), q_mul(q, rel[1]), rel[2]
        for a, b in zip(t, t[1:]):
            part.go(a, b, at(a), at(b), even=True)

    def wood(self):
        frame = {s: m for s, m in zip((1, 2, 3), self.d["cart"])}
        fast, loose, _ = self.family("cart", frame)
        cart, at = self.rigid("cart", fast, frame)
        self.cart_at = at
        self.emerge(cart, at[1], .135, .120, 7, .45)  # its wheels stick out
        cart.go(*CART[0], at[1], at[2], up(3.0), up(2.4))
        cart.go(*CART[1], at[2], at[3], up(.35), up(.25))
        self.cart_way = cart.segs[-2:]
        # The cart's own place gives that of what is fixed to it.
        self.on_cart = lambda b, s: (q_turn(at[s][1] * (1, -1, -1, -1), b[0] - at[s][0]), q_mul(at[s][1] * (1, -1, -1, -1), b[1]), b[2])
        wheels = {}
        for i in (i for i, k in enumerate(self.kind) if k == "wheel"):
            wheels.setdefault(str(self.where[i][3][0].round(4).tolist()), []).append(i)
        self.lost = []
        for rows in [*wheels.values(), *([i] for i in loose)]:
            name = "wheel" if self.kind[rows[0]] == "wheel" else "board"
            part, b = self.rigid(name, rows, {s: self.where[rows[0]][s][0] for s in (1, 2, 3)})
            rel = {s: self.on_cart(b[s], s) for s in (1, 2, 3)}
            fixed = {s: np.linalg.norm(rel[s][0] - rel[3][0]) < .01 for s in (1, 2, 3)}
            out = q_turn(at[2][1], rel[3][0] * (0, 1, 0)) * (2 if name == "wheel" else 0)  # wheels go on from the side
            if fixed[1]:
                self.emerge(part, b[1], .135, .120)
                part.segs.pop()
                self.carried(part, rel[3], .135, .255, cart.segs[0], 6)
            else:
                self.emerge(part, b[1], .175, .070, 9)
            if fixed[1] and fixed[2]:
                self.carried(part, rel[3], *CART[0], self.cart_way[0])
            elif fixed[2]:
                part.go(.400, .445, b[1], b[2], up(1.5), out + up(.4 if name == "wheel" else 1.6))
            else:  # it comes off while the cart turns
                part.go(.345, .400, b[1], b[2], up(1.8), up(1.0))
            if fixed[2]:
                self.carried(part, rel[3], *CART[1], self.cart_way[1])
            else:
                part.go(.612, .660, b[2], b[3], up(.9), out + up(.3))
        # ladder: up again, then its rungs
        fast, loose, frame = self.family("ladder")
        part, b = self.rigid("ladder", fast, frame)
        self.emerge(part, b[1], .195, .050, 4)
        part.go(.478, .528, b[1], b[2], up(2.6) + (0, -.6, 0), up(1.2) + (0, -1.6, 0))
        n = 0
        for i in loose:
            part, b = self.alone(i, "rung")
            self.emerge(part, b[1], .195, .050, 4)
            stands = np.linalg.norm(b[2][0] - b[3][0]) < .01
            if stands:
                part.go(.515, .552, b[1], b[2], up(1.8), (0, -1.0, .3))
            else:
                part.go(.350 + .02 * n, .390 + .02 * n, b[1], b[2], up(.9), up(.7))
                part.go(.680 + .03 * n, .722 + .03 * n, b[2], b[3], up(1.8), (0, -1.0, .3))
                n += 1
        # sign: it turns up round its foot
        fast, loose, frame = self.family("sign")
        assert not loose
        part, b = self.rigid("sign", fast, frame, pivot=FOOT)
        self.emerge(part, b[1], .185, .070)
        part.go(.418, .468, b[1], b[2])
        part.go(.580, .610, b[2], b[3])
        for n, i in enumerate(i for i, k in enumerate(self.kind) if k == "barrel"):
            part, b = self.alone(i, "keg")
            self.emerge(part, b[1], .175 + .015 * n, .060, 8)
            part.go(.452 + .025 * n, .502 + .025 * n, b[1], b[2], up(1.3), up(.9))
            if np.linalg.norm(b[2][0] - b[3][0]) > .01:
                part.go(.590, .630, b[2], b[3], up(.7), up(.6))

    # -------------------------------------------------------- loose rock
    def load(self):
        """The stones of the cart. Eight slabs are not back in the half restored quarry: the rock took them."""
        self.slabs, n = [], 0
        for i in (i for i, k in enumerate(self.kind) if k == "load"):
            m = self.where[i]
            mine = {1: m[1][0], 3: m[3][0]}
            two = np.linalg.inv(self.d["cart"][1]) @ (m[2][0] if m[2] else np.eye(4))
            if m[2] and abs(two - np.linalg.inv(self.d["cart"][2]) @ m[3][0]).max() < 1e-3:
                mine[2] = m[2][0]
            part, b = self.rigid("slab" if 2 not in mine or np.ptp(self.co_[i], axis=0).max() > .3 else "bit", [i], mine)
            self.lies(part, b[1])
            if 2 in b:
                t = .425 + .0030 * n
                n += 1
                part.go(t, t + .036, b[1], b[2], up(1.8), up(1.5), True)
                self.carried(part, self.on_cart(b[3], 3), *CART[1], self.cart_way[1], 6)
            else:
                self.slabs.append((part, b, i))

    def lies(self, part, b):
        """A stone of the ruin comes with the hill it lies on, or out of the ground."""
        x, y = b[0][:2]
        if self.height(1, x, y) > .05:
            self.ride(part, b, x, y)
        elif np.ptp(part.co, axis=0).max() * np.max(b[2]) > .3:
            self.emerge(part, b, self.rnd.uniform(.12, .200), .070, self.rnd.uniform(5, 14))
        else:
            self.toss(part, b, self.rnd.uniform(.17, .262))

    def copies(self, s):
        """The fallen stones of a stage: (piece, place). Those of the cart itself come first in the list."""
        out = []
        for i in (i for i, k in enumerate(self.kind) if k == "load"):
            for m in self.where[i][s]:
                at, q, size = placed(m)
                c = (self.co_[i].min(0) + self.co_[i].max(0)) / 2
                out.append((i, (at + m[:3, :3] @ c, q, size), abs(size - 1).max() < 1e-3))
        return [(i, b) for i, b, own in out if not own]

    def spots(self, s, count):
        """Places on the brow that grow after stage s, in the order in which they do."""
        x, y = np.meshgrid(self.gx[::5], self.gy[::5])
        x, y = x.ravel(), y.ravel()
        gain = self.height(s + 1, x, y) - self.height(s, x, y)
        some = np.where(gain > .18)[0]
        some = self.rnd.choice(some, count, replace=len(some) < count, p=gain[some] / gain[some].sum())
        t, long = self.hour(s, x[some], y[some])
        order = np.argsort(t)
        return x[some][order], y[some][order], (t + .6 * long)[order]

    def fly(self, part, a, t0, s, x, y, t1):
        """Up from a and into the growing brow."""
        inward = self.into(s + 1, np.array([x]), np.array([y]))[0]
        size = np.linalg.norm((part.co - part.pivot) * a[2], axis=1).max()
        r = np.linspace(0, math.tau, 13)
        px, py = (np.concatenate([[c], *(c + inward[k] * size + size * f * w(r) for f in (.5, 1))]) for k, c, w in ((0, x, np.cos), (1, y, np.sin)))
        h = self.height(s, px, py) + (self.height(s + 1, px, py) - self.height(s, px, py)) * smooth(self.phase(s, px, py, t1))
        goal = np.array([x + inward[0] * size, y + inward[1] * size, max(h.min(), 0) - size])
        turn = q_mul(q_axis(self.rnd.normal(size=3), self.rnd.uniform(.8, 2.2)), a[1])
        away = (*(-inward[:2] * .8), 0)
        part.go(t0, t1, a, (goal, turn, a[2]), up(self.rnd.uniform(1.2, 2.2)) + np.array(away) * .6, -inward * 1.1 + up(.5))

    def leaves(self, s, b):
        """The last hour a stone may lie at b before the rock under it drains."""
        t, _ = self.hour(s, *b[0][:2])
        return float(t) - .004

    def fallen(self):
        one, two = self.copies(1), self.copies(2)
        # Stones of the ruin that lie on in the half restored quarry: the same shape and nearly the same size.
        free, pairs = set(range(len(one))), []
        for i, b in two:
            like = [n for n in free if one[n][0] == i]
            if like:
                n = min(like, key=lambda n: abs(np.log(one[n][1][2] / b[2])).sum() + .2 * np.linalg.norm(one[n][1][0] - b[0]))
                free.discard(n)
            else:
                n = None
            pairs.append((i, b, n))
        going = [("slab", *q) for q in self.slabs]
        for n in sorted(free):
            i, b = one[n]
            part = self.stone(i)
            self.lies(part, b)
            going.append(("stone", part, {1: b}, i))
        going.sort(key=lambda q: self.leaves(1, q[2][1]))
        for (what, part, b, _), x, y, t1 in zip(going, *self.spots(1, len(going))):
            t0 = min(self.leaves(1, b[1]) + (.03 * self.rnd.random() if self.height(1, *b[1][0][:2]) < .05 else 0), t1 - .045)
            self.fly(part, b[1], max(t0, .306), 1, x, y, t1)
            part.end = t1
            if what == "slab":
                part.gap, part.end = (t1, 3.0), 2.0
        stay = []
        for i, b, n in pairs:
            part = self.stone(i)
            t, long = self.hour(1, *b[0][:2])
            t1 = float(max(t + long, .39)) + .01 + .02 * self.rnd.random()
            if n is None:  # no stone like it in the ruin: the ground gives it
                self.toss(part, b, t1)
            else:
                a = one[n][1]
                self.lies(part, a)
                t0 = max(self.leaves(1, a), .306)
                part.go(t0, max(t1, t0 + .05), a, b, up(1.6), up(1.1))
            stay.append((part, b, i))
        self.reload(stay)
        going = sorted((q for q in stay if q), key=lambda q: self.leaves(2, q[1]))
        for (part, b, _), x, y, t1 in zip(going, *self.spots(2, len(going))):
            self.fly(part, b, max(min(self.leaves(2, b), t1 - .05), .566), 2, x, y, t1)
            part.end = t1

    def reload(self, stay):
        """What the cart still lacks. A fallen stone that goes there leaves the list `stay` (part, place, piece)."""
        # Eight slabs of the cart: a fallen stone of the same shape if there is one, else a stone out of the last rubble.
        for n, (part, b, i) in enumerate(self.slabs):
            t1 = .872 + .0135 * n
            like = [k for k, q in enumerate(stay) if q and q[2] == i]
            if like:
                k = max(like, key=lambda k: stay[k][1][2].max())
                a, old = stay[k][1], stay[k][0]
                t, long = self.hour(2, *a[0][:2])
                t, long = float(t), float(long)
                down = a[0] + up(self.height(3, *a[0][:2]) - self.height(2, *a[0][:2]))
                if abs(down[2] - a[0][2]) > .005:
                    old.go(t, t + long, a, (down, a[1], a[2]))
                a = down, a[1], a[2]
                old.go(t1 - .045, t1, a, b[3], up(2.0), up(1.5))
                part.gap = part.gap[0], 2.0
                part.end = part.gap[0]
                stay[k] = None
            else:
                x, y = FAN[0] - .5 + self.rnd.normal(0, .25), .2 + self.rnd.normal(0, .3)
                a = np.array([x, y, -.45]), q_mul(q_axis(self.rnd.normal(size=3), 1.5), b[3][1]), b[3][2]
                part.gap = part.gap[0], t1 - .048
                part.go(t1 - .048, t1, a, b[3], up(3.0), up(1.5))

    def stone(self, i):
        return self.new("stone", [i], None, 1, self.co_[i])

    def there(self, p):
        return gold.Return.there(self, p)
