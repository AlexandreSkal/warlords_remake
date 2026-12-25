"""The fortress Citadel going up (T350): every piece of the work and its hours. Plain numpy.

One number drives everything: progress p, 0 (empty ground) to 1 (finished). A piece is there while
start <= p < end and arrives from `path` during `dur`; the crane follows p too. Nothing remembers the past, so
the work can stop at any moment or run backwards. Stage 1 is p = 0.30 and stage 2 is p = 0.56: the approved stages of
light_shape.py. Walls go up block by block on the faces of the finished building.

    works = everything()        all pieces, as arrays of quads
    co = works.at(p)            their corners at that progress; pieces that are away lie deep under the ground
"""
import math

import numpy as np

import high_shape as high
import light_shape as light
from high_shape import GATES, HOLES, HOME, KY, PORCH

STAGES = {1: .30, 2: .56}
DEEP = 50.0
KINDS = {"still": 0, "wheel": 1, "jib": 2, "rope": 3, "load": 4, "stone": 5}
# When each wall works: first course, and the end of its last one.
FIRST = {"keep": .05, "west tower": .075, "east tower": .085, "gate tower": .10, "forge": .11, "quarters": .12, "gatehouse -1": .09, "gatehouse 1": .10, "ring": .06}
DONE = {"keep": .745, "west tower": .73, "east tower": .715, "gate tower": .70, "forge": .635, "quarters": .64, "gatehouse -1": .665, "gatehouse 1": .67, "ring": .68}
LAY = .008  # How long a stone takes to come down.


# ---------------------------------------------------------------- the crane
CYCLE, AT_STAGE = .13, .66  # Share of the work for one load; both stages catch the crane at the same moment of it.
PICK = math.radians(60)  # Where it takes the stones: in the yard, before the door.


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def crane(p):
    """Turn of the jib, height of the load, turn of the wheel, and whether a stone hangs there."""
    c = ((p - STAGES[1]) / CYCLE + AT_STAGE) % 1
    put = float(np.interp(p, (.08, .30, .56, .75), (1.2, 2.2, 4.75, 6.0)))
    over = put + 1.1
    turn = PICK * float(1 - smooth((c - .38) / .16) + smooth((c - .76) / .12))
    lift = float(np.interp(c, (.05, .38, .54, .62, .70, .76, .88, 1), (0, over, over, put, put, over, over, 0)))
    return turn, lift, lift / 2.5, .02 <= c < .69


# ---------------------------------------------------------------- pieces
def loose(m):
    """Number of the loose part each quad belongs to: quads that share a corner are one part."""
    co = np.concatenate(m.co)
    corner = np.unique(co.reshape(-1, 3).round(4), axis=0, return_inverse=True)[1].reshape(-1, 4)
    part = np.arange(len(co))
    while True:
        low = np.full(corner.max() + 1, len(co))
        np.minimum.at(low, corner.ravel(), np.repeat(part, 4))
        new = low[corner].min(1)
        if (new == part).all():
            return np.unique(part, return_inverse=True)[1]
        part = new


def middle(m, part=None):
    """Middle of each quad, or of the loose part it is in."""
    c = np.concatenate(m.co).mean(1)
    if part is None:
        return c
    n = np.bincount(part)
    return np.stack([np.bincount(part, c[:, i]) / n for i in range(3)], 1)[part]


class Works:
    def __init__(self):
        self.rows = []

    def add(self, m, start, end=2.0, path=(0, 0, .45), dur=LAY, kind="still", keep=None, final=False):
        """Pieces of a mesh; start, end and path for all of it or for each quad."""
        if not m.co:
            return
        co, no, uv, tone, _, what = m.arrays()
        n = len(co)
        use = np.ones(n, bool) if keep is None else keep
        wide = lambda v, *s: np.broadcast_to(np.asarray(v, float), (n, *s))[use].copy()
        self.rows.append((co[use], no[use], uv[use], tone[use], wide(start), wide(end), wide(dur), wide(path, 3), wide(KINDS[kind]), wide(float(final)), np.array(what)[use]))

    def close(self):
        self.co, self.no, self.uv, self.tone, self.start, self.end, self.dur, self.path, self.kind, self.final, self.what = (np.concatenate(c) for c in zip(*self.rows))
        return self

    def there(self, p):
        return (self.start <= p) & (p < self.end) & ((self.kind != KINDS["stone"]) | crane(p)[3])

    def at(self, p):
        turn, lift, wheel, _ = crane(p)
        co = self.co + (self.path * (1 - smooth((p - self.start) / self.dur))[:, None])[:, None]
        k = self.kind == KINDS["wheel"]
        d = co[k] - light.WHEEL
        c, s = math.cos(wheel), math.sin(wheel)
        co[k] = light.WHEEL + np.stack([d[..., 0] * c - d[..., 2] * s, d[..., 1], d[..., 0] * s + d[..., 2] * c], -1)
        k = (self.kind == KINDS["load"]) | (self.kind == KINDS["stone"])
        co[k, :, 2] += lift
        k = np.where(self.kind == KINDS["rope"])[0]
        co[k, :, 2] += lift * (self.co[k, :, 2] < light.TIP[2] / 2)
        k = self.kind >= KINDS["jib"]
        d = co[k] - light.MAST
        c, s = math.cos(turn), math.sin(turn)
        co[k] = light.MAST + np.stack([d[..., 0] * c - d[..., 1] * s, d[..., 0] * s + d[..., 1] * c, d[..., 2]], -1)
        co[~self.there(p), :, 2] -= DEEP
        return co


def part(*draw):
    """A mesh with only these parts."""
    m = light.Mesh()
    for d in draw:
        d(m)
    return m


# ---------------------------------------------------------------- walls
LAID = {}  # wall -> rows (angle, bottom, top, start) of its blocks


def split(t1, t2, top, beds, step):
    """Heights of the blocks of a column: courses of stones, `step` at a time, that stop where the stages stop."""
    out = []
    for lo, hi in ((0, t1), (t1, t2), (t2, top)):
        inside = [h for h in beds if lo + .12 < h < hi - .12]
        out.append([lo, *inside[step - 1::step], hi] if hi > lo + .01 else [lo])
        if len(out[-1]) > 2 and out[-1][-1] - out[-1][-2] < .2:
            del out[-1][-2]
    return out


def hours(columns, name, seed):
    """Start of every block: [column][section][block]. Neighbours follow each other in waves round the wall."""
    n = len(columns)
    spans = ((FIRST[name], STAGES[1] - LAY - .002), (.315, STAGES[2] - LAY - .002), (.566, DONE[name] - LAY))
    out = []
    for j, col in enumerate(columns):
        a = 2 * math.pi * j / n
        wave = .5 + .3 * math.sin(2 * a + seed) + .2 * math.sin(5 * a + 2 * seed)
        out.append([[lo + (hi - lo) * (i + wave) / (len(s) - 1) for i in range(len(s) - 1)] for s, (lo, hi) in zip(col, spans)])
    return out


def inside_other(P, own):
    """Points buried in another body, as light_shape.seen() asks it."""
    out = np.zeros(P.shape[:-1], bool)
    for b in (*high.YARD, *GATES):
        if b is not own:
            out |= (np.hypot(P[..., 0] - b.x, P[..., 1] - b.y) < b.r(P[..., 2]) - .06) & (P[..., 2] < b.high + .02)
    return out


def round_wall(w, name, step=2):
    """A round wall. Its inner face follows the lean of the outer one."""
    wall = light.walls()[name]
    body = wall.body
    n, top, thick = len(wall.base) - 1, float(wall.h[-1]), light.THICK[name]
    hole = wall.door[1:5:3] if wall.door else None
    t1 = light.shell_tops(name, 1)
    t2 = np.maximum(light.shell_tops(name, 2), t1)
    columns = [split(t1[j], t2[j], top, light.beds(name), step) for j in range(n)]
    when = hours(columns, name, light.SEED[name])
    centre = np.array((body.x, body.y, 0))

    def ring(h, j, deep=0.0):
        P, N, s, t = wall.ring(h)
        P, N = P[j:j + 2], N[j:j + 2]
        if deep:
            d = (P - centre) * (1, 1, 0)
            r = np.linalg.norm(d, axis=1, keepdims=True)
            P, N = P - d / r * deep, -d / r
        return P, N, s[j:j + 2], t

    def cover(j, h):
        """When the column j reaches a height; never in a door, always where it is buried."""
        if j == n - 1 and hole and hole[0] <= h < hole[1]:
            return 9
        for s, t in zip(columns[j], when[j]):
            for lo, hi, start in zip(s, s[1:], t):
                if lo <= h < hi:
                    return start
        return 9

    LAID[name] = []
    for j in range(n):
        for s, t in zip(columns[j], when[j]):
            for lo, hi, start in zip(s, s[1:], t):
                a = float(wall.base[j:j + 2].mean())
                LAID[name].append((a, lo, hi, start))
                cuts = [lo, *[h for h in wall.h if lo + .01 < h < hi - .01], hi]
                bits = [(h0, h1) for h0, h1 in zip(cuts, cuts[1:]) if not (j == n - 1 and wall.hole((h0 + h1) / 2))]
                if not bits:
                    continue
                m = light.Mesh()
                buried = name != "keep"  # The ring of the keep is closed, also behind the other towers.
                for h0, h1 in bits:
                    for deep, tone in ((0, 1.0), (thick, .86)):
                        (p0, n0, s0, t0), (p1, n1, s1, t1_) = ring(h0, j, deep), ring(h1, j, deep)
                        m.sheet(wall.name, [p0, p1], [n0, n1], [s0, s1], [[t0], [t1_]], tone=tone, kind="wall" if not deep else "inner")
                        if not deep:
                            q = np.concatenate([p0, p1])
                            buried &= bool(inside_other(np.concatenate([q, q.mean(0, keepdims=True)]), body).all())
                if buried:
                    continue
                po, _, s_, _ = ring(hi, j)
                pi = ring(hi, j, thick)[0]
                u = s_[0] % (light.TOPS - 1.4)
                m.sheet(light.tops_chart(), [po, pi], (0, 0, 1), [[u, u + s_[1] - s_[0]]] * 2, [[.015], [.985]], kind="inner")
                for q, side in (((j - 1) % n, 0), ((j + 1) % n, 1)):
                    for h0, h1 in zip(cuts, cuts[1:]):  # Raw ends, seen until the next column comes, or for good in a door.
                        if (h0, h1) not in bits or max(cover(q, h0 + .01), cover(q, h1 - .01)) <= start:
                            continue
                        out, ins = (np.array([ring(h, j, d)[0][side] for h in (h0, h1)]) for d in (0, thick))
                        way = np.cross((0, 0, 1), out[-1] - ins[-1]) * (1 if side else -1)
                        m.sheet(wall.name, np.stack([out, ins], 1), way, [[1.0, 1.0 + thick]] * 2, [[wall.ring(h0)[3]], [wall.ring(h1)[3]]], kind="inner")
                w.add(m, start)


def ring_wall(w):
    a, face = light.ring_columns(), light.FACE
    t1, t2 = light.ring_tops(1), light.ring_tops(2)
    top, beds = face[-1][1], light.beds("ring wall out")
    columns = [split(x, y, top, beds, 2) for x, y in zip(t1, t2)]
    when = hours(columns, "ring", light.SEED["ring"])
    full = light.ring_angles()
    half = (full[-1] - full[0]) / 2
    knots = [h for _, h in face]
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(face), axis=0).T))])
    out_at = lambda h: float(np.interp(h, knots, [d for d, _ in face]))
    LAID["ring"] = []
    for j, (col, times) in enumerate(zip(columns, when)):
        b = a[j:j + 2]
        k = int((b.mean() - full[0]) // half)
        lo_a = full[0] + k * half
        for s, t in zip(col, times):
            for lo, hi, start in zip(s, s[1:], t):
                LAID["ring"].append((math.degrees(b.mean()), lo, hi, start))
                m = light.Mesh()
                cuts = [lo, *[h for h in knots if lo + .001 < h < hi - .001], hi]
                for sign, name in ((1, "ring out"), (-1, "ring in")):
                    for h0, h1 in zip(cuts, cuts[1:]):
                        d0, d1 = out_at(h0), out_at(h1)
                        N = np.stack([(h1 - h0) * sign * np.sin(b), -(h1 - h0) * sign * np.cos(b), abs(d1 - d0) + 0 * b], -1)
                        m.sheet(f"{name} {k}", [light.ring_point(b, sign * d0, h0), light.ring_point(b, sign * d1, h1)], [N, N], [np.clip((b - lo_a) * light.R, 0, half * light.R)],
                                [[float(np.interp(h0, knots, run))], [float(np.interp(h1, knots, run))]], kind="wall")
                d, u = out_at(hi), (j * 1.183) % (light.TOPS - 1.4)
                for d0, d1 in ((d, 0), (0, -d)):
                    m.sheet(light.tops_chart(), [light.ring_point(b, d0, hi), light.ring_point(b, d1, hi)], (0, 0, 1), [[u, u + 1.18]], [[.015], [.985]], kind="inner")
                for q, e in ((j - 1, 0), (j + 1, 1)):
                    near = [x for sq, tq in zip(columns[q], when[q]) for l, h, x in zip(sq, sq[1:], tq) if l < hi - .02 and h > lo + .02] if 0 <= q < len(columns) else [-1]
                    if max(near) <= start:
                        continue
                    way = np.array((math.cos(b[e]), math.sin(b[e]), 0)) * (1 if e else -1)
                    P = [[light.ring_point(b[e], g * out_at(h), h) for g in (1, -1)] for h in (lo + .001, hi)]
                    m.sheet("ring out 0", P, way, [[3, 4.3]], [[.5 + lo * .7], [.5 + hi * .7]], kind="inner")
                w.add(m, start)


def reached(p, name):
    """When a wall is laid up to a point and a little beside it."""
    b = {**{x.name: x for x in (*high.YARD, *GATES)}}[name]
    a = math.degrees(math.atan2(p[0] - b.x, -(p[1] - b.y)))
    near = [s for g, lo, hi, s in LAID[name] if abs((g - a + 180) % 360 - 180) < 16 and lo < p[2]]
    return max(near, default=DONE[name]) + LAY


def nearest(p):
    return min((*high.YARD, *GATES), key=lambda b: abs(math.hypot(p[0] - b.x, p[1] - b.y) - float(b.r(p[2])))).name


# ---------------------------------------------------------------- what comes on the walls
def rising(m, t0, t1, turn=0.0, each=None):
    """Hours from bottom to top; `turn`: share that goes round instead."""
    c = middle(m, each)
    z = (c[:, 2] - c[:, 2].min()) / max(np.ptp(c[:, 2]), 1e-6)
    mid = (c[:, :2].min(0) + c[:, :2].max(0)) / 2
    a = np.arctan2(c[:, 0] - mid[0], -(c[:, 1] - mid[1])) / (2 * math.pi) + .5
    return t0 + (t1 - t0) * ((1 - turn) * z + turn * a)


def finish(w):
    put = lambda m, start, **k: w.add(m, start, keep=light.seen(m), final=True, **k)
    # Ground, from the middle outwards, as the grass is cleared.
    m = part(light.ground)
    c = middle(m)
    far = np.hypot(c[:, 0], c[:, 1])
    start = .010 + .032 * far / 12.5 + .006 * (np.sin(c[:, 0] * 5 + c[:, 1] * 3) + 1) / 2
    step = np.array(m.ch) == "door step"
    change = .70 + .08 * far / 12.5  # The same earth twice: open, then in the shade of the building.
    w.add(m, start, change, keep=~step, path=(0, 0, 0), dur=.001)
    w.add(m, change, keep=~step, path=(0, 0, 0), dur=.001, final=True)
    w.add(m, .14, keep=step, final=True)
    # Windows, when the wall round them stands.
    m = part(light.windows)
    each = loose(m)
    c = middle(m, each)
    start = np.array([.862 if q[2] > 8 else reached(q + (0, 0, .5), nearest(q)) + .004 for q in c])
    put(m, start, path=(0, 0, .3))
    # Doors: jambs and frames follow the wall, over their centring; leaves and fire come at the end.
    for draw, t0, t1, leaf in ((lambda m: light.opening(m, PORCH, HOLES["gate tower"][0], .19, False, "wood", "tall door"), .33, .545, .905),
                               (lambda m: light.opening(m, HOME, HOLES["quarters"][0], .18, False, "wood", "low door"), .45, .60, .91),
                               (light.hearth, .44, .60, .925)):
        m = part(draw)
        what = np.array(m.kind)
        each = loose(m)
        c = middle(m)
        z = (c[:, 2] - c[:, 2].min()) / np.ptp(c[:, 2])
        start = t0 + (t1 - t0) * z
        if t1 > .56:  # At stage 2 only the jambs stand: the lowest stone of each side.
            jambs = part(lambda m: light.doors_stage(m))
            have = keys(np.concatenate(jambs.co))
            low = np.array([k in have for k in keys(np.concatenate(m.co))])
            start = np.where(low, t0 + (.545 - t0) * z / max(z[low].max(), .01), .572 + (t1 - .572) * z)
        start = np.where(np.isin(what, ("door", "light")), leaf, start)
        put(m, start, path=(0, 0, .3))
    # Hoops, gate, caps.
    m = part(light.hoops)
    put(m, rising(m, .755, .775, .5), path=(0, 0, .3))
    m = part(light.gatehouse)
    c, each = middle(m), loose(m)
    whole = middle(m, each)
    ch = np.array(m.ch)
    start = .60 + .06 * c[:, 2] / 3.4
    hood = np.isin(ch, ("hood", "hood edge"))
    start[hood] = .70 + .02 * c[hood, 2] / 3.5
    start[ch == "hood rib"] = .728 + .006 * whole[ch == "hood rib", 2] + .003 * (whole[ch == "hood rib", 1] + 12)
    bars = np.isin(ch, ("gate bar", "gate rail"))
    start[bars] = .970 + .008 * (whole[bars, 0] + 1.2) / 2.4 + .004 * (ch[bars] == "gate rail")
    put(m, start, path=(0, 0, .4))
    m = part(light.ring_finished)
    cap = np.array(m.kind) == "cap"
    each = loose(m)
    band = np.array([n.startswith("ring cap") for n in m.ch])
    c = np.where(band[:, None], middle(m), middle(m, each))
    a = np.abs(np.arctan2(c[:, 0], -c[:, 1])) / math.pi  # From the gate to the back, on both sides.
    put_cap = light.seen(m) & cap
    w.add(m, .695 + .055 * a + np.where(band, 0, .022), keep=put_cap, final=True, path=(0, 0, .5))
    # Gallery, roof and drum.
    m = part(light.gallery)
    each = loose(m)
    small = np.isin(m.ch, ("gallery post", "gallery bracket", "gallery foot"))
    c = np.where(small[:, None], middle(m, each), middle(m))
    a = (np.degrees(np.arctan2(c[:, 0], -(c[:, 1] - KY))) % 360) / 360
    order = {"gallery foot": 0, "gallery bracket": .004, "soffit": .010, "gallery post": .014, "breastwork": .020, "gallery hoop": .026, "gallery rail": .030, "dark": .046}
    put(m, .752 + np.array([order[n] for n in m.ch]) + .012 * a, path=(0, 0, .4))
    m = part(light.roof)
    ch, c, whole = np.array(m.ch), middle(m), middle(m, loose(m))
    a = (np.degrees(np.arctan2(c[:, 0], -(c[:, 1] - KY))) % 360) / 360
    up = (c[:, 2] - high.EAVE[1]) / (high.TOP[1] - high.EAVE[1])
    start = .806 + .040 * np.clip(up, 0, 1) + .006 * a
    for name, t in (("soffit", .800), ("beam end", .790), ("roof beam", .792), ("eave", .798)):
        start[ch == name] = t + .008 * a[ch == name]
    start[ch == "roof hoop"] = .872
    put(m, start, path=(0, 0, .5))
    drum = light.walls()["drum"]
    m = light.Mesh()
    hs = np.linspace(drum.h[0], drum.h[-1], 4)
    for h0, h1 in zip(hs, hs[1:]):
        (p0, n0, s0, t0), (p1, n1, s1, t1) = drum.ring(h0), drum.ring(h1)
        m.sheet(drum.name, [p0, p1], [n0, n1], [s0, s1], [[t0], [t1]], kind="wall")
    w.add(m, rising(m, .846, .862, .3), path=(0, 0, .4))
    # Domes, plate by plate from the rim up.
    for name, t0, t1 in (("great dome", .872, .905), ("west dome", .768, .800), ("east dome", .752, .785), ("gate dome", .742, .772), ("forge dome", .650, .692), ("quarters dome", .655, .697),
                         ("gatehouse dome -1", .690, .722), ("gatehouse dome 1", .696, .728)):
        m = one_dome(name)
        start = dome_hours(m, t0, t1)
        put(m, start, path=(0, 0, .35))
        if name == "west dome":  # The one that was fitted together on the ground: its plates go up one by one.
            m = light.Mesh()
            light.dome(m, "west dome", -14.4, -7.2, .62, 1.82, .82, 28, 6, brackets=0, kind="wood")
            n = len(m.ch)
            w.add(m, dome_hours(m, .40, .45), start[:n] - .002, path=(0, 0, .35))
    m = part(light.tops)
    name = np.array(m.ch)
    for chimney, t0, t1 in (("forge chimney", .700, .735), ("small chimney", .705, .72)):
        use = np.array([n.startswith(chimney) for n in name])
        use |= (name == "dark") & (middle(m)[:, 0] * (1 if chimney[0] == "s" else -1) > 5)
        c = middle(m)
        z = (c[:, 2] - c[use, 2].min()) / np.ptp(c[use, 2])
        w.add(m, t0 + (t1 - t0) * z, keep=use & light.seen(m), final=True, path=(0, 0, .4))
    # The yard is swept and furnished, the banners go up last.
    m = part(light.yard)
    each = loose(m)
    c = middle(m, each)
    put(m, .945 + .018 * (c[:, 0] + 8) / 17 + .004 * c[:, 2], path=(0, 0, .4))
    m = part(light.banners)
    each = loose(m)
    c = middle(m, each)
    put(m, .966 + .004 * (c[:, 0] > 0) + .004 * (c[:, 2] > 3) + .003 * (np.array(m.kind) == "banner") * (np.array(m.ch) != "banner rod"), path=(0, 0, 0))


def one_dome(name):
    """One dome out of light_shape.tops(), with its rim and brackets."""
    keep = light.dome
    m = light.Mesh()

    def only(mesh, n, *a, **k):
        if n == name:
            keep(mesh, n, *a, **k)
    old = light.chimney
    light.dome, light.chimney = only, lambda *a, **k: None
    try:
        light.tops(m)
    finally:
        light.dome, light.chimney = keep, old
    return m


def dome_hours(m, t0, t1):
    ch = np.array(m.ch)
    rim, bracket = np.array([n.endswith("rim") for n in ch]), ch == "bracket"
    start = np.empty(len(ch))
    plates = ~(rim | bracket)
    c = middle(m)
    mid = (c.min(0) + c.max(0)) / 2
    a = np.arctan2(c[:, 0] - mid[0], -(c[:, 1] - mid[1])) / (2 * math.pi) + .5
    z = np.unique(c[plates, 2].round(3), return_inverse=True)[1]
    rows = z.max() + 1
    start[plates] = t0 + .15 * (t1 - t0) + .85 * (t1 - t0) * (z + a[plates]) / rows
    start[rim] = t0 + .10 * (t1 - t0) * a[rim]
    start[bracket] = t0 - .004
    return start


def keys(co):
    return [tuple(q) for q in np.sort((co + 2.3e-4).round(3).reshape(len(co), -1), 1).tolist()]


# ---------------------------------------------------------------- the site: comes and goes
def posts(m):
    """Quads of standing timber."""
    each, z = loose(m), np.concatenate(m.co)[..., 2]
    hi, lo = np.full(each.max() + 1, -9.0), np.full(each.max() + 1, 99.0)
    np.maximum.at(hi, each, z.max(1))
    np.minimum.at(lo, each, z.min(1))
    return (hi - lo > 1.2)[each]


def site(w):
    m = part(light.floors)
    c = middle(m)
    w.add(m, .002 + .012 * (np.arctan2(c[:, 0], c[:, 1] - KY) / (2 * math.pi) + .5) + .025 * (np.hypot(c[:, 0], c[:, 1] - KY) > 3.6), .93, path=(0, 0, 0))
    # The crane.
    for draw, t0, t1, kind in ((light.crane_mast, .040, .058, "still"), (light.crane_axle, .058, .062, "still"), (light.crane_wheel, .062, .076, "wheel")):
        m = part(draw)
        start = rising(m, t0, t1, .2, loose(m))
        w.add(m, start, .915 - (start - .040), path=(0, 0, 0) if kind == "wheel" else (0, 0, .8), kind=kind)
    w.add(part(light.crane_jib), .070, .876, path=(0, 0, .8), kind="jib")
    w.add(part(lambda m: light.crane_rope(m, 0)), .080, .872, path=(0, 0, 0), kind="rope")
    w.add(part(lambda m: light.crane_load(m, 0)), .080, .872, path=(0, 0, 0), kind="load")
    w.add(part(lambda m: light.cut_stone(m, 1, (light.TIP[0], light.TIP[1], 0), 0, 1.5, 1.02, "wood")), .080, .855, path=(0, 0, 0), kind="stone")
    # Stock: two rows of stone, then one, then none; the timber goes layer by layer.
    one, two = part(lambda m: light.stock(m, 1)), part(lambda m: light.stock(m, 2))
    late = set(keys(np.concatenate(two.co)))
    each = loose(one)
    c = middle(one, each)
    stays = np.array([k in late for k in keys(np.concatenate(one.co))])
    x, y, z = c.T
    start = .008 + .030 * (x + 13) / 26 + .012 * np.clip(z, 0, 1.2)
    end = np.full(len(x), .93)
    stone, wood = (x < -6) & (y < -10), (x > 6.5) & (y < -11)
    layer = (z > .55).astype(float)
    pallet = z < .19
    order = (1 - layer) * .5 + .5 * (x + 13.2) / 6
    end[stone & ~stays] = np.where(pallet, .52, .325 + .18 * order)[stone & ~stays]
    end[stone & stays] = np.where(pallet, .80, .575 + .20 * order)[stone & stays]
    k = np.round((z - .32) / .27)
    end[wood] = np.array([.895, .80, .60, .335])[np.clip(k, 0, 3).astype(int)][wood] + .012 * (y[wood] + 13.2) / 1.2
    end[wood & (z < .15)] = .912
    end[~stone & ~wood] = .90
    w.add(one, start, end)
    before = set(keys(np.concatenate(one.co)))
    new = ~np.array([k in before for k in keys(np.concatenate(two.co))])
    c = middle(two, loose(two))
    plates = c[:, 0] > 11
    height = middle(two)[:, 2]
    start = np.where(plates, .38 + .02 * (c[:, 0] - 12) / 5 + .03 * c[:, 2], .375 + .03 * c[:, 2])
    end = np.where(plates, np.where(c[:, 2] < .19, .90, .87 - .16 * np.clip((height - .20) / .2, 0, 1)), .86)
    dome = np.array(["dome" in n for n in two.ch])
    w.add(two, start, end, keep=new & ~dome)
    # Timber of the foundation.
    m = part(light.footing)
    c = middle(m, loose(m))
    lines = c[:, 1] < -8
    w.add(m, np.where(lines, .012 + .004 * (c[:, 0] > 0), .15 + .02 * c[:, 2] / 2.4), np.where(lines, .318, .312 + .006 * (2.5 - c[:, 2]) / 2.5))
    # Scaffolding: two lifts for stage 2, a third for the tops of the walls. It comes down from the top.
    for draw, (t0, t1), (e0, e1) in ((light.scaffolds, (.327, .50), (.888, .864)), (lambda m: light.scaffolds(m, (4.25,), 5.35, 4.05), (.577, .605), (.859, .850))):
        m = part(draw)
        c = middle(m, loose(m))
        z = np.clip((c[:, 2] - c[:, 2].min()) / np.ptp(c[:, 2]), 0, 1)
        a = np.arctan2(c[:, 0], -(c[:, 1] - KY)) / (2 * math.pi) + .5
        tall = posts(m)
        w.add(m, np.where(tall, t0 - .010 + .008 * a, t0 + (t1 - t0) * (.85 * z + .15 * a)), np.where(tall, e0 + .001 + .003 * a, e0 + (e1 - e0) * z), path=(0, 0, .6))
    m = part(light.ladders)
    w.add(m, .37, .865, path=(0, -.6, 0))
    m = part(light.gate_centring)
    w.add(m, rising(m, .47, .53, 0, loose(m)), .695)
    m = part(light.door_centring)
    w.add(m, rising(m, .52, .54, 0, loose(m)), .625)
    m = part(light.doors_stage)  # The stone on which the jambs end until the arch is laid.
    w.add(m, .549, .572, keep=np.array(m.ch) == light.tops_chart(), path=(0, 0, 0))


def everything():
    light.pack()
    LAID.clear()
    w = Works()
    for name in light.walls():
        if name != "drum":
            round_wall(w, name)
    ring_wall(w)
    finish(w)
    site(w)
    return w.close()
