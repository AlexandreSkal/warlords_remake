"""The Dwarf College going up (T498): every piece of the work and its hours. Plain numpy, on ../brewery/going_up.py.

One number, progress p, 0 (empty ground) to 1 (finished), gives the place of every piece, so the work stops at any moment
or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: there the approved stages stand, piece by piece. Layers of
clay (`Wall`) as in the Brewery, `Way` (hops of what is moved by hand) as in the Foundry. New here:

- the building is taller than the crane of the approved stages. After stage 2 its mast grows and its jib runs out
  (`RAISE`, `LONGER`), until it reaches over the axis of the tower. The crane follows a table (`ROWS`);
- the four small domes are put into one another on a sled, go up in one load, and are carried round the top deck to their
  turrets (`SMALL`). The great dome is hauled round the front on its sled and lowered whole on the shaft (`GREAT`);
- two decks more round the shaft, between the turrets (`decks`); the collar of ribs is fitted from what is left of the first.

    works = everything("places.pickle")     from `make_light.py ... places`, then mark_seen.py
    co = works.at(p)                        the corners at that progress; what is away lies deep under the ground
"""
import importlib.util
import math
import pickle
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("brewery_going_up", Path(__file__).resolve().parent.parent / "brewery/going_up.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
f, r = b.f, b.r
FIELDS, KINDS, UP, AFTER, smooth = f.FIELDS, f.KINDS, f.UP, f.AFTER, f.smooth
chart, middle, sequence, Way, turn = f.chart, f.middle, f.sequence, f.Way, f.turn
Wall, pieces_of, one, quiet = b.Wall, b.pieces_of, b.one, b.quiet
r.TEAM = ("arch",)

STAGES = {1: .30, 2: .56}
HOME = np.zeros(3)
DOOR = 47                                        # degrees from the front
SPLIT, TOP = 5.6, 12.46                          # the two sheets of the wall meet; its upper end
RING, SMALL_R = 2.42, .67                        # turrets: from the axis, radius
POST, SIDE = 3.95, 3.95 / math.sqrt(2)           # scaffold: its posts on the axes; its sides look at the corners
LOW, MID, HIGH = 6.05, 8.25, 10.60               # decks: that of stage 2, and the two that come after it
ONE, TWO = .290, .458                            # the approved walls take over
WALLED = .752                                    # so does the finished one


def polar(deg, far, z=0.0):
    return np.array((math.sin(math.radians(deg)) * far, -math.cos(math.radians(deg)) * far, z))


def side(deg):
    """Point of a side of the scaffold, as in stages.py: u along it, d out from the axis."""
    a = math.radians(deg)
    right, out = np.array((math.cos(a), math.sin(a), 0)), np.array((math.sin(a), -math.cos(a), 0))
    return lambda u, d, z=0.0: right * u + out * d + UP * z


def radius(z):
    """Outer line of the wall, as in character.py."""
    return np.interp(z, (0, 1, 2.3, 3.6, 4.8, 5.7), (2.2, 2.12, 1.98, 1.82, 1.62, 1.45))


# ---------------------------------------------------------------- the crane: that of the Tower in a mirror, 1.35 times as large
CYCLE, AT = .13, .625                            # share of the work for one load of the stages; when in it the tub is set down
FIRST = STAGES[1] - (1 + AT) * CYCLE
r.Crane.BASE, r.Crane.HEAD = np.array((-5.6, 1.9, 0)), 10.395
r.Crane.WHEEL, r.Crane.SPIN = np.array((-9.0425, 1.9, 2.052)), -math.pi / 2 / 5.805
r.Crane.LOAD = 2.7675
ALONG = np.array((1, -.22, 0)) / math.hypot(1, .22)
REACH = 5.1435
r.Crane.HOOK = r.Crane.BASE + ALONG * REACH
LONG = math.hypot(5.6, 1.9)                      # so far it is to the axis of the tower
LONGER = ALONG * (LONG - REACH)
RAISE, GROW = 4.4, (.609, .016, .932, .012)      # the mast grows and shrinks again: hour and time of both
KNOT = 1.335                                     # the knot of the slings over the bottom of the tub
HANG = 2.00                                      # the bottom of a dome under the knot
towards = lambda deg: math.radians(deg) - math.atan2(ALONG[1], ALONG[0])  # noqa: E731  turn of the jib, degrees from +x
PICK, PICK_CLAY, PICK_SMALL, PICK_GREAT = (towards(a) for a in (-97, -103, -80, -88))
AIM_SMALL, AIM_GREAT = towards(5), towards(math.degrees(math.atan2(-1.9, 5.6)))
lift_of = lambda bottom: bottom + HANG - KNOT    # noqa: E731  height of the crane when the bottom of a dome is there
SLED = .25                                       # height of a dome on its sled
LANDING = HIGH + .06
at_reach = lambda a: r.Crane.BASE + r.turned((ALONG * LONG)[None], math.degrees(a))[0]  # noqa: E731
SPOT_SMALL, SPOT_GREAT = at_reach(PICK_SMALL), at_reach(PICK_GREAT)
LAND_SMALL = at_reach(AIM_SMALL)


UP_SMALL, SET_SMALL, UP_GREAT, SET_GREAT = .723, .777, .822, .881


def rows():
    """(progress, turn, height)"""
    out = []

    def load(t0, long, a, aim, low, over, put, parts=(.01, .25, .44, .60, .65, .70, .86, 1), next_=None, end=0.0):
        for c, turn_, high in zip(parts, (a, a, aim, aim, aim, aim, a if next_ is None else next_, a if next_ is None else next_), (low, over, over, put, put, over, over, end)):
            out.append((t0 + long * c, turn_, high))
    for k, (over, put) in enumerate(((2.7, 1.8), (3.9, r.Crane.LOAD), (8.2, 7.3), (9.4, 8.5725))):
        load(FIRST + k * CYCLE, CYCLE, PICK, 0, 0, over, put)
    out.append((GROW[0] + GROW[1], PICK_CLAY, 0))
    out += [(.627, PICK_CLAY, 0), (.648, PICK_CLAY, 12.2), (.6665, 0, 12.2), (.670, 0, 11.1), (.672, 0, 11.1), (.6755, 0, 12.2), (.695, PICK_CLAY, 11.5), (.716, PICK_CLAY, 0)]
    low = lift_of(SLED)
    out += [(.7205, PICK_SMALL, low), (UP_SMALL, PICK_SMALL, low), (.746, PICK_SMALL, 13.7), (.767, AIM_SMALL, 13.7), (SET_SMALL, AIM_SMALL, lift_of(LANDING)), (.779, AIM_SMALL, lift_of(LANDING)),
            (.786, AIM_SMALL, 13.4), (.804, PICK_GREAT, 9.0), (.8195, PICK_GREAT, low), (UP_GREAT, PICK_GREAT, low), (.846, PICK_GREAT, 14.1), (.867, AIM_GREAT, 14.1), (SET_GREAT, AIM_GREAT, lift_of(12.56)),
            (.884, AIM_GREAT, lift_of(12.56)), (.891, AIM_GREAT, 13.8), (.911, PICK_GREAT, 9.0), (.930, PICK_GREAT, 2.0)]
    return out


ROWS = rows()
CLAY_OUT = .7165                     # the tub leaves the hook
CLOSED = SET_GREAT                               # nobody sees the inside any more


class Crane(r.Crane):
    def __init__(self):
        self.t, self.a, self.h = np.array(ROWS).T
        assert (np.diff(self.t) > 0).all()
        self.first, self.last, self.grow, self.raised, self.long, self.along = float(self.t[0]), float(self.t[-1]), GROW, RAISE, LONG / REACH, ALONG

    def at(self, p):
        """Turn of the jib, height of the load, turn of the wheel, how far the mast has grown."""
        q = min(max(p, self.first), self.last)
        k = int(np.clip(np.searchsorted(self.t, q, "right") - 1, 0, len(self.t) - 2))
        s = float(smooth((q - self.t[k]) / (self.t[k + 1] - self.t[k])))
        a, h = (float(v[k] + (v[k + 1] - v[k]) * s) for v in (self.a, self.h))
        t0, d0, t1, d1 = GROW
        return a, h, self.SPIN * (h - self.LOAD), RAISE * float(smooth((p - t0) / d0) - smooth((p - t1) / d1))


CRANE = Crane()
moves = CRANE.moves


def Works():
    return r.Works(Crane())


def hung(p, a, lift):
    """A piece as the crane carries it, given as it stands when the jib is turned by a and the load is that high."""
    deg = -math.degrees(a)
    return {**p, "co": r.turned(p["co"] - r.Crane.BASE, deg) + r.Crane.BASE - UP * (lift - r.Crane.LOAD), "no": r.turned(p["no"], deg)}


def crane(w, S, T):
    c = [p for p in S[1] if p["part"] == "crane"]
    assert len(c) == 125
    a, off, (grow, long, back, _) = .022, .946, GROW
    wheel, jib, load = (KINDS[k] for k in ("wheel", "jib", "load"))
    w.pic_now = r.SITE
    stretch = lambda v: v + np.maximum((v - r.Crane.BASE) @ ALONG, 0)[:, None] * ALONG * (LONG / REACH - 1)  # noqa: E731
    push = lambda v: v + LONGER  # noqa: E731

    def longer(p, t, end, change, kind, path=(0, 0, 0), leaves=False, **k):
        """There until the jib runs out, then with it."""
        new = {**p, "co": change(p["co"])}
        many = np.ndim(kind) > 0
        w.piece(p, t, grow, path, kind=kind, leaves=False, **k)
        w.piece(new, grow, end, p["co"] - new["co"], kind=kind if not many else kind, dur=long, leaves=leaves)
    for i in (4, 5, 0, 1, 2, 3, 17, 18, 19, 20):
        w.piece(c[i], a + .0012 * i, off + .020 - .0008 * i, (0, 0, .6))
    w.piece(c[6], a + .008, off + .010, (0, 0, .8), dur=.010)
    w.piece(c[6], grow - .002, off - .001, (0, 0, 0), lambda v: (v - r.Crane.BASE) * (.68, .68, 1) + r.Crane.BASE, kind=jib, leaves=False)
    for n, i in enumerate((21, 22, 23, 24, 25, 26, 27, 28, 9, 10, 7, 8, 11, 12, 13, 14, 15, 16)):
        t, e = a + .034 + .0012 * n, off + .006 - .0004 * n
        if i in (7, 8, 9, 10, 11, 12, 13):
            longer(c[i], t, e, push if i > 10 else stretch, jib, (0, 0, .6))
        else:
            w.piece(c[i], t, e, (0, 0, .6), kind=jib)
    for n, i in enumerate(range(29, 97)):
        w.piece(c[i], a + .018 + .022 * n / 68, off + .008 + .010 * (1 - n / 68), (0, 0, .5), kind=wheel)
    for i in range(97, 102):
        w.piece(c[i], a + .012, off + .021 if i in (98, 99) else off + .012, (0, 0, .5))
    n = len(c[102]["co"]) // 2
    w.piece(c[102], a + .056, back, (0, 0, 0), kind=np.repeat((0, jib), n), leaves=False)
    longer(c[103], a + .056, back, stretch, jib)
    longer(c[104], a + .057, back, push, np.repeat((jib, load), n))
    for n, i in enumerate(range(105, 125)):
        ropes = i > 121
        longer(c[i], a + .044 + .0006 * n if not ropes else a + .057, CLAY_OUT, push, load, (0, 0, .4) if not ropes else (0, 0, 0), **({} if ropes else {"dur": .006}))
    w.pic_now = r.NEW


def slings(w, T, at, wide, high, below, a, lift, t0, t1):
    """Four ropes over a dome and down to the foot of what hangs under it. at: middle of its foot; below: the lowest foot."""
    knot = at + UP * (HANG - (at[2] - below))
    line = [(wide * math.cos(t), high * math.sin(t)) for t in (1.25, .8, .35)] + [(wide, below - at[2])]
    for d in (45, 135, 225, 315):
        q = [knot, *(at + polar(d, x, z) for x, z in line)]
        for i, j in zip(q, q[1:]):
            w.piece(hung(T.string(i, j), a, lift), t0, t1, (0, 0, 0), kind=KINDS["load"], leaves=False)


# ---------------------------------------------------------------- the clay
class Raw(r.Raw):
    def __init__(self, data):
        self.top = next(p for p in data["stages"][1] if p["chart"] == "wall-1-top-0")["spot"].reshape(-1, 3, 2)
        self.sheet = data["sheets"]["wall-2-in-0"]

    def inside(self, along, z):  # the part over the windows, there and back
        x = along / 3.3 * 1.4
        return np.array((abs((x + 4.2) % 16.8 - 8.4) - 4.2, 5.0 + abs((z - 5.0 + 2.5) % 5.0 - 2.5), 1)) @ self.sheet


def under(z):
    """When the wall stands so far over this height that the camera no longer looks down to it."""
    t0, t1, _ = CLIMB
    return min(t0 + (t1 - t0) * (z + 2.3 - 7.7) / (TOP - 7.7), CLOSED) if z + 2.3 < TOP else CLOSED


def named(S, name):
    return [p for p in S if p["part"] == "wall" and str(p["chart"]).startswith(name)]


def band(S, name):
    return [next(p for p in S if p["chart"] == ("wall", name))]


def tops(sheets, m, G):
    a = Wall(sheets, m, HOME)
    return np.interp(G.angle, a.angle, a.co[:, -1, 2])


def clay(w, data):
    S, raw = data["stages"], Raw(data)
    G = Wall(band(S[3], "lower"), 11, HOME)
    holes, first = G.holes(), Wall(band(S[1], "lower"), 11, HOME)
    assert len(holes) == 6, len(holes)
    known = G.angle
    G = G.like(np.sort(np.r_[known, [a for a in first.angle if abs(known - a).min() > 1e-5]])).cut(holes)
    t1 = tops(band(S[1], "lower"), 11, G)
    door = max(holes, key=lambda h: np.ptp(np.r_[h[1], h[2]]))
    windows = [h for h in holes if h is not door]
    t1[(t1 < .2) & (G.angle > door[0][0]) & (G.angle < door[0][-1])] = 0
    c = r.Clay(w, raw, G, .50, None, lambda i: G.gap[i])
    c.raise_(np.zeros(G.n), t1, (.062, .284, 5), ONE, lambda i: ONE, ONE)
    sill = np.full(G.n, 3.58)
    for a, low, _ in windows:
        use = (G.angle >= a[0]) & (G.angle <= a[-1])
        sill[use] = np.interp(G.angle[use], a, low)
    G.set_gap([door], 9)
    c.raise_(t1, sill, (.318, .358, 4), TWO, lambda i: .366, TWO)
    G.set_gap(windows, 9)
    c.raise_(sill, np.full(G.n, SPLIT), (.358, .406, 5), TWO, lambda i: .414, TWO)
    H = Wall(band(S[3], "upper"), 7, HOME)
    t2 = tops(band(S[2], "upper"), 7, H)
    c = r.Clay(w, raw, H, .50)
    c.raise_(np.full(H.n, SPLIT), t2, (.406, .450, 5), TWO, lambda i: TWO, TWO)
    count = len(w.rows)
    c.raise_(t2, np.full(H.n, TOP), CLIMB, WALLED, lambda i: CLOSED, CLOSED)
    for q in w.rows[count:]:  # deep in the shaft nobody sees the inside
        if q["pic"][0] == r.SITE and abs(q["no"][:, 2]).max() < .5 and q["end"][0] == CLOSED:
            q["end"][:] = max(under(q["co"][:, 2].max()), q["start"][0] + .02)
    quiet(w, [*band(S[1], "lower"), *named(S[1], "wall-1-in")], ONE, TWO)
    quiet(w, [*named(S[1], "wall-1-top"), *named(S[1], "wall-1-step")], ONE, .334)
    quiet(w, band(S[2], "upper"), TWO, WALLED)
    for p in named(S[2], "wall-2-in"):  # the part over the windows
        high = np.array([p["co"][list(q), 2].min() for q in p["faces"]])
        w.piece(p, TWO, np.where(high > SPLIT, under(7.7), CLOSED), (0, 0, 0), leaves=False)
    quiet(w, named(S[2], "wall-2-top"), TWO, CLIMB[0] + .024)
    quiet(w, band(S[3], "lower"), TWO, AFTER)
    quiet(w, band(S[3], "upper"), WALLED, AFTER)
    for p in [p for p in S[2] if chart(p) == "reveal"]:  # the worn edges of the openings
        w.piece(p, .372 if "door" in str(p["chart"]) else .410, CLOSED if "door" not in str(p["chart"]) else .628, (middle(p) - p["co"]) * .2, dur=.014, leaves=False)
    floor = one(S[1], "floor", "floor")
    w.piece(floor, .046, CLOSED, floor["co"] * (-.98, -.98, 0), dur=.03, leaves=False)
    p = one(S[3], "door-sill", "brick")
    w.piece(p, .120, AFTER, r.rise(p) * .98, dur=.030)
    for i in range(7):  # the slabs lean on the wall once it is high enough
        p = one(S[3], f"slab-{i}", "slab")
        w.piece(p, .176 + .014 * i, AFTER, middle(p) * (.5, .5, 0) + (0, 0, .1), dur=.016)


CLIMB = (.575, .748, 8)                          # the shaft over stage 2


# ---------------------------------------------------------------- collar and turrets
def collar(w, S):
    ribs = [one(S[3], f"rib-{i}", "brick") for i in range(28)]
    for i, p in enumerate(ribs):  # from two sides at once
        k = i // 2 if i % 2 == 0 else 27 - i // 2
        w.piece(ribs[k], .610 + .0012 * i, AFTER, middle(ribs[k]) * (.35, .35, 0), dur=.009)
    for i in range(4):
        late = .0035 * (0, 2, 3, 1)[i]
        for k, p in enumerate(pieces_of(S[3], f"fan-{i}")):
            w.piece(p, .648 + late + .0020 * (2, 1, 3, 0, 4).index(k), AFTER, polar(90 * i, .5, .1), dur=.010)
        w.piece(one(S[3], f"strut-{i}", "rod"), .664 + late, AFTER, polar(90 * i, .5), dur=.010)
        # The turret: its cut end lies on the fan, then rings of clay.
        p = one(S[3], f"turret-{i}", f"turret-{i}")
        rows_ = np.array([min(v % 6 for v in q) for q in p["faces"]])
        t0 = .676 + late
        w.piece(p, t0, AFTER, polar(90 * i, .3), use=rows_ < 2, dur=.010)
        outer = {**p, "co": p["co"].reshape(-1, 6, 3)[:, 2:].reshape(-1, 3), "spot": p["spot"].reshape(-1, 6, 2)[:, 2:].reshape(-1, 2)}
        faces, no, at = [], [], 0
        for q, row in zip(p["faces"], rows_):
            if row >= 2:
                faces.append(tuple(v // 6 * 4 + v % 6 - 2 for v in q))
                no.append(p["no"][at:at + len(q)])
            at += len(q)
        G = Tube({**outer, "faces": faces, "no": np.concatenate(no)})
        done = .744 + late * .5
        r.Clay(w, w.raw, G, .10).raise_(G.z[:, 0], G.z[:, -1], (t0 + .006, done - .002, 2), done, lambda i, done=done: done + .006, done + .008)
        w.piece(p, done, AFTER, (0, 0, 0), use=rows_ >= 2)
        frame, slot = (one(S[3], f"turret-window-{i}", k) for k in ("frame", "slot"))
        w.piece(frame, done + .002, AFTER, polar(90 * i, .4))
        w.piece(slot, done + .004, AFTER, (0, 0, 0))
        for name, t in (("lip", .002), ("joint", .006)):
            w.piece(one(S[3], f"turret-lip-{i}", name), done + t, AFTER, (0, 0, .3), dur=.008)


class Tube(r.Round):
    def __init__(self, p):
        q = {**p, "faces": [(0, 4), *p["faces"][1:]]}  # it reads the number of rows there
        real = p["faces"]
        no = np.zeros((len(p["co"]), 3))
        np.add.at(no, np.concatenate([np.array(v) for v in real]), p["no"])
        no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
        self.co, self.uv, self.no = (np.asarray(v, float).reshape(-1, 4, v.shape[1]) for v in (q["co"], q["spot"], no))
        d = self.co[:, 0, :2] - self.co[:-1, 0, :2].mean(0)
        self.angle = np.unwrap(np.arctan2(d[:, 0], -d[:, 1]))
        self.angle[-1] = self.angle[0] + math.tau
        self.done()


# ---------------------------------------------------------------- windows, door, stars
def openings(w, S):
    stock1, stock2 = pieces_of(S[1], "stock"), pieces_of(S[2], "stock")
    lying = [p for p in stock1 if chart(p) == "frame"]
    assert len(lying) == 5
    for i, p in enumerate(lying):
        w.piece(p, .100 + .020 * i, .404 + .005 * i, (0, 0, .4))
        frame = one(S[3], f"large-window-{i}", "frame")
        w.piece(frame, .410 + .005 * i, AFTER, middle(frame) * (.25, .25, 0))
        w.piece(one(S[3], f"large-window-{i}", "slot"), CLOSED, AFTER, (0, 0, 0))
    lying = [p for p in stock2 if chart(p) == "frame"]
    assert len(lying) == 6
    order = sorted(range(6), key=lambda i: middle(one(S[3], f"shaft-window-{i}", "frame"))[2])
    for n, i in enumerate(order):
        t = .650 + .004 * n if n < 4 else .722 + .004 * (n - 4)
        w.piece(lying[i], .494 + .004 * i, t - .006, (0, 0, .4))
        frame, slot = (one(S[3], f"shaft-window-{i}", k) for k in ("frame", "slot"))
        w.piece(frame, t, AFTER, middle(frame) * (.4, .4, 0))
        w.piece(slot, t + .002, AFTER, (0, 0, 0))
    # The blue arch waits on the ground; from both feet to the last stone in the middle.
    out = polar(DOOR, 1)
    lying, arch = [p for p in stock2 if chart(p) == "arch"], pieces_of(S[3], "door-frame")
    assert len(lying) == len(arch) == 9
    for n, i in enumerate((0, 8, 1, 7, 2, 6, 3, 5, 4)):
        w.piece(lying[i], .474 + .004 * n, .590 + .0036 * n, (0, 0, .35))
        w.piece(arch[i], .596 + .0036 * n, AFTER, out * .5, dur=.010)
    leaves = one(S[3], "door", "leaves")
    w.piece(one(S[2], "stock", "leaves"), .486, .630, (0, 0, .5))
    w.piece(leaves, .634, AFTER, out * .9 + (0, 0, .2), dur=.016)
    for name, t in (("rose", 0), ("ball", .003)):
        w.piece(next(p for p in stock2 if chart(p) == name and p["mat"] == "knob"), .500 + t, .630 - t, (0, 0, .3))
        w.piece(one(S[3], "knob", name), .652 + t, AFTER, out * .4)
    lying = [p for p in stock2 if chart(p) == "star"]
    assert len(lying) == 6
    for i, p in enumerate(lying):
        w.piece(p, .512 + .004 * i, .658 + .0045 * i, (0, 0, .4))
        star = one(S[3], f"star-{i}", "star")
        w.piece(star, .664 + .0045 * i, AFTER, middle(star) * (.3, .3, 0), dur=.010)
    for i, p in enumerate(p for p in S[3] if p["part"].startswith("rail-")):
        w.piece(p, .950 + .003 * i, AFTER, (0, 0, .5), dur=.008)


# ---------------------------------------------------------------- iron domes
SMALL, GREAT, STACK = [], [], []                 # the ways, for the Smiths who push and carry
NEST = .31                                       # how much higher the next small dome is in the pile
SLED_SMALL = np.array((9.0, -3.55, 0))
flat_turn = lambda a: turn(UP, a)                # noqa: E731


def hauled(points, t0, t1, end_turn, z=SLED):
    """Hours by the length of the way; it turns on the last half."""
    far = np.cumsum([0, *(np.linalg.norm(q - p) for p, q in zip(points, points[1:]))]) / sum(np.linalg.norm(q - p) for p, q in zip(points, points[1:]))
    return [(t0 + (t1 - t0) * s, np.array(q, float) * (1, 1, 0) + UP * z, flat_turn(end_turn * smooth((s - .4) / .6))) for s, q in zip(far, points)]


def sled(w, T, way, half, long, t):
    """Two runners and a cross beam at each end, under a dome."""
    at = way.c[0] * (1, 1, 0)
    beams = [T.beam(at + (-long, y, .085), at + (long, y, .085), .16, .17) for y in (-half, half)] + [T.beam(at + (x, -half - .1, .21), at + (x, half + .1, .21), .16, .08) for x in (-half, half)]
    for i, p in enumerate(beams):
        w.piece(p, t + .002 * i, way.t[0], (0, 0, .3), leaves=False)
    low = Way([(t_, c * (1, 1, 0), R) for t_, c, R in zip(way.t, way.c, way.R)], 999, 999)
    low.carry(w, beams, at, way.t[-1], None)
    return beams, low


def staying(w, n):
    for q in w.rows[-n:]:
        q["leaves"][:] = False


def great(w, S, T):
    GREAT.clear()
    lying, done = one(S[2], "stock", "dome"), one(S[3], "great-dome", "dome")
    foot = lambda p: middle(p) * (1, 1, 0) + UP * p["co"][:, 2].min()  # noqa: E731
    here, goal = foot(lying), foot(done)
    assert abs(lying["co"] - here - (done["co"] - goal)).max() < .02
    count = len(w.rows)
    r.dome(w, lying, .462, .524, end=.688)
    staying(w, len(w.rows) - count)
    w.piece(lying, .688, .700, (0, 0, 0), leaves=False)
    points = [here, np.array((6.4, -3.4, 0)), np.array((3.2, -5.9, 0)), np.array((-1.6, -6.3, 0)), np.array((-4.3, -5.6, 0)), SPOT_GREAT]
    a = PICK_GREAT - AIM_GREAT                   # so that it comes to hang straight over its place
    keys = [(.690, here, np.eye(3)), *hauled(points, .700, .814, a)]
    way = Way(keys, far=1.5)
    w.rows.pop()
    GREAT.append(way)
    way.carry(w, [lying], here, UP_GREAT)
    on_sled, low = sled(w, T, Way(keys[1:], far=1.5), 1.0, 1.75, .676)
    R = flat_turn(a)
    beams = [{**p, "co": (p["co"] - here * (1, 1, 0)) @ R.T + SPOT_GREAT * (1, 1, 0), "no": p["no"] @ R.T} for p in on_sled]
    for i, p in enumerate(beams):
        w.piece(p, .814, UP_GREAT + .020 + .002 * i, (0, 0, .3), dur=.006)
        w.rows[-1]["path"][:] = 0
    ready = {**lying, "co": (lying["co"] - here) @ R.T + SPOT_GREAT * (1, 1, 0) + UP * SLED, "no": lying["no"] @ R.T}
    w.piece(hung(ready, PICK_GREAT, lift_of(SLED)), UP_GREAT, SET_GREAT, (0, 0, 0), kind=KINDS["load"], leaves=False)
    w.piece(done, SET_GREAT, AFTER, (0, 0, 0))
    slings(w, T, SPOT_GREAT * (1, 1, 0) + UP * SLED, 1.52, 1.68, SLED, PICK_GREAT, lift_of(SLED), UP_GREAT - .002, SET_GREAT + .005)


def rim_of(p, foot):
    return np.array([p["co"][list(v), 2].min() for v in p["faces"]]) - foot[2] < NEST + .08


def small(w, S, T):
    SMALL.clear(), STACK.clear()
    lying, done = [p for p in pieces_of(S[2], "stock", "ball") if p["mat"] == "iron"], [one(S[3], f"turret-dome-{i}", "ball") for i in range(4)]
    assert len(lying) == 4
    foot = lambda p: middle(p) * (1, 1, 0) + UP * p["co"][:, 2].min()  # noqa: E731
    I = np.eye(3)
    start = np.array((11.4, -3.6, 0))
    a_pick, a_land = 0.0, AIM_SMALL - PICK_SMALL
    way = Way(hauled([start, SLED_SMALL, np.array((5.4, -4.55, 0)), np.array((1.0, -5.3, 0)), np.array((-2.4, -5.2, 0)), SPOT_SMALL], .648, .7185, a_pick), far=1.5)
    SMALL.append(way)
    # The nearest one goes on the sled first, the others over it.
    for n, i in enumerate((0, 1, 2, 3)):
        p, here = lying[i], foot(lying[i])
        level = UP * (SLED + NEST * n)
        t0, t1 = .578 + .012 * n, .592 + .012 * n
        up_ = max(here[2], level[2]) + .5
        w.piece(p, .500 + .008 * i, t0, (0, 0, .5), leaves=False)
        hop = Way([(t0, here, I), (t0 + .003, here * (1, 1, 0) + UP * up_, I), (t1 - .003, start + UP * up_, I), (t1, start + level, I)], far=1.5)
        STACK.append(hop)
        hop.carry(w, [p], here, way.t[0])
        rim = rim_of(p, here) if n < 3 else None  # the rest is under the next one
        w.rows[-1]["end"][:] = np.where(rim, way.t[0], t1 + .012) if n < 3 else way.t[0]
        q = {**p, "co": p["co"] - here + start + level}
        for k, (c, t) in enumerate(zip(way.c, way.t)):
            if k:
                w.piece(q, way.t[k - 1], way.t[k] if k + 1 < len(way.t) else UP_SMALL, way.c[k - 1] - c, lambda v, c=c: v - way.c[0] + c, use=rim, dur=(way.t[k] - way.t[k - 1]) * .97, leaves=False)
        ready = {**p, "co": p["co"] - here + SPOT_SMALL * (1, 1, 0) + level}
        w.piece(hung(ready, PICK_SMALL, lift_of(SLED)), UP_SMALL, SET_SMALL, (0, 0, 0), use=rim, kind=KINDS["load"], leaves=False)
        # On the top deck they go round to their turrets, the highest of the pile first, over the boards that lie on these.
        goal_of = (2, 1, 3, 0)[n]
        goal, R = foot(done[goal_of]), flat_turn(a_land)
        pile = LAND_SMALL * (1, 1, 0) + UP * (LANDING + NEST * n)
        high = LANDING + .30
        t2, t3 = CARRY[goal_of]
        via = {0: (158, 135, 90, 45), 1: (155, 135), 3: (-160, -135), 2: ()}[goal_of]
        line = [pile * (1, 1, 0), *(polar(d, 2.38) for d in via), goal * (1, 1, 0)]
        lift = pile[2] + (.90 if n else .30)
        far = np.cumsum([0, *(np.linalg.norm(v - u) for u, v in zip(line, line[1:]))])
        share = far / far[-1] if far[-1] > .5 else np.linspace(0, 1, len(line))
        keys = [(t2, pile, R)] + [(t2 + .004 + (t3 - t2 - .009) * s, q + UP * (lift if k < 2 and len(line) > 2 or k == 0 else high), flat_turn(a_land * (1 - s))) for k, (s, q) in enumerate(zip(share, line))] + [(t3, goal, I)]
        go = Way(keys, far=1.2, angle=60)
        SMALL.append(go)
        final = done[goal_of]
        w.piece({**final, "co": (final["co"] - goal) @ R.T + pile, "no": final["no"] @ R.T}, SET_SMALL if n == 3 else np.where(rim_of(final, goal), SET_SMALL, CARRY[(2, 1, 3, 0)[n + 1]][0]), t2, (0, 0, 0), leaves=False)
        go.carry(w, [final], goal, AFTER, [final])
        staying(w, 1)
    beams, low = sled(w, T, way, .36, .80, .570)
    end = [{**p, "co": p["co"] - start + SPOT_SMALL * (1, 1, 0)} for p in beams]
    for p in end:
        w.piece(p, way.t[-1], UP_SMALL + .012, (0, 0, .3), dur=.006)
        w.rows[-1]["path"][:] = 0
    top = SPOT_SMALL * (1, 1, 0) + UP * (SLED + 3 * NEST)
    slings(w, T, top, .70, .89, SLED, PICK_SMALL, lift_of(SLED), UP_SMALL - .002, SET_SMALL + .004)


CARRY = {0: (.782, .812), 3: (.816, .834), 1: (.838, .856), 2: (.860, .872)}  # from the pile to its turret


# ---------------------------------------------------------------- the site: comes and goes
class Timber(r.Timber):
    def __init__(self, data):
        S = data["stages"][2]
        works = [p for p in S if p["part"] == "works"]
        find = lambda name, mat: next(p for p in works if chart(p) == name and p["mat"] == mat)  # noqa: E731
        self.pole_, self.rope, self.thin = works[0], find("lashing", "rope"), works[45]
        self.plank_, self.rung = find("bar", "cap"), find("pole", "cap")
        self.beam_ = next(p for p in S if p["part"] == "stock" and p["mat"] == "post")
        self.string_ = next(p for p in data["stages"][1] if p["part"] == "crane" and str(p["chart"]).startswith("('pole', 'rope', 4, 0"))

    def beam(self, a, b_, wide=.18, thick=.18, up=UP):
        return self.lay(self.beam_, a, b_, up, wide, thick)

    def string(self, a, b_, r_=.030):
        return self.lay(self.string_, a, b_, UP if abs((b_ - a)[2]) < .9 * np.linalg.norm(b_ - a) else (0, 1, 0), 2 * r_, 2 * r_)


def slide(co, dz):
    """Up along the leaning wall."""
    far = np.hypot(co[:, 0], co[:, 1])
    k = (far + radius(co[:, 2] + dz) - radius(co[:, 2])) / far
    return np.c_[co[:, :2] * k[:, None], co[:, 2] + dz]


def climb(w, pieces, stops, end, deg=0):
    """Copies of a pair of shutters, each coming from the place of the one before. stops: (hour, time, how much higher)."""
    old = None
    for j, (t, dur, dz) in enumerate(stops):
        last, new = j + 1 == len(stops), []
        for m, p in enumerate(pieces):
            co = r.turned(slide(p["co"], dz), deg)
            new.append(co)
            w.piece(p, t + (.008 * m / len(pieces) if j == 0 else 0), stops[j + 1][0] if not last else end + .006 * (1 - m / len(pieces)), (0, 0, .5) if old is None else old[m] - co, lambda _, co=co: co, dur=dur, leaves=False, turn=deg)
        old = new


def shutters(w, first, second, last):
    """The two of stage 1 climb with the wall; that of stage 2 goes on up the shaft."""
    for k, (pieces, lift) in enumerate(((first, 4.66), (second, 4.50))):
        n = 6
        stops = [(.246 + .010 * k, .010, 0.0)] + [(.322 + (.446 - .322) * (j - .8 + .4 * k) / n, .008, lift * j / n) for j in range(1, n + 1)]
        climb(w, pieces, stops, .444 + .006 * k)
    t0, t1, _ = CLIMB
    stops = [(.452, .010, 0.0)] + [(t0 + .004 + (t1 - t0) * (j - .75) / 6, .009, (TOP - .10 - 7.70) * j / 6) for j in range(1, 7)]
    climb(w, last, stops, .746)


def decks(w, T):
    """What is built after stage 2: longer posts, two decks between the turrets, a long ladder at the back."""
    posts = [T.pole(polar(a, POST + .17, 6.9), polar(a, POST + .13, 12.15), .078) for a in (0, 90, 180, 270)]
    ties = [T.lashing(polar(a, POST + .08, z)) for a in (0, 90, 180, 270) for z in (7.15, 7.7)]
    sequence(w, posts, .564, .572, .916, .922, path=(0, 0, .9))
    sequence(w, ties, .570, .574, .912, .916)
    for z, on, off in ((MID, (.572, .596), (.904, .916)), (HIGH, (.696, .720), (.890, .904))):
        some = []
        for deg in (-45, -135, 135, 45):
            p = side(deg)
            some.append(T.pole(p(-SIDE - .28, SIDE + .10, z - .16), p(SIDE + .28, SIDE + .10, z - .16), .058))
            some.append(T.lashing(polar(deg + 45, POST + .06, z - .16)))
            some += [T.pole(p(u, .98, z - .075), p(u, SIDE + .28, z - .075), .050, True) for u in (-.72, .72)]
            some += [T.plank(p(-.97, d, z), p(.97, d, z), .235) for d in (1.68, 1.94, 2.20, 2.46, 2.72)]
            if z == HIGH and abs(deg) == 45:
                some.append(T.pole(p(-SIDE - .28, SIDE + .16, z + 1.05), p(SIDE + .28, SIDE + .16, z + 1.05), .045, True))
        sequence(w, some, *on, *off)
    p = side(-135)
    sequence(w, T.ladder(p(0, 5.7, 0), p(0, SIDE + .30, 11.75), side(-135)(1, 0)), .566, .582, .922, .930)
    # Boards over the open turrets, for the small domes to pass; each goes before its dome is let down.
    for i in range(4):
        c, t = polar(90 * i, RING), polar(90 * i + 90, 1)
        out = polar(90 * i, 1)
        for k, d in enumerate((-.50, -.17, .17, .50)):
            w.piece(T.plank(c + out * d - t * .92 + UP * (HIGH + .012), c + out * d + t * .92 + UP * (HIGH + .012), .30), .756 + .002 * i + .0012 * k, CARRY[i][1] - .0068 + .0006 * k, (0, 0, .35), dur=.005 if CARRY[i][1] else 0)
    # Narrower first deck, clear of the collar.
    kept = []
    for deg in (-135, -45, 135):
        p = side(deg)
        kept.append(T.pole(p(-SIDE - .12, 2.02, LOW - .14), p(SIDE + .12, 2.02, LOW - .14), .050, True))
        kept += [T.pole(p(u, 1.92, LOW - .085), p(u, SIDE + .30, LOW - .085), .050, True) for u in (-1.2, .1, 1.3)]
    sequence(w, kept, .584, .594, .700, .712)


def site(w, data, T):
    S = data["stages"]
    one_, two = (pieces_of(S[s], "works") for s in (1, 2))
    assert len(one_) == 113 and len(two) == 170
    part = lambda some, *cuts: [some[a:b_] for a, b_ in zip((0, *cuts), (*cuts, len(some)))]  # noqa: E731
    posts, high, low, deck_a, deck_b, shut_a, shut_b, over, way_in = part(one_, 4, 16, 25, 31, 37, 71, 105, 107)
    sequence(w, posts, .100, .124, .340, .346, path=(0, 0, .8))
    quiet(w, high, 0, 0)
    sequence(w, high, .130, .160, .345, .3451)
    sequence(w, low, .168, .186, .392, .400)
    sequence(w, deck_a, .190, .204, .380, .390)
    sequence(w, deck_b, .204, .218, .382, .392)
    sequence(w, over, .270, .280, .312, .318)
    sequence(w, way_in, .150, .164, .312, .320)
    p4, rings, spokes, braces, d1, d2, d3, shut, ladder, centring = part(two, 4, 37, 45, 49, 57, 66, 75, 109, 133)
    assert sum(chart(p) == "fresh" for p in shut) == 1 and {p["mat"] for p in ladder[2:]} == {"cap"}
    sequence(w, p4, .328, .340, .938, .948, path=(0, 0, .9))
    lower = [p for k in (0, 9, 18, 27) for p in rings[k:k + 3]]
    quiet(w, lower, .3445, .3446)  # the same ledgers go on
    for i, p in enumerate(lower):
        w.piece(p, .345, .930 + .0008 * (12 - i), (0, 0, 0), leaves=False)
    ledgers = [p for k in (3, 12, 21, 30) for p in rings[k:k + 3]]
    rails = [p for k in (6, 15, 24) for p in rings[k:k + 3]]
    sequence(w, ledgers, .398, .412, .922, .932)
    sequence(w, rails, .486, .498, .594, .602)
    at_low, at_high = [p for p in spokes if middle(p)[2] < 5], [p for p in spokes if middle(p)[2] > 5]
    assert len(at_low) == len(at_high) == 4
    sequence(w, at_low, .386, .394, .926, .934)
    sequence(w, at_high, .410, .416, .598, .604)
    sequence(w, braces, .402, .410, .924, .932)
    for some, bearers, t in ((d2, 4, .416), (d1, 3, .424), (d3, 4, .432)):
        sequence(w, some, t, t + .010, .700, .712)
        for q in w.rows[-len(some):][:bearers + 2]:  # bearers and the two inner planks go before the collar is fitted
            q["end"][:] = .598
    sequence(w, ladder, .436, .450, .706, .716)
    shutters(w, shut_a, shut_b, shut)
    sequence(w, centring, .318, .344, .572, .588, path=(0, 0, .4))
    up = T.ladder(polar(DOOR, 4.3), polar(DOOR, 2.25, 4.0), polar(DOOR + 90, 1))
    sequence(w, up, .652, .658, .696, .702)
    decks(w, T)
    crane(w, S, T)
    stock(w, S)


def stock(w, S):
    a_, b_ = (pieces_of(S[s], "stock") for s in (1, 2))
    flat = lambda p: r.rise(p) * .97  # noqa: E731
    find = lambda some, name, mat: [p for p in some if chart(p) == name and p["mat"] == mat]  # noqa: E731
    for some, out in ((a_, .440), (b_, .704)):  # clay and the trough
        heap, tub = find(some, "heap", "shaft")
        boards = [p for p in find(some, "bar", "cap") if middle(p)[0] < -5 and p["co"][:, 0].max() < -5]
        assert len(boards) == 5
        t = .012 if some is a_ else .444
        w.piece(heap, t, out + .010, flat(heap), dur=.04 if some is a_ else .02)
        for i, p in enumerate([*boards, tub]):
            w.piece(p, t + .010 + .001 * i, out - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    x = lambda p: middle(p)[0]  # noqa: E731
    y = lambda p: middle(p)[1]  # noqa: E731
    ribs, bricks, beams, posts = find(a_, "bar", "rib"), find(a_, "brick", "tan"), find(a_, "bar", "rail"), find(a_, "bar", "post")
    boards = [p for p in find(a_, "bar", "cap") if x(p) > 0]
    assert [len(q) for q in (ribs, bricks, beams, posts, boards)] == [15, 20, 8, 10, 16]
    under = lambda some, lo, hi, y0=-99: [p for p in some if lo < x(p) < hi and y(p) > y0]  # noqa: E731
    for some, a, z, e0, e1 in ((under(posts, -4, -1), .014, .016, .468, .470), (ribs, .018, .040, .436, .466), (under(posts, -1, 5), .070, .072, .436, .438), (boards[:4], .074, .082, .430, .436),
                               ([p for p in posts if x(p) > 5 and y(p) < -5], .028, .030, .470, .472), (bricks, .032, .070, .400, .468), ([p for p in posts if x(p) > 5 and -5 < y(p) < 0], .016, .018, .398, .400), (beams, .020, .040, .330, .396),
                               ([p for p in posts if x(p) > 5 and y(p) > 0], .022, .024, .422, .424), (boards[4:], .026, .060, .322, .420)):
        assert some
        sequence(w, some, a, z, e0, e1, path=(0, 0, .4))
    ribs, posts = find(b_, "bar", "rib"), find(b_, "bar", "post")
    boards = [p for p in find(b_, "bar", "cap") if x(p) > 0]
    assert len(ribs) == 18 and len(boards) == 9, (len(ribs), len(boards))
    where = lambda x0, x1, y0, y1: [p for p in posts if x0 < x(p) < x1 and y0 < y(p) < y1]  # noqa: E731
    seen = 0
    for some, a, z, e0, e1 in ((where(-5, -1, -9, -4), .468, .472, .626, .630), (where(-.9, 3, -9, -4), .474, .484, .634, .646), (where(3, 6, -9, -4), .492, .494, .688, .690), (boards[:5], .496, .506, .682, .688),
                               (where(6, 10.5, -9, -5.5), .478, .480, .738, .740), (boards[5:], .482, .490, .732, .738), (where(7, 9.5, -5, -3), .468, .470, .637, .639), (ribs, .472, .500, .606, .636),
                               (where(6.5, 9, -2.5, .5), .452, .458, .680, .688), (where(9, 13, -2.5, .5), .486, .498, .626, .636)):
        assert some
        seen += len(some)
        sequence(w, some, a, z, e0, e1, path=(0, 0, .3) if e0 != .680 else (0, 0, -.4))
    assert seen == len(posts) + 27, (seen, len(posts))


def roofs(w, S):
    """The rim of pale clay on the shaft, laid round it, and the black joint."""
    for name, t in (("lip", .756), ("joint", .782)):
        p = one(S[3], "great-lip", name)
        which = b.f_eighth(p, HOME)
        for i in range(8):
            w.piece(p, t + .003 * i, AFTER, (0, 0, .4), use=which == i, dur=.007)


def everything(path):
    data = pickle.load(open(path, "rb"))
    w, T = Works(), Timber(data)
    S = data["stages"]
    w.raw = Raw(data)
    clay(w, data)
    collar(w, S)
    openings(w, S)
    small(w, S, T)
    great(w, S, T)
    roofs(w, S)
    site(w, data, T)
    w.rows = [q for q in w.rows if (q["end"] > q["start"]).any()]
    w.pieces = S[3]
    return w.close()


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", sorted(((int(tri[w.there(p)].sum()), round(p, 3)) for p in np.linspace(0, 1, 401)), reverse=True)[:8])
    print(" ".join(f"{p:.2f}:{int(tri[w.there(p)].sum())}" for p in np.linspace(0, 1, 51)))
