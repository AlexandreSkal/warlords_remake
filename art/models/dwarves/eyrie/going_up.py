"""The Dwarf Eyrie going up at level 1 (T456): every piece of the work and its hours. Plain numpy, on work.py.

One number, progress p, 0 (empty ground) to 1 (finished), gives the place of every piece, so the work stops at any moment
or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: there the approved stages stand, piece by piece.
The crag is piled up bed by bed while the crane brings slabs, and the four stones are stood up; then two high scaffolds and
the pad of straw; then the ring of the nest is wound round the pad in three layers, and the eggs come up in their trays.

    works = everything(<dir with places-1.pickle>)      from `make_light.py ... places`, then align_places.py
    co = works.at(p)                                    the corners at that progress; what is away lies deep under the ground
"""
import math

import numpy as np

import work as k
from work import AFTER, HOME, NEST, NEW, SITE, STAGES, UP, middle, named, seen, sequence

SECONDS = 52
CRANE = .018, .957                 # begins to go up, comes down
# (x, y, how wide, how high) of the beds of the crag, in the order in which they are laid
BEDS = ((-1.9, .3, 3.5, 1.0), (1.9, .5, 3.5, 1.1), (.2, 2.4, 3.6, 1.9), (-1.5, -.2, 3.5, 2.1), (1.8, .1, 3.4, 2.3), (0, .7, 6.5, 2.5), (-1.7, .6, 3.4, 3.3),
        (1.5, .9, 3.4, 3.5), (0, .7, 6.5, 3.8), (-.3, 1.4, 3.0, 4.7), (1.0, -.1, 2.9, 5.2))
ROCK = .040, .254
SETTLE = .016
RING = (.588, .42, .630), (.632, .72, .674), (.676, 1.0, .716)      # layers of the nest: from, how thick, to
TRAYS = .708, .857                 # when the two trays of eggs hang over the nest
TRAY = .024, .026, .008, .030, .022, .022  # their round: up, swing, down, stay, back, down
SLABS = .142, STAGES[1]            # when the slabs hang over the crag
RIM = 7.02                         # height of the ring, where a tray is put down
PULL = -53                         # turn of the jib where it takes its load


def hook():
    h = k.Hook([(0, PULL, 0), (1, PULL, 0)])
    top = h.aim(NEST[1])
    keys = [(0, PULL, k.Hook.LOAD - .3)]
    keys += k.round_trip(SLABS[0], (PULL, .05), (0, 3.6), .030, .036, .020, .010, .028, .014)
    keys += k.round_trip(SLABS[1], (PULL, .05), (0, 4.62), .024, .034, .022, .012, .028, .016)
    keys += k.round_trip(STAGES[2], (PULL, .65), (0, 5.2), .050, .046, .020, .012, .026, .014)
    for t in TRAYS:
        keys += k.round_trip(t, (PULL, 1.55), (top, RIM + 1.55), *TRAY, over=9.35)
    keys.append((1, PULL, k.Hook.LOAD - .3))
    assert all(b[0] - a[0] > 1e-6 for a, b in zip(keys, keys[1:])), "a load is taken before the last one is set down"
    return k.Hook(keys)


def crag(w, S, rock):
    """Bed by bed; the neck under the nest stays bare until the ring is wound round it."""
    shapes = []
    for n in range(len(BEDS) + 1):
        shapes.append(k.pressed(rock.co, BEDS[:n] or ((0, 0, .01, 0),), shapes[-1] if shapes else None))
    shapes.append(rock.co)
    times = np.linspace(*ROCK, len(BEDS) + 1)
    early = np.concatenate([p["seen"] for p in named(S[1], "crag-1")]) | np.concatenate([p["seen"] for p in named(S[2], "crag-1")])
    end = np.where(rock.seen, AFTER, np.where(early, RING[2][2], times[-1] + SETTLE + .004))
    rock.grow(w, shapes, times, end, dur=SETTLE)
    return shapes


def loose(w, S):
    """Boulders and chips at the foot, the four stones, the roots."""
    for n, p in enumerate(q for q in S[3] if q["name"].startswith("block")):
        c, away = middle(p), np.array((-3.4, -2.6, 0)) if middle(p)[0] < 0 else np.array((3.2, -2.4, 0))
        t = .100 + .022 * n
        d = -away / np.linalg.norm(away)
        rows = [(c + away * (1 - i / 5), k.turn(np.cross(UP, d), -.62 * (5 - i))) for i in range(6)]
        rows = [(q + (0, 0, .10 * (i not in (0, 5))), R) for i, (q, R) in enumerate(rows)]
        w.ways[f"block-{n}"] = k.push(w, [p], k.timed(rows, t, t + .045), t + .0455, c, come=t - .025)
        seen(w, p, t + .0455, AFTER, (0, 0, 0))
    chips = named(S[3], "chip")
    for n, p in enumerate(chips):
        seen(w, p, .070 + .19 * n / len(chips), AFTER, (0, 0, .25), dur=.006)
    for i in range(4):
        parts = [p for p in S[3] if p["name"] == "stone" and p["chart"][1] == i]
        foot = np.append(np.mean([middle(p) for p in parts], 0)[:2], 0)
        out = (foot - HOME) * (1, 1, 0) / np.linalg.norm((foot - HOME)[:2])
        lie = k.turn(np.cross(UP, out), math.radians(86))     # its point away from the crag
        t = .150 + .024 * i
        wide = .52
        far = foot + out * 2.6 + (0, 0, wide)
        keys = [(t, far, lie), (t + .022, foot + out * .55 + (0, 0, wide), lie), (t + .040, foot + out * .25 + (0, 0, .30), k.turn(np.cross(UP, out), math.radians(40))), (t + .052, foot, np.eye(3))]
        w.ways[f"stone-{i}"] = k.push(w, parts, keys, t + .0525, foot, come=t - .025)
        for p in parts:
            seen(w, p, t + .0525, AFTER, (0, 0, 0))
    roots = named(S[3], "root")
    late = {id(p) for p in roots if not p["seen"].any()}
    for n, p in enumerate(sorted(roots, key=lambda q: middle(q)[2])):
        d = (HOME - middle(p)) * (1, 1, 0)
        a = .262 + .022 * n / len(roots)
        w.piece(p, a, RING[2][2], .30 * d / np.linalg.norm(d) + (0, 0, .1), use=~p["seen"], dur=.010, leaves=False)
        if id(p) not in late:
            seen(w, p, a, AFTER, .30 * d / np.linalg.norm(d) + (0, 0, .1), dur=.010)


def timber(w, S):
    one, two = ([p for p in S[s] if p["group"] == "works"] for s in (1, 2))
    assert len(one) == 71 and len(two) == 118
    w.pic_now = SITE
    k.bay(w, one[:51], .186, .338, .036)                      # the low scaffold on the left
    sequence(w, one[51:53], .226, .232, .330, .336, path=(-1.2, 0, 0), dur=.012)
    w.pic_now = SITE
    sequence(w, one[53:62], .270, .284, .318, .328, path=(0, 0, .7))
    for n in range(3):                                        # props under the beds that hang over
        w.pic_now = SITE
        sequence(w, one[62 + 3 * n:65 + 3 * n], .240 + .012 * n, .250 + .012 * n, .325 + .010 * n, .334 + .010 * n, path=(.7, 0, .1), dur=.012)
    k.bay(w, two[:57], .392, .950, .050)                      # the two high ones
    k.bay(w, two[59:116], .424, .944, .050)
    for some, side, a, b in ((two[57:59], -1, .450, .584), (two[116:], 1, .482, .580)):
        w.pic_now = SITE
        sequence(w, some, a, a + .008, b, b + .006, path=(side * 2.0, 0, 0), dur=.016)
    w.pic_now = NEW


def stock(w, S):
    one, two = ([p for p in S[s] if p["group"] == "stock"] for s in (1, 2))
    slabs = [p for p in one if p["name"].startswith("slab")]
    beds = one[:6]
    sleepers = [p for p in beds]
    w.pic_now = SITE
    for n, p in enumerate(sleepers):
        seen(w, p, .010 + .001 * n, .428 + .002 * n, (0, 0, .4))
    for n, p in enumerate(slabs):
        seen(w, p, .020 + .005 * n, .330 + .016 * (5 - n), (0, 0, .4))
    rest = [p for p in one[6:] if not p["name"].startswith("slab")]
    trays = [p for p in two if p["name"] in ("litter",) or p["name"].startswith("nest-egg") or -8.6 < middle(p)[1] < -6.6 and middle(p)[0] < 3.4]
    others = [p for p in two if not any(p is q for q in trays)]
    straw = lambda p: p["name"].startswith("sheaf")  # noqa: E731
    k.restock(w, [p for p in rest if not straw(p)], [p for p in others if not straw(p)], .345, .455, (.012, .060), (.780, .900))
    k.restock(w, [p for p in rest if straw(p)], [p for p in others if straw(p)], .440, .500, (.060, .120), (.600, .740))
    return trays


def nest(w, S, trays, h):
    pad, ring, bottom = (named(S[s], n)[0] for s, n in ((2, "cushion"), (3, "nest"), (3, "nest-bottom")))
    mid = np.array((*middle(pad)[:2], pad["co"][:, 2].min()))
    low = lambda co: mid + (co - mid) * (.62, .62, .30)  # noqa: E731
    w.pic_now = NEW
    flat = {**pad, "co": low(pad["co"]) + (0, 0, .22)}
    small = (mid - flat["co"]) * (.96, .96, .96)
    w.piece(flat, .470, .505, small, dur=.022, leaves=False)
    w.piece(pad, .505, RING[2][0], flat["co"] - pad["co"], dur=.030, leaves=False)
    press = pad["co"].copy()                                   # the ring closes round it, and it is trodden down
    press[:, 2] = mid[2] + (press[:, 2] - mid[2]) * .28
    w.piece({**pad, "co": press}, RING[2][0], RING[2][2], pad["co"] - press, dur=.030, leaves=False)
    done = k.wind(w, ring, RING, start=.30)
    w.piece(bottom, RING[2][0] + .010, AFTER, (middle(bottom) - bottom["co"]) * (.9, .9, 0) - (0, 0, .25), dur=.030)
    assert done <= RING[2][2]
    # the eggs, three in a tray
    eggs = [named(S[3], f"nest-egg-{n}")[0] for n in range(1, 7)]
    T = k.Timber(S)
    order = (((3, 5, 4), 1), ((2, 1, 0), 0))                   # those at the back first
    top = h.aim(NEST[1])
    for (which, right), t in zip(order, TRAYS):
        box = [p for p in trays if not p["name"].startswith("nest-egg") and (middle(p)[0] > -.7) == bool(right)]
        lying = {n: next(p for p in trays if p["name"] == f"nest-egg-{n + 1}") for n in which}
        assert len(box) == 10
        a = .505 + .012 * right
        foot = np.array((-2.6 if not right else 1.6, -7.6, 0))
        pick, away = t - TRAY[0] - TRAY[1], h.place(PULL)
        t0 = pick - .052 - .012 * right
        round_ = k.turn(UP, math.radians(PULL - top) + math.pi / 2)
        path = [(t0, foot, np.eye(3)), (t0 + .030, foot + (away - foot) * .55, k.between(np.eye(3), round_, .5)), (pick - .004, away, round_)]
        everything_ = [*box, *lying.values()]
        w.pic_now = SITE
        for n, p in enumerate(everything_):
            w.piece(p, a + (.0010 * n if n < 7 else .008 + .003 * (n - 7)), t0, (0, 0, .5), leaves=False)
        w.ways[f"tray-{right}"] = k.push(w, everything_, path, pick - .003, foot)
        # on the hook: drawn as it hangs in the approved stages
        put = {id(p): h.unhung((p["co"] - foot) @ round_.T + away, PULL, 1.55) for p in everything_}
        drawn = lambda p: {**p, "co": put[id(p)], "no": k.r.turned(p["no"] @ round_.T, -PULL)}  # noqa: E731,B023
        land, lift = t + .006 + TRAY[2], t + .006 + TRAY[2] + TRAY[3]
        ground = {id(p): h.hung(put[id(p)], top, RIM + 1.55) for p in lying.values()}
        k.on_hook(w, [drawn(p) for p in box], pick - .003, lift + .001, (0, 0, .5), leaves=True)  # taken apart up there
        inside = land + .003, lift - .001
        for n, i in enumerate(which):
            leave = inside[0] + (inside[1] - inside[0]) * n / 3
            k.on_hook(w, [drawn(lying[i])], pick - .003, leave)
            egg = eggs[i]
            t1 = leave + (inside[1] - inside[0]) / 3
            c, start = middle(egg), k.r.middle({"co": ground[id(lying[i])]})
            R = round_ @ np.eye(3)
            R = k.turn(UP, math.radians(top - PULL)) @ R
            keys = [(leave, start, R), (leave + .3 * (t1 - leave), (*start[:2], 8.05), k.between(R, np.eye(3), .3)), (leave + .72 * (t1 - leave), (*c[:2], 8.05), k.between(R, np.eye(3), .8)), (t1, c, np.eye(3))]
            w.pic_now = NEW
            k.push(w, [egg], keys, t1 + .0003, c, far=2.4)
            seen(w, egg, t1 + .0003, AFTER, (0, 0, 0))
        eye = r_eye()
        corners = [h.unhung(((np.array(q) @ round_.T) + away), PULL, 1.55) for q in ((-1.5, -.6, .5), (1.5, -.6, .5), (1.5, .6, .5), (-1.5, .6, .5))]
        k.on_hook(w, [T.line(eye, q) for q in corners], pick - .006, lift + .001)


def r_eye():
    """Where the slings meet, under the hook of the approved stages."""
    return np.array((*k.r.Crane.HOOK[:2], k.Hook.LOAD + 1.27))


def loads(w, S, h, rock):
    """The crane and what it carries before the eggs: two slabs, and the sheaves of stage 2."""
    (slab, cords), (sheaves, slings) = k.crane(w, S, *CRANE)
    ready = .072
    for n, (t, down) in enumerate(((SLABS[0], .020), (SLABS[1], .022))):
        pick = t - (.066, .058)[n]
        land = t + .006 + down
        gone = land + .008
        come = k.r.turned(np.array(((2.2, -2.6, 0),)), -PULL)[0]
        w.pic_now = SITE
        k.on_hook(w, [slab], pick - .030, land, come, dur=.024)
        k.on_hook(w, [slab], land, gone, (0, 0, 0))
        w.rows[-1]["path"][:] = 0
        k.on_hook(w, cords, ready if n == 0 else pick - .010, gone)
        # it sinks into its bed, and the next bed is laid round it
        flat = {**slab, "co": h.hung(slab["co"], 0, h.at(land + .001)[1])}
        w.piece(flat, gone, gone + .014, (0, 0, -.55), dur=.013, leaves=True)
    t = STAGES[2]
    pick, land = t - .096, t + .006 + .020
    come = k.r.turned(np.array(((2.2, -2.6, 0),)), -PULL)[0]
    k.on_hook(w, sheaves, pick - .030, land + .010, come, dur=.024)
    k.on_hook(w, slings, pick - .008, land + .010)
    w.pic_now = SITE
    for n in range(0, len(sheaves), 2):
        for p in sheaves[n:n + 2]:
            w.piece({**p, "co": h.hung(p["co"], 0, 5.2)}, land + .010, .612 + .010 * n, (0, 0, .5), leaves=True)
    w.pic_now = NEW


def everything(folder):
    S = k.load(folder, 1)
    h = hook()
    w = k.r.Works(h)
    w.ways = {}                                                # of what men push, for smiths.py
    rock = k.Rock(named(S[3], "crag-1"))
    crag(w, S, rock)
    loose(w, S)
    timber(w, S)
    trays = stock(w, S)
    loads(w, S, h, rock)
    nest(w, S, trays, h)
    w.pic_now = NEW
    w.close()
    w.stages, w.S, w.seconds = STAGES, S, SECONDS
    return w


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", max((int(tri[w.there(p)].sum()), round(float(p), 2)) for p in np.linspace(0, 1, 201)))
