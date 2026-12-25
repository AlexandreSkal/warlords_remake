"""Checks of the Citadel going up (T350): python3 verify_going_up.py"""
import collections

import numpy as np

import going_up as up
import high_shape as high
import light_shape as light

bad = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info)
    ok or bad.append(name)


w = up.everything()
tri = lambda co: int((2 - (np.linalg.norm(co - np.roll(co, -1, 1), axis=2) < 1e-5).sum(1)).sum())
print("triangles", tri(w.co), "most at once", max(tri(w.co[w.there(p)]) for p in np.linspace(0, 1, 41)))
g = np.cross(w.co[:, 2] - w.co[:, 0], w.co[:, 3] - w.co[:, 1])
check("faces look the way of their normals", ((g * w.no.mean(1)).sum(1) > 0).all())
check("places on the picture", w.uv.min() >= 0 and w.uv.max() <= 1)
check("empty ground at 0", not w.there(0).any() and (w.at(0)[..., 2] < 0).all())
check("every piece is there for a while, and arrives before it goes", (w.start + w.dur <= w.end).all(), int((w.start + w.dur > w.end).sum()))
before = {p: w.at(p) for p in (.2, .47, .83)}
check("the same picture forwards and backwards", all((w.at(p) == before[p]).all() for p in (.83, .47, .2)))
move = [w.at(p) for p in (.5, .5005)]  # A frame of the film is .0017.
both = w.there(.5) & w.there(.5005)
check("no jumps from one frame to the next", np.linalg.norm(move[1][both] - move[0][both], axis=-1).max() < .25, round(float(np.linalg.norm(move[1][both] - move[0][both], axis=-1).max()), 3))

for k, p in up.STAGES.items():
    here = w.there(p)
    still = (w.start + w.dur <= p) | ~here
    check(f"stage {k}: nothing in the air", still.all(), int((~still).sum()))
    m = light.stage(k)
    kind = np.array(m.kind)
    want = collections.Counter(up.keys(np.concatenate(m.co)[kind != "wall"]))
    got = collections.Counter(up.keys(w.at(p)[here & ~np.isin(w.what, ("wall", "inner"))]))
    miss, more = want - got, got - want
    # The wheel has turned a little: leave it out.
    turned = collections.Counter(up.keys(w.at(p)[here & (w.kind == up.KINDS["wheel"])]))
    plain = collections.Counter(up.keys(w.co[here & (w.kind == up.KINDS["wheel"])]))
    miss, more = miss - plain, more - turned
    check(f"stage {k}: the site is that of the approved stage", not miss and not more, (sum(miss.values()), sum(more.values()), list(miss)[:2], list(more)[:2]))
    for name in light.CUT[k]:
        t = light.shell_tops(name, k)
        laid = np.zeros(len(t))
        base = light.walls()[name].base
        for a, lo, hi, s in up.LAID[name]:
            if s <= p:
                j = int(np.argmin(abs((base[:-1] + base[1:]) / 2 - a)))
                laid[j] = max(laid[j], hi)
        if name == "keep":  # Its ring is closed also where the other towers lean on it.
            f = w.co[here & np.isin(w.what, ("wall",))]
            mid, q = f.mean(1), np.radians((base[:-1] + base[1:]) / 2)
            on = [((abs(np.hypot(mid[:, 0] - np.sin(b) * high.KEEP.r(.25), mid[:, 1] - high.KY + np.cos(b) * high.KEEP.r(.25))) < .35) & (mid[:, 2] < .6)).any() for b in q]
            check(f"stage {k}: the ring of the keep is closed", all(on), len(on) - sum(on))
        low = laid < t - .01
        check(f"stage {k}: {name} is as high as in the approved stage", not low.any() and laid.max() <= t.max() + .01, (laid.max().round(2), int(low.sum())))

# Finished: every face of the light model, and nothing of the site.
here = w.there(1)
m = light.finished()
kind = np.array(m.kind)
fin = np.concatenate(m.co)
want = collections.Counter(up.keys(fin[kind != "wall"]))
got = collections.Counter(up.keys(w.at(1)[here & (w.final > 0)]))
check("finished: all of the light model is there", not want - got, (sum((want - got).values()), list((want - got))[:3]))
check("finished: nothing of the site is left", not (w.what[here] == "wood").any())
check("finished: everything is in place", (w.start + w.dur)[here].max() < 1, (w.start + w.dur)[here].max().round(3))
area = lambda q: np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), axis=1).sum() / 2
for name, group in (("walls", ("walls",)),):
    a, b = area(fin[(kind == "wall")]), area(w.co[here & (w.what == "wall")])
    check("finished: the walls have the faces of the light model", abs(a - b) / a < .04, (round(a, 1), round(b, 1)))
# Boards of the scaffolding stand between the coming and the going of their posts.
for title, draw, top in (("first lifts", light.scaffolds, 4), ("third lift", lambda m: light.scaffolds(m, (4.25,), 5.35, 4.05), 6)):
    m = up.part(draw)
    all_ = {k: i for i, k in enumerate(up.keys(w.co))}
    at = np.array([all_[k] for k in up.keys(np.concatenate(m.co))])
    tall = up.posts(m)
    side = ~tall | (np.ptp(np.concatenate(m.co)[..., 2], 1) > .5)  # Not the ends: a post stands on the end of another.
    at, tall = at[side], tall[side]
    check(f"scaffolding, {title}: posts first and last", w.start[at][tall].max() <= w.start[at][~tall].min() and w.end[at][tall].min() >= w.end[at][~tall].max())
# A stone never comes before the one under it.
early = 0
for name, rows in up.LAID.items():
    col = collections.defaultdict(list)
    for a, lo, hi, s in rows:
        col[round(a, 3)].append((lo, s))
    for v in col.values():
        t = [s for _, s in sorted(v)]
        early += sum(b < a for a, b in zip(t, t[1:]))
check("no stone comes before the one under it", early == 0, early)
raise SystemExit(len(bad))
