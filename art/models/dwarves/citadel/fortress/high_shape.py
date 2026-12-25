"""The high detail Citadel, level 1, stone by stone (T300). Metres, front -Y, up +Z, ground at 0.

Places and sizes are those of art/concepts/dwarves/citadel/fortress/levels.py, checked against
views/body v005. Every stone is a piece with its own outline, bulge and relief, and takes a real brick of
the scan. Plain numpy; make_high.py turns the result into a model.
Angles in degrees: 0 is the front, + towards +X.
"""
import importlib.util
import math
import os
from collections import defaultdict

import numpy as np

_spec = importlib.util.spec_from_file_location("old_shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shape.py"))
_old = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_old)
SCAN = 2048
# Bricks of the scan white_sandstone_bricks: left, top, right, bottom in its pixels.
BRICKS = [(x0 + 3, y0 + 3, x1 - 3, y1 - 3) for y0, y1, xs in _old.ROWS for x0, x1 in zip(xs, xs[1:]) if y1 < SCAN - 4]
# Flat stones of grey_stone_path, used for the slates.
SLATES = [(760, 420, 1130, 760), (720, 760, 1190, 1080), (60, 60, 280, 380), (330, 230, 640, 420), (1430, 60, 1830, 330),
          (1180, 300, 1500, 520), (730, 1190, 1050, 1500), (1080, 1190, 1290, 1560), (80, 1700, 380, 1960), (1640, 180, 1880, 440)]
BLOCKS = [tuple(2 * v for v in b) for b in _old.BLOCKS]  # Pale stone, sandstone_blocks_05.
rng = np.random.default_rng(300)
MESH = defaultdict(lambda: {"co": [], "no": [], "uv": [], "tone": [], "quad": [], "n": 0})
RELIEF = None  # make_high.py gives the height picture of the brick scan, 0..1.
STONES = defaultdict(list)  # Wall name -> (angle, height) of its stones, for verify_high.py.


def add(mat, co, no, uv, tone, quads):
    m = MESH[mat]
    co = np.asarray(co, np.float32).reshape(-1, 3)
    m["co"].append(co)
    m["no"].append(np.asarray(no, np.float32).reshape(-1, 3))
    m["uv"].append(np.asarray(uv, np.float32).reshape(-1, 2))
    m["tone"].append(np.broadcast_to(np.asarray(tone, np.float32), co.shape) if np.ndim(tone) < 2 else np.asarray(tone, np.float32).reshape(-1, 3))
    m["quad"].append(np.asarray(quads) + m["n"])
    m["n"] += len(co)


def grid(mat, co, uv, tone=(1, 1, 1), close=False):
    """A sheet of points [rows][columns][3]; seen from outside, columns run right and rows run up."""
    co = np.asarray(co, float)
    if close:  # The two ends of a full circle: the normal there uses both sides.
        wide = np.concatenate([co[:, -2:-1], co, co[:, 1:2]], 1)
        dx, dy = np.gradient(wide, axis=1)[:, 1:-1], np.gradient(co, axis=0)
    else:
        dx, dy = np.gradient(co, axis=1), np.gradient(co, axis=0)
    no = np.cross(dx, dy)
    no /= np.maximum(np.linalg.norm(no, axis=2, keepdims=True), 1e-9)
    r, c = co.shape[:2]
    i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)).ravel()
    add(mat, co, no, uv, tone, np.stack([i, i + 1, i + c + 1, i + c], 1))


def patch_uv(rect, s, t, size=SCAN):
    x0, y0, x1, y1 = rect
    return np.stack([(x0 + s * (x1 - x0)) / size, 1 - (y1 - t * (y1 - y0)) / size], -1)


def block(mat, origin, axes, size, bevel=.03, tone=(1, 1, 1), n=3, rough=0.0, rect=None, scale=1.0):
    """A box with round edges. axes: three unit vectors; the size goes along them."""
    axes, half = np.array(axes, float), np.asarray(size, float) / 2
    if np.linalg.det(axes) < 0:  # Mirrored axes would turn the faces inwards.
        axes[0] *= -1
    bevel = min(bevel, half.min() * .95)
    line = (lambda h: np.array([-h, -h + bevel, h - bevel, h])) if n < 3 else lambda h: np.unique(np.concatenate([[-h, -h + bevel * .35, -h + bevel], np.linspace(-h + bevel, h - bevel, n), [h - bevel, h - bevel * .35, h]]))
    phase, off = rng.random(3) * 9, rng.random(2)
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3
        u, v = np.meshgrid(line(half[i]), line(half[j]))
        for side in (-1, 1):
            p = np.zeros((*u.shape, 3))
            p[..., i], p[..., j], p[..., k] = u * side, v, side * half[k]
            core = np.clip(p, -half + bevel, half - bevel)
            no = p - core
            no /= np.linalg.norm(no, axis=2, keepdims=True)
            q = core + no * bevel
            if rough:
                q += no * rough * (np.sin(q[..., :1] * 9 + phase[0]) + np.sin(q[..., 1:2] * 11 + phase[1]) + np.sin(q[..., 2:] * 8 + phase[2])) / 2
            if rect is None:
                uv = np.stack([u, v], -1) * scale / 2 + off
            else:
                uv = patch_uv(rect, (u / half[i] + 1) / 2, (v / half[j] + 1) / 2)
            r, c = u.shape
            a = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)).ravel()
            add(mat, q @ axes + origin, no @ axes, uv, tone, np.stack([a, a + 1, a + c + 1, a + c], 1))


def rivet(p, n, r=.05, mat="band"):
    n = np.asarray(n, float) / np.linalg.norm(n)
    x = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    y, a, t = np.cross(n, x), np.linspace(0, 2 * np.pi, 9), np.linspace(0, np.pi / 2 - .15, 4)[:, None]
    co = p + r * (np.cos(t)[..., None] * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) + .75 * np.sin(t)[..., None] * n)
    grid(mat, co, np.stack(np.broadcast_arrays(a * .02, t * .05), -1) + .3, close=True)


# ---------------------------------------------------------------- round walls
class Body:
    def __init__(self, name, x, y, foot, top, high, bend=1.5):
        self.name, self.x, self.y, self.foot, self.top, self.high, self.bend = name, x, y, foot, top, high, bend

    def r(self, h):
        return self.top + (self.foot - self.top) * np.clip(1 - np.asarray(h) / self.high, 0, 1) ** self.bend

    def at(self, a, h, out=0.0):
        a, r = np.radians(a), self.r(h) + out
        return np.stack(np.broadcast_arrays(self.x + r * np.sin(a), self.y - r * np.cos(a), np.asarray(h, float)), -1)

    def inside(self, p):
        return np.hypot(p[..., 0] - self.x, p[..., 1] - self.y) < self.r(p[..., 2]) - .12


KY = 2.2
KEEP = Body("keep", 0, KY, 5.65, 3.92, 6.2)
WEST, EAST = Body("west tower", -5.0, 3.6, 2.42, 1.68, 5.6), Body("east tower", 5.0, 3.6, 2.42, 1.68, 4.9)
PORCH = Body("gate tower", 0, -2.7, 1.72, 1.2, 5.0)
FORGE, HOME = Body("forge", -6.6, -1.5, 2.62, 2.1, 2.35), Body("quarters", 6.6, -1.5, 2.5, 2.0, 2.15)
GATES = [Body(f"gatehouse {s}", s * 2.7, -11.0, 1.78, 1.32, 3.5) for s in (-1, 1)]
DRUM = Body("drum", 0, KY, 2.32, 2.32, 9.08)
YARD = [KEEP, WEST, EAST, PORCH, FORGE, HOME]
# Openings: wall -> (angle, bottom, half width, height where the arch starts, top)
POINTED = 1.75  # Shape of the arches: 1 is a triangle, 2 is round.
HOLES = {
    "keep": [(a, 3.7, .19, 4.35, 4.62) for a in (-37, 37, -72, 72, -108, 108, 160, -160)],
    "west tower": [(a, 3.35, .17, 3.95, 4.18) for a in (-15, -80, -120, 175)],
    "east tower": [(a, 3.0, .17, 3.6, 3.83) for a in (15, 80, 120, 175)],
    "gate tower": [(0, 0.12, .56, 1.2, 1.98), (0, 2.95, .16, 3.45, 3.68)],
    "forge": [(22, .55, .8, .95, 1.7)],
    "quarters": [(-22, .05, .52, .95, 1.5)],
    "gatehouse -1": [(0, 2.0, .15, 2.45, 2.68)],
    "gatehouse 1": [(0, 2.0, .15, 2.45, 2.68)],
    "drum": [(15 + 30 * k, 8.36, .13, 8.70, 8.72) for k in range(12)],
}


def half_width(hole, h):
    _, low, half, spring, top = hole
    if not low <= h <= top:
        return 0
    return half * (1 - max(0, (h - spring) / (top - spring))) ** (1 / bow(hole)) if bow(hole) else half * (1 - max(0, (h - spring) / (top - spring)) ** 2) ** .5


def bow(hole):
    """The gate tower's door has a pointed arch, everything else a round one."""
    return POINTED if hole[2] == .56 else None


def arch_line(hole, extra, n=80):
    """The arch from its right foot over the top to the left, as x and height over the spring."""
    f = np.linspace(0, math.pi, n + 1)
    x, y = np.cos(f), np.sin(f)
    if bow(hole):
        y = 1 - np.abs(x) ** POINTED
    return np.stack([x * (hole[2] + extra), y * (hole[4] - hole[3] + extra)], 1)


def weather(h, high, n=1):
    """Tone of a stone: its age, damp and moss at the foot, soot under the eaves."""
    age = np.array((1, .985, .955)) * rng.uniform(.74, 1.12) * (1 + rng.normal(0, .02, 3))
    if rng.random() < .10:
        age = age * (1.05, .93, .8)  # An ochre stone now and then.
    damp = math.exp(-h / .55)
    moss = np.array((.80, .90, .58))
    k = damp * rng.uniform(.35, 1)
    age = age * (1 - k + k * moss) * (1 - .30 * damp)
    return age * (1 - .32 * math.exp(-(high - h) / .35))


def stone(place, u0, u1, h0, h1, tone, out=0.0, step=.055, depth=.075, swell=1.0):
    """One stone on a wall. place(u, h, out) gives the point; u in metres along the wall."""
    w, t = u1 - u0, h1 - h0
    nx, ny = max(5, int(w / step) + 1), max(5, int(t / step) + 1)
    # More points near the edges, where it turns round.
    ease = lambda n: .5 - .5 * np.cos(np.linspace(0, np.pi, n)) * (1 - .25 * np.sin(np.linspace(0, np.pi, n)))
    s, v = np.meshgrid(ease(nx), ease(ny))
    j = rng.uniform(-1, 1, 8) * min(.02, t * .08)  # The four corners move: no perfect rectangles.
    du = (1 - s) * (1 - v) * j[0] + s * (1 - v) * j[1] + (1 - s) * v * j[2] + s * v * j[3]
    dh = (1 - s) * (1 - v) * j[4] + s * (1 - v) * j[5] + (1 - s) * v * j[6] + s * v * j[7]
    a, b = np.minimum(s, 1 - s) * w, np.minimum(v, 1 - v) * t
    # Round corners: pull the outline in where both edges are near.
    c = min(.055, t * .22)
    pull = np.clip(1 - a / c, 0, 1) * np.clip(1 - b / c, 0, 1) * c * .32
    du += np.sign(.5 - s) * pull
    dh += np.sign(.5 - v) * pull
    edge = np.minimum(a, b) / min(.05, t * .2)
    round_ = np.sqrt(np.clip(1 - np.clip(1 - edge, 0, 1) ** 2, 0, 1))
    rect = BRICKS[rng.integers(len(BRICKS))]
    want = w / t
    for _ in range(12):  # A brick of about the same shape, so the picture does not stretch.
        r = BRICKS[rng.integers(len(BRICKS))]
        if abs(math.log((r[2] - r[0]) / (r[3] - r[1]) / want)) < abs(math.log((rect[2] - rect[0]) / (rect[3] - rect[1]) / want)):
            rect = r
    flip = rng.random() < .5
    uv = patch_uv(rect, 1 - s if flip else s, v)
    relief = 0
    if RELIEF is not None:
        x = np.clip((uv[..., 0] * SCAN).astype(int), 0, SCAN - 1)
        y = np.clip(((1 - uv[..., 1]) * SCAN).astype(int), 0, SCAN - 1)
        relief = RELIEF[y, x]
        relief = (relief - np.median(relief)) * .16
    f = rng.random(4) * 6
    lump = .012 * np.sin(s * w * 7 + f[0]) * np.sin(v * t * 13 + f[1]) + .007 * np.sin(s * w * 19 + f[2] + v * 3) * np.sin(v * t * 23 + f[3])
    tilt = rng.normal(0, .012) * (2 * s - 1) + rng.normal(0, .012) * (2 * v - 1)
    face = out + swell * (rng.uniform(.0, .028) + .012 + lump + tilt) + np.clip(relief, -.03, .03)
    o = (face + depth) * round_ - depth
    grid("stone", place(u0 + s * w + du, h0 + v * t + dh, o), uv, np.asarray(tone) * (.74 + .26 * round_ ** 1.5)[..., None])


def courses(low, high, big, small, foot=0.0):
    """Heights of the courses: big at the foot, small above."""
    h, out = low, [low]
    while h < high - small * .6:
        k = min(1, (h - low) / max(foot, .01))
        h += (big * (1 - k) + small * k) * rng.uniform(.82, 1.2)
        out.append(h)
    out = np.array(out)
    return low + (out - low) * (high - low) / (out[-1] - low)


def split(length, mean):
    parts = [rng.choice((.55, .8, 1, 1.25, 1.6), p=(.12, .24, .3, .22, .12)) * rng.uniform(.9, 1.1) for _ in range(max(1, round(length / mean)))]
    return np.concatenate([[0], np.cumsum(parts)]) * length / sum(parts)


GAP = .012  # Width of a joint.


def round_wall(body, low=0.0, high=None, big=.46, small=.29, foot=1.3, hidden=(), mean=2.0):
    high = high or body.high
    holes = HOLES.get(body.name, [])
    hs = courses(low, high, big, small, foot)
    for h0, h1 in zip(hs, hs[1:]):
        mid, r = (h0 + h1) / 2, float(body.r((h0 + h1) / 2))
        turn = 2 * math.pi * r
        cuts = sorted((math.radians(o[0]) * r % turn, max(half_width(o, x) for x in (h0 + .02, mid, h1 - .02))) for o in holes)
        cuts = [(c, w + .03) for c, w in cuts if w > 0]
        if cuts:
            ends = [(c + w, cuts[(i + 1) % len(cuts)][0] - cuts[(i + 1) % len(cuts)][1] + (turn if i + 1 == len(cuts) else 0)) for i, (c, w) in enumerate(cuts)]
        else:
            start = rng.random() * turn
            ends = [(start, start + turn)]
        place = lambda u, h, o: body.at(np.degrees(u / r), h, o)
        for start, stop in ends:
            if stop - start < .08:
                continue
            xs = start + split(stop - start, (h1 - h0) * mean)
            for u0, u1 in zip(xs, xs[1:]):
                corners = np.array([place(u, h, .0) for u in (u0, (u0 + u1) / 2, u1) for h in (h0, h1)])
                if any(o.inside(corners).all() and mid < o.high for o in hidden):
                    continue
                stone(place, u0 + GAP / 2, u1 - GAP / 2, h0 + GAP / 2, h1 - GAP / 2, weather(mid, high), out=.03 * math.exp(-mid / .35))
                STONES[body.name].append((math.degrees((u0 + u1) / 2 / r) % 360, mid))
    # What shows in the joints: old mortar, behind the stones.
    # Openings: cut the backing where a hole is.
    a, h = np.linspace(0, 360, 181), np.linspace(low, high, 41)
    A, H = np.meshgrid(a, h)
    co = body.at(A, H, -.055)
    r, c = A.shape
    i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)).ravel()
    ac, hc = (A[:-1, :-1] + 1).ravel(), (H[:-1, :-1] + (h[1] - h[0]) / 2).ravel()
    keep = np.ones(len(i), bool)
    for o in holes:
        near = np.abs((ac - o[0] + 180) % 360 - 180) * math.pi / 180 * body.r(hc)
        keep &= ~((hc > o[1]) & (hc < o[4]) & (near < o[2] + .02))
    no = np.stack([np.sin(np.radians(A)), -np.cos(np.radians(A)), np.zeros_like(A)], -1)
    add("mortar", co, no, np.stack([np.radians(A) * body.top, H], -1), np.where(H[..., None] < .5, (.78, .86, .60), (1.0, .97, .88)), np.stack([i, i + 1, i + c + 1, i + c], 1)[keep])


def frame_axes(body, a, h):
    """Along the wall to the right, up the wall, out of it."""
    x = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    up = body.at(a, h + .05) - body.at(a, h - .05)
    up /= np.linalg.norm(up)
    return np.stack([x, up, np.cross(x, up)])


def opening(body, hole, wide=.15, door=None, sill=True):
    """Dressed stones round an opening, its dark inside, and a door or bars."""
    a, low, half, spring, top = hole
    ax = frame_axes(body, a, (low + top) / 2)
    mid = body.at(a, (low + top) / 2)
    y0 = low - (low + top) / 2
    local = lambda x, y, z: mid + x * ax[0] + y * ax[1] + z * ax[2]
    pale = lambda: np.array((.98, .97, .92)) * rng.uniform(.82, 1.08)
    ys, yt = y0 + spring - low, y0 + top - low
    n = max(2, round((ys - y0) / .3))
    for s in (-1, 1):
        for k in range(n):
            t = (ys - y0) / n
            w = wide * (1.25 if k % 2 else 1)
            block("pale", local(s * (half + w / 2), y0 + (k + .5) * t, .0), ax, (w, t - .012, .30), .022, pale(), 4, .004, BLOCKS[rng.integers(len(BLOCKS))])
    m = max(3, int((half + yt - ys) * 2 / .2)) | 1
    if top - spring > .05:
        line = arch_line(hole, wide / 2)
        run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
        on = lambda d: np.array([np.interp(d, run, line[:, i]) for i in (0, 1)])
        long = run[-1] / m
        for k in range(m):
            p, t = on((k + .5) * long), on((k + .85) * long) - on((k + .15) * long)
            t /= np.linalg.norm(t)
            q = np.array((t[1], -t[0]))  # Out of the arch.
            key = k == m // 2
            block("pale", local(p[0], ys + p[1], .02 if key else 0), np.stack([q[1] * ax[0] - q[0] * ax[1], q[0] * ax[0] + q[1] * ax[1], ax[2]]),
                  (long * 1.04, wide * (1.3 if key else 1), .34 if key else .30), .022, pale(), 4, .004, BLOCKS[rng.integers(len(BLOCKS))])
    else:
        block("pale", local(0, yt + wide / 2, 0), ax, (2 * half + 2 * wide, wide, .3), .022, pale(), 4, .004, BLOCKS[0])
    if sill:
        block("pale", local(0, y0 - .06, .05), ax, (2 * half + 2.6 * wide, .13, .36), .025, pale(), 4, .004, BLOCKS[1])
    deep = -.24
    out = [(-half - .05, y0 - .05), (half + .05, y0 - .05)] + [(x, ys + y) for x, y in arch_line(hole, .05, 14)]
    if door != "arch":
        c = len(out)
        pts = np.array([local(x, y, deep) for x, y in out] + [local(0, (y0 + ys) / 2, deep)])
        add("dark", pts, np.broadcast_to(ax[2], pts.shape), np.zeros((c + 1, 2)), (1, 1, 1), [(i, (i + 1) % c, c, c) for i in range(c)])
    if door == "planks":
        k = max(4, round(2 * half / .17))
        for i in range(k):
            x = -half + (i + .5) * 2 * half / k
            t = ys + np.interp(-x, -arch_line(hole, .02)[:, 0], arch_line(hole, .02)[:, 1])
            block("wood", local(x, (y0 + t) / 2, -.13 + rng.uniform(-.006, .006)), np.stack([ax[1], -ax[0], ax[2]]), (t - y0, 2 * half / k - .012, .07), .012, np.ones(3) * rng.uniform(.75, 1.05), 5)
        for y in (y0 + .22, ys - .02):
            block("band", local(0, y, -.055), ax, (2 * half, .09, .035), .01, n=2)
            for x in np.linspace(-half + .1, half - .1, 5):
                rivet(local(x, y, -.056), ax[2], .024)
        rivet(local(half - .13, (y0 + ys) / 2 + .1, -.07), ax[2], .05, "iron")
    return local, ax


# ---------------------------------------------------------------- iron
def lathe(mat, x, y, profile, n=96, tone=(1, 1, 1), scale=.5, dent=0.0, start=0.0):
    """Turn a profile [(radius, height)], listed from the lower outside upwards, round an axis."""
    p = np.asarray(profile, float)
    a = np.linspace(0, 2 * np.pi, n + 1) + math.radians(start)
    r = p[:, 0][:, None] * np.ones(n + 1)
    f = rng.random(3) * 6
    if dent:  # Hammered plates: broad dents that close on themselves.
        l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])[:, None]
        r = r * (1 + dent * (np.sin(a * 7 + f[0] + l * 3) * np.sin(l * 5 + f[1]) + .6 * np.sin(a * 17 + f[2] - l * 6)))
    co = np.stack([x + r * np.sin(a), y - r * np.cos(a), p[:, 1][:, None] * np.ones(n + 1)], -1)
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])[:, None]
    mean = max(.3, p[:, 0].max())
    turns = max(1, round(2 * np.pi * mean * scale))
    uv = np.stack(np.broadcast_arrays((a - a[0]) / 2 / np.pi * turns, l * scale), -1)
    grid(mat, co, uv, tone, close=True)


def hoop(x, y, z, r, tall=.17, thick=.06, mat="band", rivets=0, size=.035):
    b = .015
    lathe(mat, x, y, [(r - .1, z - tall / 2), (r + thick - b, z - tall / 2), (r + thick, z - tall / 2 + b), (r + thick, z + tall / 2 - b), (r + thick - b, z + tall / 2), (r - .1, z + tall / 2)], 96)
    for a in np.linspace(0, 2 * np.pi, rivets, endpoint=False):
        n = np.array((math.sin(a), -math.cos(a), 0))
        rivet(np.array((x, y, z)) + n * (r + thick), n, size)


def rib(points, normals, wide, thick, mat="band", every=.0, size=.03):
    """A strap along a line of points, with rivets."""
    p, n = np.asarray(points, float), np.asarray(normals, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    s = np.cross(t, n)
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    b = min(.014, thick / 3)
    outline = [(-wide / 2, -.03), (-wide / 2, thick - b), (-wide / 2 + b, thick), (wide / 2 - b, thick), (wide / 2, thick - b), (wide / 2, -.03)]
    # Each side alone, so that the edges stay sharp.
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    for (a0, h0), (a1, h1) in zip(outline, outline[1:]):
        co = np.stack([p + s * a0 + n * h0, p + s * a1 + n * h1], 1)
        grid(mat, co, np.stack([np.array([[a0, a1]] * len(p)) * .5 + .2, np.stack([l, l], 1) * .5], -1))
    if every:
        for d in np.arange(every / 2, l[-1], every):
            i = min(np.searchsorted(l, d), len(p) - 1)
            f = 0 if i == 0 else (d - l[i - 1]) / (l[i] - l[i - 1])
            q = p[i - 1] * (1 - f) + p[i] * f if i else p[0]
            rivet(q + n[i] * thick, n[i], size)


def dome(x, y, z, r, squash, ribs=8, crown=.22, rings=(), brackets=0, rim=.16, start=0.0):
    f = np.linspace(0, np.pi / 2, 25)
    prof = np.stack([r * np.cos(f), z + r * squash * np.sin(f)], 1)
    prof[-1, 0] = .004
    lathe("iron", x, y, prof, 144, scale=.42, dent=.0035)
    def meridian(a, f0, f1, k=22):
        g = np.linspace(f0, f1, k)
        d = np.array((math.sin(a), -math.cos(a), 0))
        p = np.array((x, y, z)) + r * (np.cos(g)[:, None] * d + squash * np.sin(g)[:, None] * np.array((0, 0, 1)))
        n = np.cos(g)[:, None] * d * squash + np.sin(g)[:, None] * np.array((0, 0, 1))
        return p, n / np.linalg.norm(n, axis=1, keepdims=True)
    end = math.acos(min(.95, crown))
    for i in range(ribs):
        p, n = meridian(2 * np.pi * i / ribs + math.radians(start), .02, end)
        rib(p, n, .055 + r * .022, .03 + r * .006, every=.30, size=.018 + r * .005)
        p, n = meridian(2 * np.pi * (i + .5) / ribs + math.radians(start), .06, end)  # A thin seam between ribs.
        rib(p, n, .02, .010, "iron")
    for g in [*rings, end]:  # Rings: lines of latitude; the last closes the crown.
        g0 = np.linspace(g - .035, g + .035, 4)
        rr, zz = r * np.cos(g0), z + r * squash * np.sin(g0)
        lathe("band", x, y, [(rr[0], zz[0]), (rr[0] + .035, zz[0] + .025), (rr[-1] + .03, zz[-1] + .035), (rr[-1], zz[-1])], 96)
        m = max(8, int(2 * np.pi * r * math.cos(g) / .33))
        for a in np.arange(m) * 2 * np.pi / m:
            p, n = meridian(a + .05, g, g + .01, 2)
            rivet(p[0] + n[0] * .034, n[0], .016 + r * .005)
    hoop(x, y, z - rim * .2, r, rim, .07, rivets=int(2 * np.pi * r / .3), size=.028)
    lathe("iron", x, y, [(r * .72, z - rim * .7), (r + .03, z - rim * .7)], 96, tone=(.35, .35, .36))
    for a in np.arange(brackets) * 2 * np.pi / max(1, brackets):
        d = np.array((math.sin(a), -math.cos(a), 0))
        side = np.array((math.cos(a), math.sin(a), 0))
        block("band", np.array((x, y, z - rim - .12)) + d * (r - .06), np.stack([side, d, (0, 0, 1)]), (.11, .2, .26), .015)


# ---------------------------------------------------------------- the building
def ring_place(sign, foot):
    """The outer (+1) or inner (-1) face of the ring wall; u runs to the right for who looks at it."""
    def place(u, h, o):
        k = np.clip(np.asarray(h) / 2.1, 0, 1)
        r = 11.3 + sign * ((.85 if foot else .66) - .06 * k + o)
        a = sign * u / 11.3
        return np.stack(np.broadcast_arrays(r * np.sin(a), -r * np.cos(a), np.asarray(h, float)), -1)
    return place


EDGE = 16.5  # The ring wall stops at the gatehouse, degrees from the front.


def ring_wall():
    length0, length1 = math.radians(EDGE) * 11.3, math.radians(360 - EDGE) * 11.3
    for sign in (1, -1):
        lo, hi = (length0, length1) if sign > 0 else (-length1, -length0)
        for foot, hs in ((True, courses(0, .82, .42, .40)), (False, courses(.80, 2.1, .25, .23))):
            place = ring_place(sign, foot)
            for h0, h1 in zip(hs, hs[1:]):
                xs = lo + split(hi - lo, (h1 - h0) * (1.55 if foot else 2.2))
                for u0, u1 in zip(xs, xs[1:]):
                    stone(place, u0 + GAP / 2, u1 - GAP / 2, h0 + GAP / 2, h1 - GAP / 2, weather((h0 + h1) / 2, 2.15), swell=1.5 if foot else 1.0, step=.075 if foot else .062)
                    STONES["ring outside" if sign > 0 else "ring inside"].append((math.degrees(sign * (u0 + u1) / 2 / 11.3), (h0 + h1) / 2))
            u, h = np.meshgrid(np.linspace(lo, hi, 241), np.linspace(0 if foot else .78, hs[-1], 5))
            grid("mortar", place(u, h, -.055), np.stack([u, h], -1), (.88, .90, .72))
        # The step on top of the big stones.
        u, k = np.meshgrid(np.linspace(lo, hi, 241), np.linspace(0, 1, 3))
        r = 11.3 + sign * (.82 - .30 * k)
        a = sign * u / 11.3
        grid("mortar", np.stack([r * np.sin(a), -r * np.cos(a), .80 + .03 * k], -1), np.stack([u, k * .3], -1), (.85, .95, .62))
    # Iron cap in plates, a strap on each joint, every fourth strap goes down the wall.
    N = 40
    for i in range(N):
        a0, a1 = (math.radians(EDGE + (360 - 2 * EDGE) * (i + t) / N) for t in (0, 1))
        a = np.linspace(a0 + .0006, a1 - .0006, 9)
        lift = rng.uniform(-.008, .012)
        sec = [(-.74, 2.06), (-.76, 2.12), (-.76, 2.27), (-.73, 2.31), (-.36, 2.345), (0, 2.355), (.36, 2.345), (.73, 2.31), (.76, 2.27), (.76, 2.12), (.74, 2.06)]
        l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(sec), axis=0).T))])
        off = rng.random(2)
        tone = np.ones(3) * rng.uniform(.82, 1.1)
        for j in range(len(sec) - 1):
            (d0, z0), (d1, z1) = sec[j], sec[j + 1]
            co = np.array([[((11.3 + d) * math.sin(b), -(11.3 + d) * math.cos(b), z + lift + .006 * math.sin(b * 190 + d * 6)) for b in a] for d, z in ((d1, z1), (d0, z0))])
            uv = np.stack(np.meshgrid(a * 11.3 * .42, np.array((l[j + 1], l[j])) * .42), -1) + off
            grid("iron", co, uv, tone)
        big = i % 4 == 0
        b = a0
        d, side = np.array((math.sin(b), -math.cos(b), 0)), np.array((math.cos(b), math.sin(b), 0))
        w, up = (.36, .09) if big else (.13, .035)
        for (d0, z0), (d1, z1) in zip(sec[2:8], sec[3:9]):
            p, q = d * (11.3 + d0) + (0, 0, z0 + up / 2 - .01), d * (11.3 + d1) + (0, 0, z1 + up / 2 - .01)
            t = (q - p) / np.linalg.norm(q - p)
            block("band", (p + q) / 2, np.stack([side, t, np.cross(side, t)]), (w, np.linalg.norm(q - p) + .02, up), .012, n=2)
        for s in (-1, 1):
            low = -.02 if big else 2.02
            deep = .16 if big else .05
            block("band", d * (11.3 + s * (.76 + deep / 2 + (.12 if big else 0) * 0)) + (0, 0, (low + 2.36) / 2), np.stack([side, d, (0, 0, 1)]), (w, deep + (.18 if big else 0), 2.36 - low), .014, n=2)
            for z in ((.3, 1.05, 1.75, 2.2) if big else (2.18,)):
                for k in ((-.1, .1) if big else (0,)):
                    rivet(d * (11.3 + s * (.76 + deep + (.09 if big else 0))) + side * k + (0, 0, z), s * d, .04 if big else .028)
        if big:
            for t in (-.5, 0, .5):
                rivet(d * (11.3 + t) + (0, 0, 2.355 + up - .012), (0, 0, 1), .045)


def slate_roof():
    r0, z0, r1, z1 = 4.92, 7.02, 2.3, 7.98
    rows = 11
    for k in range(rows):
        t0, t1 = k / rows, (k + 1.35) / rows
        ra, za, rb, zb = r0 + (r1 - r0) * t0, z0 + (z1 - z0) * t0, r0 + (r1 - r0) * min(1, t1), z0 + (z1 - z0) * min(1, t1)
        n = round(2 * math.pi * ra / .35)
        shift = rng.random()
        for i in range(n):
            a = 2 * math.pi * (i + shift) / n
            d, side = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
            up = d * (rb - ra) + (0, 0, zb - za)
            up /= np.linalg.norm(up)
            no = np.cross(side, up)
            w = 2 * math.pi * ra / n * rng.uniform(.93, .985)
            long = math.hypot(rb - ra, zb - za)
            tilt = no * .028
            shade = rng.uniform(.55, 1.25) * np.array((.98, 1.0, 1.06)) * (1 + .15 * rng.normal(size=3) * (.5, .2, .5))
            if rng.random() < .1:
                shade = shade * (1.0, 1.05, .78)
            p = d * (ra + rb) / 2 + (0, KY, (za + zb) / 2) + no * (.045 + rng.uniform(-.008, .012)) - up * rng.uniform(0, .025)
            y = up - tilt / long * 2
            y /= np.linalg.norm(y)
            s = np.cross(y, no)
            turn = rng.normal(0, .02)
            s, y = s * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - s * math.sin(turn)
            block("slate", p, np.stack([s, y, np.cross(s, y)]), (w, long, .035), .008, shade, 2, .0, SLATES[rng.integers(len(SLATES))])
    lathe("mortar", 0, KY, [(3.9, 6.95), (r0 - .05, 7.0), (r1, z1)], 96, (.25, .25, .27))
    for i in range(12):
        a = 2 * math.pi * i / 12
        d = np.array((math.sin(a), -math.cos(a), 0))
        t = np.linspace(-.01, 1, 14)[:, None]
        p = d * (r0 + (r1 - r0) * t) + np.array((0, KY, z0)) + np.array((0, 0, z1 - z0)) * t
        n = d * (z1 - z0) + np.array((0, 0, r0 - r1))
        n = n / np.linalg.norm(n)
        rib(p + n * .06, np.broadcast_to(n, p.shape), .17, .075, every=.42, size=.036)
    hoop(0, KY, 7.02, 4.9, .17, .08, rivets=72, size=.034)
    hoop(0, KY, 8.02, 2.36, .16, .09, rivets=36, size=.03)


def timber_band():
    """The wooden gallery under the roof: boards, iron rings and brackets."""
    n = 64
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        d, side = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        block("wood", d * 4.22 + (0, KY, 6.5), np.stack([(0, 0, 1), -side, d]), (.92, 2 * math.pi * 4.22 / n - .015, .1), .012, np.ones(3) * rng.uniform(.7, 1.05), 4)
    hoop(0, KY, 6.1, 4.26, .15, .07, rivets=64)
    hoop(0, KY, 6.72, 4.26, .12, .06, rivets=64)
    lathe("dark", 0, KY, [(3.6, 6.02), (4.2, 6.03)], 64)
    for i in range(24):
        a = 2 * math.pi * i / 24
        d, side = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        ax = np.stack([side, d, (0, 0, 1)])
        block("band", d * 4.40 + (0, KY, 6.42), ax, (.13, .13, 1.0), .02)
        block("band", d * 4.24 + (0, KY, 5.88), ax, (.15, .42, .2), .025)
        k = np.array((0, .72, .7)) @ ax
        k /= np.linalg.norm(k)
        block("band", d * 4.62 + (0, KY, 6.78), np.stack([side, k, np.cross(side, k)]), (.11, .55, .11), .015)


def chimney(x, y, z, r, tall, lip):
    lathe("iron", x, y, [(r * 1.35, z - .1), (r * 1.12, z + .12), (r, z + .3), (r * .82, z + tall), (r * .82 + .01, z + tall + .01)], 48, (.75, .72, .70), dent=.003)
    hoop(x, y, z + .02, r * 1.26, .13, .05, rivets=16)
    hoop(x, y, z + tall * .62, r * .87, .1, .045, rivets=14)
    t = z + tall
    lathe("band", x, y, [(r * .8, t - .02), (r * .82 + lip, t + .02), (r * .82 + lip, t + .15), (r * .82 + lip - .03, t + .19), (r * .72, t + .19), (r * .66, t + .15), (r * .66, t - .7)], 48)
    lathe("dark", x, y, [(r * .7, t - .45), (.01, t - .45)], 32)


def gatehouse():
    R, zc, yf, yb = 1.72, 1.66, -12.12, -9.95
    half, spring = 1.2, 1.42
    for y, s in ((yf + .16, 1), (yb - .16, -1)):
        place = lambda u, h, o, y=y, s=s: np.stack(np.broadcast_arrays(s * u, np.asarray(y - s * o, float), np.asarray(h, float)), -1)
        hs = courses(0, 3.3, .36, .25, .8)
        for h0, h1 in zip(hs, hs[1:]):
            m = (h0 + h1) / 2
            edge = R - .05 if m < zc else math.sqrt(max(0, (R - .05) ** 2 - (m - zc) ** 2))
            hole = half + .16 if m < spring else (half + .16) * math.sqrt(max(0, 1 - ((m - spring) / (half + .16)) ** 2))
            for a, b in (((-edge, -hole), (hole, edge)) if hole > 0 else ((-edge, edge),)):
                if b - a > .1:
                    xs = a + split(b - a, (h1 - h0) * 1.9)
                    for u0, u1 in zip(xs, xs[1:]):
                        stone(place, u0 + GAP / 2, u1 - GAP / 2, h0 + GAP / 2, h1 - GAP / 2, weather(m, 3.6))
                        STONES["gate wall"].append((0, m))
        # Dressed arch.
        ax = np.array(((s, 0, 0), (0, 0, 1), (0, -s, 0)), float)
        pale = lambda: np.array((.98, .97, .92)) * rng.uniform(.8, 1.08)
        for e in (-1, 1):
            for k in range(4):
                t = spring / 4
                block("pale", np.array((e * (half + .13), y - s * .02, (k + .5) * t)), ax, (.28 if k % 2 else .34, t - .014, .42), .028, pale(), 4, .006, BLOCKS[rng.integers(len(BLOCKS))])
        for k in range(13):
            f = math.pi * (k + .5) / 13
            c, z = math.cos(f), math.sin(f)
            key = k == 6
            block("pale", np.array((s * c * (half + .15), y - s * (.07 if key else .02), spring + z * (half + .15 + (.05 if key else 0)))), np.stack([z * ax[0] - c * ax[1], c * ax[0] + z * ax[1], ax[2]]),
                  (.345, .42 if key else .32, .44), .028, pale(), 4, .006, BLOCKS[rng.integers(len(BLOCKS))])
    # Vault and sides of the passage.
    f = np.linspace(0, np.pi, 25)
    out = [(half + .02, z) for z in (0, .5, 1.0)] + [((half + .02) * math.cos(t), spring + (half + .02) * math.sin(t)) for t in f] + [(-half - .02, z) for z in (1.0, .5, 0)]
    co = np.array([[(x, y, z) for x, z in out] for y in (yb - .3, yf + .35)])
    grid("mortar", co, np.stack(np.meshgrid(np.linspace(0, 6, len(out)), (0, 2)), -1), (.5, .5, .46))
    # Riveted hood.
    f = np.linspace(-.12, np.pi + .12, 49)
    for y0, y1 in zip(np.linspace(yf - .1, yb + .1, 4), np.linspace(yf - .1, yb + .1, 4)[1:]):
        co = np.array([[(-(R + .06) * math.cos(t), y, zc + (R + .06) * math.sin(t)) for y in np.linspace(y0, y1, 6)] for t in f])
        grid("iron", co[::-1], np.stack(np.meshgrid(np.linspace(y0, y1, 6) * .42, f * R * .42), -1)[::-1], np.ones(3) * rng.uniform(.85, 1.08))
    for y in np.linspace(yf - .04, yb + .04, 4):
        g = np.linspace(-.1, np.pi + .1, 41)
        n = np.stack([-np.cos(g), 0 * g, np.sin(g)], 1)
        rib(n * (R + .06) + (0, y, zc), n, .15, .05, every=.36, size=.036)
    for y, s in ((yf - .1, -1), (yb + .1, 1)):  # The front edge has a thickness.
        co = np.array([[(-r * math.cos(t) * -s, y, zc + r * math.sin(t)) for t in f] for r in (R - .16, R + .06)])
        grid("band", co, np.stack(np.meshgrid(f, (0, .1)), -1), (.8, .8, .8))
    # Portcullis, half raised in no picture: closed to knee height, as in the front view.
    y = yf + .75
    for x in np.linspace(-1.05, 1.05, 8):
        top = spring + math.sqrt(max(0, half ** 2 - x ** 2))
        block("band", np.array((x, y, (.22 + top) / 2)), np.eye(3), (.075, .07, top - .22), .012, (.62, .62, .66), 2)
        lathe("band", x, y, [(.004, .02), (.045, .24), (.004, .245)], 6)
    for z in np.arange(.5, 2.6, .3):
        w = half if z < spring else math.sqrt(max(0, half ** 2 - (z - spring) ** 2))
        block("band", np.array((0, y - .03, z)), np.eye(3), (2 * w, .05, .07), .01, (.62, .62, .66), 2)
        for x in np.linspace(-1.05, 1.05, 8):
            if abs(x) < w:
                rivet((x, y - .055, z), (0, -1, 0), .025)


def banner(p, ax, w, tall):
    n, m = 9, 21
    s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m))
    fold = .035 * np.sin(s * 9 + 1) * (1 - .6 * t) + .02 * np.sin(t * 7 + s * 3)
    low = np.where(t < .02, .06 * np.sin(s * 23) + .05 * np.sin(s * 9 + 2), 0)
    for side in (1, -1):
        co = p + ((s - .5) * w)[..., None] * ax[0] + ((t - 1) * tall + low)[..., None] * ax[1] + (fold + side * .004)[..., None] * ax[2]
        uv = np.stack([s, t], -1)
        grid("cloth", co if side > 0 else co[:, ::-1], uv if side > 0 else uv[:, ::-1])
    block("band", p + .03 * ax[1], ax, (w + .22, .07, .07), .025)
    for e in (-1, 1):
        rivet(p + e * (w / 2 + .11) * ax[0] + .03 * ax[1], e * ax[0], .055)


def yard():
    """Work of the forge, as in the approved concept."""
    ax = np.eye(3)
    turn = lambda d: np.array(((math.cos(math.radians(d)), math.sin(math.radians(d)), 0), (-math.sin(math.radians(d)), math.cos(math.radians(d)), 0), (0, 0, 1)))
    for x, y, d in ((-3.6, -6.6, 20), (-5.6, -7.2, -30)):  # Anvils on a stump.
        t = turn(d)
        block("wood", np.array((x, y, .22)), t, (.62, .5, .44), .05, (.7, .65, .6), rough=.01)
        block("iron", np.array((x, y, .52)), t, (.42, .30, .18), .03, (.6, .6, .62))
        block("iron", np.array((x, y, .70)), t, (.92, .30, .2), .04, (.8, .8, .84))
        block("iron", np.array((x, y, .72)) + t[0] * .55, t, (.4, .16, .13), .06, (.8, .8, .84))
    for _ in range(170):  # Coal.
        r, a = .75 * math.sqrt(rng.random()), rng.random() * 6.28
        q, _r = np.linalg.qr(rng.normal(size=(3, 3)))
        q[0] *= np.sign(np.linalg.det(q))
        block("dark", np.array((-3.35 + r * math.cos(a), -3.9 + r * math.sin(a) * .8, .08 + .42 * (1 - r / .75) * rng.random() + .05)), q, rng.uniform(.13, .27, 3), .03, (1, 1, 1), 2)

    def crate(x, y, z, s, d):
        t = turn(d)
        block("wood", np.array((x, y, z + s / 2)), t, (s * .92, s * .92, s * .92), .01, (.62, .58, .54))
        for i in (-1, 1):
            for j in (-1, 1):
                block("wood", np.array((x, y, z + s / 2)) + t[0] * i * s * .46 + t[1] * j * s * .46, np.stack([t[2], t[0], t[1]]), (s, s * .14, s * .14), .01, (.9, .85, .8))
                block("wood", np.array((x, y, z + s / 2 + j * s * .44)) + t[1] * i * s * .47, t, (s, s * .08, s * .13), .01, (.95, .9, .85))
                block("wood", np.array((x, y, z + s / 2 + j * s * .44)) + t[0] * i * s * .47, np.stack([t[1], -t[0], t[2]]), (s, s * .08, s * .13), .01, (.95, .9, .85))
    for c in ((-2.35, -4.4, 0, .6, 8), (-2.3, -5.05, 0, .5, 30), (2.0, -4.75, 0, .6, 15), (8.9, -3.2, 0, .6, -20), (8.95, -3.9, 0, .5, 10), (-7.4, -5.3, 0, .55, 35), (-6.8, -5.0, 0, .5, 5)):
        crate(*c)
    for k, (row, n) in enumerate(((0, 6), (1, 5), (2, 3))):  # Iron bars.
        for i in range(n):
            block("iron", np.array((2.95 + i * .17 + row * .085, -4.35, .09 + row * .15)), turn(8), (.13, 1.25, .13), .02, (.62, .62, .66))
    for x, y, z, d in ((8.0, -5.3, 0, 12), (8.65, -5.2, 0, -8), (8.3, -5.9, 0, 5), (8.3, -5.35, .36, 20), (-6.2, -5.9, 0, 10), (-6.85, -6.1, 0, -15)):  # Cut stone.
        block("pale", np.array((x, y, z + .18)), turn(d), (.56, .42, .35), .03, np.ones(3) * rng.uniform(.85, 1.05), 5, .006, BLOCKS[rng.integers(len(BLOCKS))])


def ground():
    a, r = np.meshgrid(np.linspace(0, 2 * np.pi, 161), np.linspace(10.75, .01, 60))
    z = .015 + .022 * np.sin(r * 3 + np.sin(a * 5)) * np.sin(a * 9 + r) + .015 * np.sin(r * 9 + a * 13)
    co = np.stack([r * np.sin(a), -r * np.cos(a), z], -1)
    tone = np.broadcast_to((1.0, .95, .88), co.shape) * (1 - .38 * np.exp(-(10.6 - r) / .5))[..., None]
    grid("mud", co, co[..., :2] / 3, tone, close=True)
    x, y = np.meshgrid(np.linspace(-1.3, 1.3, 9), np.linspace(-12.1, -9.9, 12))
    grid("mud", np.stack([x, y, .02 + 0 * x], -1), np.stack([x, y], -1) / 3, (.9, .85, .78))


def build(relief=None):
    global RELIEF
    RELIEF = relief
    MESH.clear()
    STONES.clear()
    round_wall(KEEP, hidden=(WEST, EAST, PORCH))
    for b in (WEST, EAST, PORCH):
        round_wall(b, small=.27, hidden=(KEEP,), foot=1.0)
    for b in (FORGE, HOME):
        round_wall(b, small=.26, big=.38, foot=.7, hidden=(KEEP, WEST, EAST))
    for b in GATES:
        round_wall(b, small=.27, foot=1.1)
    round_wall(DRUM, 7.85, 9.08, .2, .2)
    for b in (KEEP, WEST, EAST, *GATES):
        for h in HOLES[b.name]:
            if not any(o is not b and o.inside(b.at(h[0], h[3], .1)) for o in YARD):
                opening(b, h, .12)
    opening(PORCH, HOLES["gate tower"][0], .19, "planks", sill=False)
    opening(PORCH, HOLES["gate tower"][1], .11)
    for h in HOLES["drum"]:
        opening(DRUM, h, .08, sill=False)
    opening(HOME, HOLES["quarters"][0], .18, "planks", sill=False)
    local, ax = opening(FORGE, HOLES["forge"][0], .22, sill=False)
    for i in range(5):  # The hearth stone, in five pieces.
        block("pale", local((i - 2) * .46, -.68, .2), ax, (.45, .2, .75), .03, np.ones(3) * rng.uniform(.6, .8), 5, .006, BLOCKS[i])
    for _ in range(90):  # Embers in the fire.
        q, _r = np.linalg.qr(rng.normal(size=(3, 3)))
        q[0] *= np.sign(np.linalg.det(q))
        block("ember", local(rng.uniform(-.7, .7), -.56 + rng.random() * .22, rng.uniform(-.2, .2)), q, rng.uniform(.09, .2, 3), .025, np.ones(3) * rng.uniform(.4, 1), 2)
    block("pale", np.array((0, -4.62, .06)), np.eye(3), (1.7, .7, .14), .03, (.9, .9, .86), 5, .005, BLOCKS[3])
    timber_band()
    slate_roof()
    dome(0, KY, 9.1, 2.4, .57, 12, .36, brackets=0, rim=.2, start=15)
    dome(-5.0, 3.6, 5.62, 1.82, .82, 8, .16, brackets=12)
    dome(5.0, 3.6, 4.92, 1.82, .82, 8, .16, brackets=12)
    dome(0, -2.7, 5.02, 1.3, .8, 8, .16, brackets=10)
    dome(-6.6, -1.5, 2.36, 2.35, .72, 12, .33, rings=(.62,), brackets=14, rim=.18)
    dome(6.6, -1.5, 2.16, 2.25, .64, 8, .16, rings=(.62,), brackets=14, rim=.18)
    for s in (-1, 1):
        dome(s * 2.7, -11.0, 3.5, 1.44, .56, 8, .2, brackets=10)
        hoop(s * 2.7, -11.0, 1.62, float(GATES[0].r(1.62)) + .05, .15, .05, rivets=30)
    for b, z in ((WEST, 3.0), (EAST, 2.6)):
        hoop(b.x, b.y, z, float(b.r(z)) + .05, .16, .05, rivets=36)
    chimney(-6.6, -1.5, 3.95, .78, 2.2, .1)
    chimney(6.9, -1.2, 3.45, .29, .75, .05)
    ring_wall()
    gatehouse()
    ground()
    for b, a, top, low, w in ((GATES[0], 0, 1.72, .5, .95), (GATES[1], 0, 1.72, .5, .95), (KEEP, 48, 5.6, 3.1, 1.05)):
        p, q = b.at(a, top, .14), b.at(a, low, .16)
        ax = frame_axes(b, a, top)
        ax[1] = (p - q) / np.linalg.norm(p - q)
        ax[2] = np.cross(ax[0], ax[1])
        banner(p, ax, w, float(np.linalg.norm(p - q)))
    yard()
    return MESH
