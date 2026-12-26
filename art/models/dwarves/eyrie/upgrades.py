"""The Dwarf Eyrie raised from level to level (T456): from the finished level n - 1 at p = 0 to the finished level n at
p = 1, on the same plot. Plain numpy, on work.py.

    w = everything(<dir with places-N.pickle>, n)
    men(w, n)                                          the Smiths and their jobs, for smiths.py

The nest stays in use. Level 2: two beams are pushed under it, four posts carry them, and it goes up 1.6 m in four hops
while the new crag grows under it; the old one is worked into the new teeth, sector by sector.
Level 3: the crane stands on the right, a third taller mast in it. A hood of rock grows behind the nest, with a scaffold
round its back, and a ledge out of the crag, on props; on the ledge the second nest is wound and gets its five eggs.
"""
import math

import numpy as np

import work as k
from work import AFTER, BEFORE, HOME, NEW, OLD, SITE, UP, middle, named, sequence


class Upgrade:
    def __init__(self, folder, level, hook, seconds):
        self.S = k.load(folder, 1)
        self.a = self.S[3] if level == 2 else k.load(folder, level - 1)[3]
        self.b = k.load(folder, level)[3]
        self.T, self.h = k.Timber(self.S), hook
        self.w = w = k.r.Works(hook)
        w.ways, w.stages, w.seconds, w.S = {}, {}, seconds, self.S
        self.done = set()

    def old(self, *names):
        return self.take(self.a, names)

    def new(self, *names):
        return self.take(self.b, names)

    def take(self, level, names):
        out = [p for p in named(level, *names) if id(p) not in self.done]
        assert out, names
        self.done |= {id(p) for p in out}
        return out

    def reshape(self, p, q, t, dur=.03):
        """The same piece, moved or with another shape."""
        assert p["co"].shape == q["co"].shape
        self.w.pic_now = OLD
        self.w.piece(p, BEFORE, t, (0, 0, 0), use=p["seen"], leaves=False)
        self.w.pic_now = NEW
        self.w.piece(q, t, AFTER, p["co"] - q["co"], use=q["seen"], dur=dur)

    def keep(self, t):
        """All that is alike in both levels takes the picture of the new one at t; it looks the same."""
        for p in self.a:
            if id(p) in self.done:
                continue
            same = [q for q in self.b if id(q) not in self.done and q["name"] == p["name"] and q["co"].shape == p["co"].shape and abs(q["co"] - p["co"]).max() < .02]
            if same:
                self.reshape(p, same[0], t, .01)
                self.done |= {id(p), id(same[0])}

    def hidden(self, names, t):
        """Pieces the new level does not draw, because it covers them: they go when that has happened."""
        self.w.pic_now = OLD
        for p in named(self.a, *names):
            if id(p) not in self.done:
                self.w.piece(p, BEFORE, t, (0, 0, 0), use=p["seen"], leaves=False)
                self.done.add(id(p))

    def change(self, name, go, come, away=(0, 0, .3)):
        """Small things that are not in the other level."""
        d = lambda p: away(p) if callable(away) else away  # noqa: E731
        self.w.pic_now = OLD
        some = [p for p in named(self.a, name) if id(p) not in self.done]
        for i, p in enumerate(some):
            self.w.piece(p, BEFORE, go[0] + (go[1] - go[0]) * (i + 1) / len(some), d(p), use=p["seen"], dur=.012)
        self.w.pic_now = NEW
        more = [p for p in named(self.b, name) if id(p) not in self.done]
        for i, p in enumerate(sorted(more, key=lambda q: middle(q)[2])):
            self.w.piece(p, come[0] + (come[1] - come[0]) * i / len(more), AFTER, d(p), use=p["seen"], dur=.012)
        self.done |= {id(p) for p in [*some, *more]}

    def close(self):
        left = [p["name"] for q in (self.a, self.b) for p in q if id(p) not in self.done and p["seen"].any()]
        assert not left, ("nothing happens to", left)
        self.w.pic_now = NEW
        return self.w.close()

    # ------------------------------------------------ the site
    def stock(self, on, off, mirror=False):
        """Slabs on sleepers, long timber, boards: some of the stock of stage 1."""
        w = self.w
        w.pic_now = SITE
        some = [p for p in self.S[1] if p["group"] == "stock" and not p["name"].startswith("sheaf")]
        some = [k.mirrored(p) if mirror else p for p in some]
        for i, p in enumerate(some):
            f = i / len(some)
            k.seen(w, p, on[0] + (on[1] - on[0]) * f, off[1] - (off[1] - off[0]) * f, (0, 0, .4), dur=.012)
        return some

    def slab(self, loads, slab, cords, pick, spot):
        """loads: (hour over its place, from pick-up to there, from there to the ground)."""
        w, h = self.w, self.h
        for t, lead, down in loads:
            land = t + .006 + down
            come = k.r.turned(np.array(((h.side * -2.2, -2.6, 0),)), -pick)[0]
            k.on_hook(w, [slab], t - lead - .035, land, come, dur=.030)
            k.on_hook(w, [slab], land, land + .010)
            k.on_hook(w, cords, t - lead - .008, land + .010)
            w.pic_now = SITE
            flat = {**slab, "co": h.hung(slab["co"], spot, h.at(land + .001)[1])}
            w.piece(flat, land + .010, land + .034, (0, 0, -.75), dur=.022)


# ---------------------------------------------------------------- level 2
HOPS, HOP = (.200, .290, .380, .470), .4
# (x, y, how wide, how high): the teeth, in the order in which they grow
TEETH = ((-2.25, .7, 1.7, 3.6), (2.1, .8, 1.7, 3.6), (-1.45, 2.15, 1.7, 4.2), (.3, -1.02, 1.6, 3.4), (1.55, -.65, 1.6, 3.6), (1.7, 2.1, 1.7, 4.2), (.25, 2.45, 1.8, 4.8),
         (-2.25, .7, 1.9, 6.5), (2.1, .8, 1.9, 6.5), (0, .6, 9, 6.5))
GROW = .130, .400
TAKEN = .410, .625                 # the old crag is worked into the new one, a sector at a time
SECTORS = (-90, -40, 10, 60, 120, 180, 230)  # middle of each, degrees from +x
LOADS = ((.205, .095, .030), (.470, .095, .030))
SIDE = 4.75                        # the posts stand there, left and right


def two_hook():
    pull = -53
    h = k.Hook([(0, pull, 0), (1, pull, 0)])
    keys = [(0, pull, k.Hook.LOAD - .3)]
    spot = h.aim(-1.7)                                         # clear of the nest, at the foot of the teeth
    for t, _, _ in LOADS:
        keys += k.round_trip(t, (pull, .05), (spot, 1.55), .045, .050, .030, .018, .045, .025)
    h.keys = [*keys, (1, pull, k.Hook.LOAD - .3)]
    assert all(b[0] - a[0] > 1e-6 for a, b in zip(h.keys, h.keys[1:]))
    h.first, h.last = 0, 1
    return h


def lifted(u, old, new, lift=True):
    """The nest goes up hop by hop; half way it takes the picture of the new level."""
    w, n = u.w, len(HOPS)
    w.pic_now = OLD
    w.piece(old, BEFORE, HOPS[0], (0, 0, 0), leaves=False)
    for j, t in enumerate(HOPS):
        w.pic_now = OLD if j < 1 else NEW
        p = old if j < 1 else new
        up = HOP * (j + 1) - (0 if j < 1 else HOP * n)
        last = j + 1 == n
        w.piece({**p, "co": p["co"] + (0, 0, up)}, t, AFTER if last else HOPS[j + 1], (0, 0, -HOP), use=p["seen"] if last else None, dur=.036, leaves=False)


def frame(u):
    """Posts, beams under the nest, ropes, a deck on each side."""
    w, T = u.w, u.T
    w.pic_now = SITE
    ys = (-.80, 1.80)
    for n, s in enumerate((-1, 1)):
        x = s * SIDE
        parts = [T.beam((x, -1.9, .10), (x, 2.9, .10), .26, .20)]
        parts += [T.beam((x, y, .1), (x, y, 7.75), .24, .24, (0, 1, 0)) for y in ys]
        parts += [T.pole((x, y + d * 1.05, .2), (x, y, 2.2), .07) for y, d in zip(ys, (-1, 1))]
        parts += [T.beam((x, -1.25, 7.85), (x, 2.25, 7.85), .26, .22)]
        parts += [T.pole((x, y, 6.7), (x, y + d * 1.0, 7.75), .06) for y, d in zip(ys, (1, -1))]
        parts += [T.pole((x - s * .1, y, 4.36), (x + s * .92, y, 4.36), .06) for y in ys]
        parts += [T.pole((x, y, 3.45), (x + s * .80, y, 4.30), .05) for y in ys]
        parts += [T.plank((x + s * (.22 + .25 * i), -1.25, 4.45), (x + s * (.22 + .25 * i), 2.2, 4.45), .24) for i in range(3)]
        parts += T.ladder((x + s * .45, -3.0, 0), (x + s * .45, -1.15, 5.3), (1, 0, 0))
        sequence(w, parts, .030 + .012 * n, .100 + .012 * n, .770, .850, path=(0, 0, .8), dur=.016)
    low = 5.42 - .125
    for i, y in enumerate((-.55, 1.55)):
        a, b = np.array((-SIDE - .3, y, low)), np.array((SIDE + .3, y, low))
        beam = T.beam(a, b, .24, .24)
        w.pic_now = SITE
        w.piece(beam, .120 + .014 * i, HOPS[0], (9.4, 0, 0), dur=.040, leaves=False)
        for j, t in enumerate(HOPS):
            last = j + 1 == len(HOPS)
            w.piece({**beam, "co": beam["co"] + (0, 0, HOP * (j + 1))}, t, .720 + .012 * i if last else HOPS[j + 1], (0, 0, -HOP), dur=.036, leaves=False)
        w.piece({**beam, "co": beam["co"] + (0, 0, HOP * 4)}, .720 + .012 * i, .765 + .012 * i, (9.4, 0, 0), dur=.040)
        w.rows[-1]["start"][:] = .720 + .012 * i
        w.rows[-1]["dur"][:] = .0445                       # it stands still first: see on_way
        for s in (-1, 1):
            for d in (-.15, .15):
                top = np.array((s * SIDE, y + d, 7.80))
                for j in range(len(HOPS) + 1):
                    foot = np.array((s * SIDE, y + d, low - .13 + HOP * j))
                    p = T.line(top, foot, .03)
                    path = np.where((p["co"][:, 2] < (top[2] + foot[2]) / 2)[:, None], (0, 0, -HOP if j else .0), 0.0)
                    w.piece(p, HOPS[j - 1] if j else .172, HOPS[j] if j < 4 else .715, path, dur=.036 if j else .005, leaves=False)


def two(folder):
    u = Upgrade(folder, 2, two_hook(), 32)
    w, h = u.w, u.h
    (slab, cords), _ = k.crane(w, u.S, .012, .740)
    u.stock((.008, .070), (.640, .780))
    u.slab(LOADS, slab, cords, -53, h.aim(-1.7))
    frame(u)
    for name in ("nest", "nest-bottom", *(f"nest-egg-{i}" for i in range(1, 7))):
        lifted(u, u.old(name)[0], u.new(name)[0])
    # new rock: the core follows the nest, the teeth lean against it
    w.pic_now = NEW
    core = k.Rock(u.new("crag"))
    flat = lambda L: np.c_[core.co[:, :2], k.f.cap(core.co[:, 2], L)]  # noqa: E731
    core.grow(w, [flat(2.4), flat(5.30), *(flat(5.30 + HOP * (j + 1)) for j in range(3)), core.co], [.150, *(t + .010 for t in HOPS)], AFTER, begin=.140, dur=.034)
    fresh = u.new("teeth")
    teeth = k.Rock(fresh)
    shapes = []
    for n in range(len(TEETH)):
        shapes.append(k.pressed(teeth.co, TEETH[:n] or ((0, 0, .01, 0),), shapes[-1] if shapes else None))
    shapes.append(teeth.co)
    teeth.grow(w, shapes, list(np.linspace(*GROW, len(TEETH))), AFTER, dur=.026)
    tip = u.new("point")
    point = k.Rock(tip)
    parts = [np.c_[point.co[:, :2], k.f.cap(point.co[:, 2], L)] for L in (.05, 1.6, 3.2)]
    parts[0][:, 2] -= .3
    point.grow(w, [*parts, point.co], [.40, .44, .48], AFTER, dur=.030)
    # the old crag goes into it, sector by sector
    w.pic_now = OLD
    crag = k.Rock(u.old("crag-1"))
    far = k.outline([*named(u.b, "crag"), *fresh, *tip])(crag.co)
    d = (crag.co - HOME)[:, :2]
    r = np.maximum(np.hypot(*d.T), 1e-6)
    into = crag.co.copy()
    into[:, :2] = HOME[:2] + d * (np.minimum(r, .90 * far) / r)[:, None]
    turn = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    which = np.abs((turn[:, None] - SECTORS + 180) % 360 - 180).argmin(1)
    shapes, hours = [crag.co], np.linspace(*TAKEN, len(SECTORS))
    for n in range(len(SECTORS)):
        shapes.append(np.where((which == n)[:, None], into, shapes[-1]))
    end = hours[np.maximum.reduceat(which[crag.loop], crag.first)] + .034
    crag.grow(w, shapes, list(hours), end, begin=BEFORE, dur=.032)
    # boulders: three of the four roll to their new places, one is broken up
    pairs = (("block", "block", .600), ("block.002", "block.002", .635), ("block.003", "block.001", .665))
    for a, b, t in pairs:
        u.reshape(u.old(a)[0], u.new(b)[0], t, .040)
    w.pic_now = OLD
    p = u.old("block.001")[0]
    c = middle(p)
    small = (HOME + (0, 0, .4) - c) * (.45, .45, 1) + (c - p["co"]) * .5
    w.piece(p, BEFORE, .520, small, dur=.040)
    inward = lambda p: .35 * (HOME - middle(p)) * (1, 1, 0) / np.linalg.norm((HOME - middle(p))[:2])  # noqa: E731
    u.keep(.55)
    u.change("root", (.090, .160), (.660, .735), inward)
    u.change("chip", (.420, .620), (.640, .740))
    return u.close()


def men_two(w):
    import smiths as s
    look = s.look
    home = lambda i: (-7.9 + 2.1 * i, -9.3)  # noqa: E731
    up = lambda q: [(q * 5.2, -3.4), (q * 5.2, -1.0, 4.47)]  # noqa: E731
    return [
        (home(0), 0, [(.004, s.TO_WHEEL, (-10.26, .91, .17), 270, "Wheel"), (.740, s.TO_WHEEL[::-1], home(0), 0, "Idle")]),
        (home(1), 0, [(.012, [], *look((-5.6, -3.4), (-4.8, -1.5)), "Attack"), (.105, up(-1), *look((-5.3, .5, 4.47), (0, .5)), "Attack"),
                      (.520, up(-1)[::-1], *look((-4.6, -2.4), (-2.6, .4)), "Attack"), (.715, up(-1), *look((-5.3, .5, 4.47), (0, .5)), "Attack"), (.770, up(-1)[::-1], home(1), 0, "Idle")]),
        (home(2), 0, [(.018, [], *look((-2.9, -4.4), (-1.6, -1.2)), "Attack"), (.560, [], *look((-3.6, -3.6), (-2.6, -.8)), "Attack"), (.780, [], home(2), 0, "Idle")]),
        (home(3), 0, [(.022, [], *look((-.5, -4.7), (-.4, -1.8)), "Attack"), (.340, [], *look((-.1, -9.9), (.2, -8.2)), "Attack"), (.560, [(2.6, -5.6)], *look((.2, -4.9), (-.1, -2.3)), "Attack"), (.800, [], home(3), 0, "Idle")]),
        (home(4), 0, [(.012, [], *look((5.4, -3.4), (4.8, -1.5)), "Attack"), (.110, up(1), *look((5.3, .5, 4.47), (0, .5)), "Attack"),
                      (.530, up(1)[::-1], *look((4.3, -2.2), (2.6, .2)), "Attack"), (.715, up(1), *look((5.3, .5, 4.47), (0, .5)), "Attack"), (.770, up(1)[::-1], home(4), 0, "Idle")]),
        (home(5), 0, [(.018, [], *look((5.6, -5.2), (5.6, -7.0)), "Attack"), (.240, [], *look((2.6, -4.6), (1.7, -1.6)), "Attack"), (.720, [], home(5), 0, "Idle")]),
        (home(6), 0, [(.024, [], *look((10.2, -6.4), (10.2, -4.0)), "Attack"), (.660, [], home(6), 0, "Idle")]),
    ]


# ---------------------------------------------------------------- level 3
PULL, HIGH = 53, 1.5               # turn of the jib where it takes its load; how much taller the mast is
ON_HOOD = (3.2, 6.1), (2.0, 9.75)  # y and height of the slabs on the hood
SLABS = ((.155, .075, .025), (.355, .075, .025))
TRAY = .035, .035, .012, .036, .035, .030                          # up, swing, down, stay, back, down
TRAYS = .606, .812
HOOD, LEDGE = (.110, .165, .230, .290, .350, .405), (.170, .235, .300)
RING_2 = (.390, .42, .442), (.446, .72, .500), (.504, 1.0, .560)
COVERED = .575                     # what the hood and the ledge cover is not drawn from here on
RIM, LAY = 7.05, 27                # height of the second ring; how a tray lies on it, in degrees


def three_hook():
    h = k.Hook([(0, PULL, 0), (1, PULL, 0)], side=1, high=HIGH)
    over = 9.65
    keys = [(0, PULL, k.Hook.LOAD - .3)]
    for (t, _, _), (y, z) in zip(SLABS, ON_HOOD):
        keys += k.round_trip(t, (PULL, .05), (h.aim(y), z), .035, .040, .025, .012, .040, .020, 10.2)
    for t in TRAYS:
        keys += k.round_trip(t, (PULL, 1.55), (h.aim(-2.6), RIM + 1.55), *TRAY, over)
    h.keys = [*keys, (1, PULL, k.Hook.LOAD - .3)]
    assert all(b[0] - a[0] > 1e-6 for a, b in zip(h.keys, h.keys[1:])), "a load is taken before the last one is set down"
    h.first, h.last = 0, 1
    return h


def tray(u, t, box, eggs, foot, name, slack):
    """A tray with these eggs is set up at `foot`, pulled under the hook, lifted onto the ring and emptied there."""
    w, h, T = u.w, u.h, u.T
    top, away = h.aim(-2.6), h.place(PULL)
    pick, land = t - TRAY[0] - TRAY[1], t + .006 + TRAY[2]
    lift, t0 = land + TRAY[3], pick - .060 - slack
    lying = [k.moved(p, foot + ((n - (len(eggs) - 1) / 2) * 1.08, 0, .22)) for n, p in enumerate(eggs)]
    round_ = k.turn(UP, math.radians(LAY + PULL - top))
    some = [*box, *lying]
    w.pic_now = SITE
    for n, p in enumerate(box):
        w.piece(p, t0 - .058 + .001 * n, t0, (0, 0, .5), leaves=False)
    w.pic_now = NEW
    for n, p in enumerate(lying):
        w.piece(p, t0 - .042 + .010 * n, t0, (0, 0, .5), leaves=False)
    way = [(t0, foot, np.eye(3)), (t0 + .030, foot + (away - foot) * (.55, .45, 1), k.between(np.eye(3), round_, .5)), (pick - .004, away, round_)]
    w.ways[name] = k.push(w, box, way, pick - .003, foot, pic=SITE)
    k.push(w, lying, way, pick - .003, foot, pic=NEW)
    put = lambda p: h.unhung((p["co"] - foot) @ round_.T + away, PULL, 1.55)  # noqa: E731
    drawn = lambda p: {**p, "co": put(p), "no": k.r.turned(p["no"] @ round_.T, -PULL)}  # noqa: E731
    k.on_hook(w, [drawn(p) for p in box], pick - .003, lift + .002, (0, 0, .5), leaves=True)
    a, b = land + .002, lift - .001
    spin = k.turn(UP, math.radians(top - PULL)) @ round_
    for n, (p, q) in enumerate(zip(lying, eggs)):
        leave, there = a + (b - a) * n / len(eggs), a + (b - a) * (n + 1) / len(eggs)
        k.on_hook(w, [drawn(p)], pick - .003, leave, pic=NEW)
        start, c = middle({"co": h.hung(put(p), top, RIM + 1.55)}), middle(q)
        keys = [(leave, start, spin), (leave + .3 * (there - leave), (*start[:2], 8.15), k.between(spin, np.eye(3), .3)),
                (leave + .72 * (there - leave), (*c[:2], 8.15), k.between(spin, np.eye(3), .8)), (there, c, np.eye(3))]
        k.push(w, [q], keys, there + .0003, c, far=2.4, pic=NEW)
        w.pic_now = NEW
        w.piece(q, there + .0003, AFTER, (0, 0, 0), use=q["seen"])
    eye = np.array((*k.r.Crane.HOOK[:2], k.Hook.LOAD + 1.27))
    k.on_hook(w, [T.line(eye, h.unhung(np.array(q) @ round_.T + away, PULL, 1.55)) for q in ((-1.5, -.6, .5), (1.5, -.6, .5), (1.5, .6, .5), (-1.5, .6, .5))], pick - .006, lift + .002)


def three(folder):
    u = Upgrade(folder, 3, three_hook(), 38)
    w, h, T = u.w, u.h, u.T
    (slab, cords), _ = k.crane(w, u.S, .010, .946, mirror=True, extra=HIGH)
    u.stock((.008, .065), (.330, .412), mirror=True)
    for load, (y, _) in zip(SLABS, ON_HOOD):
        u.slab([load], slab, cords, PULL, h.aim(y))
    # the hood, from inside the crag; a scaffold round its back
    w.pic_now = NEW
    hood = k.Rock(u.new("hood"))
    root = np.array((.2, 1.9, 4.4))
    shapes = [root + (hood.co - root) * (.22, .22, .10)]
    for L in (4.6, 5.9, 7.2, 8.5, 9.7):
        shapes.append(np.c_[hood.co[:, :2], k.f.cap(hood.co[:, 2], L)])
    hood.grow(w, [*shapes, hood.co], HOOD, AFTER, begin=HOOD[0] - .01, dur=.034)
    w.pic_now = SITE
    mid = (-.37, .6)
    sets = T.ring(mid, lambda z: 3.95, 4.9, (118, 142, 166, 190, 214, 238), (3.4, 6.0, 8.4), top=.95)
    at = lambda deg, r, z: np.array((mid[0] + math.sin(math.radians(deg)) * r, mid[1] - math.cos(math.radians(deg)) * r, z))  # noqa: E731
    sets.append(T.ladder(at(246, 5.9, 0), at(238, 4.7, 4.3), at(328, 1, 0) - at(0, 0, 0)))
    for n, some in enumerate(sets):
        a, off = (.040, .130, .215, .300, .110)[n], (.610, .580, .550, .520, .600)[n]
        sequence(w, some, a, a + .055, off, off + .060, path=(0, 0, .6), dur=.014)
        w.pic_now = SITE
    # the ledge, on raking props; a small scaffold in front of it
    ledge = k.Rock(u.new("ledge"))
    root = np.array((.9, .3, 4.7))
    w.pic_now = NEW
    ledge.grow(w, [root + (ledge.co - root) * s for s in (.20, .50, .80, 1.0)], LEDGE, AFTER, begin=LEDGE[0] - .01, dur=.045)
    w.pic_now = SITE
    under = lambda x, y: float(ledge.co[np.hypot(*(ledge.co[:, :2] - (x, y)).T) < .45][:, 2].min())  # noqa: E731
    props = [T.pole((x0, y0, 0), (x, y, under(x, y) + .15), .10) for x0, y0, x, y in ((4.0, -2.0, 3.1, -.9), (3.4, -2.9, 2.5, -1.4), (1.3, -3.2, 1.6, -1.3))]
    sequence(w, props, .345, .365, .900, .925, path=(0, -1.2, 0), dur=.020)
    w.pic_now = SITE
    xs, ys, z = (-.1, 1.3), (-4.75, -3.65), 5.2
    stand = [T.pole((x, y, 0), (x, y, z + .95), .08) for x in xs for y in ys]
    stand += [T.pole((xs[0], y, .4), (xs[1], y, 2.6), .05, True) for y in ys] + [T.pole((xs[1], y, 2.6), (xs[0], y, 4.9), .05, True) for y in ys]
    stand += [T.pole((x, ys[0] - .15, z - .1), (x, ys[1] + .3, z - .1), .06) for x in xs]
    stand += [T.pole((x, ys[0], z + .85), (x, ys[1], z + .85), .04, True) for x in xs]
    stand += [T.plank((xs[0] - .15, y, z), (xs[1] + .15, y, z), .25) for y in np.arange(ys[0] + .02, ys[1] + .25, .265)]
    stand += T.ladder((-1.75, -4.2, 0), (-.05, -4.2, 6.0), (0, 1, 0))
    sequence(w, stand, .290, .370, .880, .945, path=(0, 0, .6), dur=.014)
    # the second nest
    w.pic_now = NEW
    k.wind(w, u.new("nest-2")[0], RING_2, start=.10)
    bottom = u.new("nest-2-bottom")[0]
    w.piece(bottom, .320, AFTER, (middle(bottom) - bottom["co"]) * (.9, .9, 0) - (0, 0, .25), use=bottom["seen"], dur=.035)
    pad = named(u.S[2], "cushion")[0]                          # straw on the ledge, trodden down when the ring closes
    c, m = middle(pad) * (1, 1, 0) + (0, 0, pad["co"][:, 2].min()), middle(bottom) * (1, 1, 0) + (0, 0, bottom["co"][:, 2].max() - .10)
    heap = {**pad, "co": m + (pad["co"] - c) * (.80, .80, .62)}
    flat = {**pad, "co": m + (pad["co"] - c) * (.80, .80, .22)}
    w.pic_now = SITE
    w.piece(heap, .345, RING_2[2][0], (m - heap["co"]) * .96, dur=.030, leaves=False)
    w.piece(flat, RING_2[2][0], RING_2[2][1 + 1], heap["co"] - flat["co"], dur=.030, leaves=False)
    w.pic_now = NEW
    eggs = [u.new(f"nest-2-egg-{i}")[0] for i in range(1, 6)]
    boxes = [[k.mirrored(p) for p in u.S[2] if p["group"] == "stock" and not p["name"].startswith("nest-egg") and -8.6 < middle(p)[1] < -6.6 and middle(p)[0] < 3.4 and (middle(p)[0] > -.7) == bool(right)] for right in (0, 1)]
    assert [len(b) for b in boxes] == [10, 10]
    tray(u, TRAYS[0], boxes[0], [eggs[4], eggs[2], eggs[1]], np.array((2.6, -7.6, 0)), "tray-0", 0)
    tray(u, TRAYS[1], boxes[1], [eggs[3], eggs[0]], np.array((-1.6, -7.6, 0)), "tray-1", .02)
    sheaves = [k.mirrored(p) for p in u.S[1] if p["name"].startswith("sheaf")]
    w.pic_now = SITE
    for n, p in enumerate(sheaves):
        k.seen(w, p, .200 + .006 * n, .555 - .009 * (n // 2 * 2), (0, 0, .4), dur=.012)
    u.keep(COVERED)
    u.hidden(("crag", "teeth", "point"), COVERED)
    inward = lambda p: .35 * (HOME - middle(p)) * (1, 1, 0) / np.linalg.norm((HOME - middle(p))[:2])  # noqa: E731
    u.change("root", (.080, .160), (.700, .720), inward)
    u.change("chip", (.420, .560), (.600, .700))
    return u.close()


def men_three(w):
    import smiths as s
    look = s.look
    home = lambda i: (7.9 - 2.1 * i, -9.3)  # noqa: E731
    wheel = [(-x, *q) for x, *q in s.TO_WHEEL]
    at = lambda deg, r, *z: (-.37 + math.sin(math.radians(deg)) * r, .6 - math.cos(math.radians(deg)) * r, *z)  # noqa: E731
    behind = [(-6.6, -5.0), (-6.8, 2.6), at(246, 5.9), at(236, 4.5, 3.42)]
    stand = [(-2.0, -5.4), (-1.75, -4.2), (.2, -4.2, 5.23)]
    return [
        (home(0), 0, [(.004, wheel, (10.26, .91, .17), 90, "Wheel"), (.944, wheel[::-1], home(0), 0, "Idle")]),
        (home(1), 0, [(.012, [], *look((4.2, -4.4), (3.0, -1.0)), "Attack"), (.340, [], *look((4.4, -3.0), (3.0, -1.0)), "Attack"), (.440, [], (6.4, -6.6), 0, "Idle"),
                      s.pushing(w.ways["tray-0"]), (.560, [], home(1), 0, "Idle")]),
        (home(2), 0, [(.016, [], *look((2.6, -4.7), (1.8, -1.4)), "Attack"), (.300, [], *look((2.6, -4.7), (1.8, -1.4)), "Attack"), (.580, [], *look((-4.3, -7.8), (-2.0, -7.6)), "Idle"),
                      s.pushing(w.ways["tray-1"], behind=2.3), (.760, [], home(2), 0, "Idle")]),
        (home(3), 0, [(.020, [], *look((.2, -5.0), (.2, -2.0)), "Attack"), (.375, stand, *look((.9, -4.1, 5.23), (2.6, -1.4)), "Attack"), (.866, stand[::-1], home(3), 0, "Idle")]),
        (home(4), 0, [(.024, [], *look((-5.6, -5.2), (-5.6, -7.0)), "Attack"), (.390, [], (-6.4, -1.9), 90, ("Jog", (-1.9, -5.0))), (.565, [], home(4), 0, "Idle")]),
        (home(5), 0, [(.010, [(-6.6, -5.0)], *look((-6.0, 1.6), (-4.4, 2.6)), "Attack"), (.180, [at(246, 5.9), at(236, 4.5, 3.42)], *look(at(222, 4.45, 3.42), (0, 1.8)), "Attack"),
                      (.500, behind[::-1], home(5), 0, "Idle")]),
        (home(6), 0, [(.024, [], *look((-10.2, -6.4), (-10.2, -4.0)), "Attack"), (.395, [], home(6), 0, "Idle")]),
    ]


def everything(folder, level):
    return {2: two, 3: three}[level](folder)


def men(w, level):
    return {2: men_two, 3: men_three}[level](w)
