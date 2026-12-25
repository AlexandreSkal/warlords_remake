"""The high detail Citadel, level 1, stone by stone (T300). Metres, front -Y, up +Z, ground at 0.

Places and sizes are those of art/concepts/dwarves/citadel/fortress/levels.py, checked against
views/body v005. Every stone is a piece with its own outline, bulge and worn edges (T315: laid as in the
concept). Plain numpy; make_high.py turns the result into a model.
Angles in degrees: 0 is the front, + towards +X.
"""
import math
from collections import defaultdict

import numpy as np

SCAN = 2048
# Flat stones of grey_stone_path, used for the slates.
SLATES = [(760, 420, 1130, 760), (720, 760, 1190, 1080), (60, 60, 280, 380), (330, 230, 640, 420), (1430, 60, 1830, 330),
          (1180, 300, 1500, 520), (730, 1190, 1050, 1500), (1080, 1190, 1290, 1560), (80, 1700, 380, 1960), (1640, 180, 1880, 440)]
rng = np.random.default_rng(300)
MESH = defaultdict(lambda: {"co": [], "no": [], "uv": [], "tone": [], "quad": [], "who": [], "n": 0})
WHO = ""  # The wall being built, noted with each of its pieces.
BEDS = {}  # Wall name -> heights of its courses: the stages of light_shape.py end on one of them.
BURIED = None  # A name: stones hidden inside another wall go to that material, for the stages. They change no other stone.
STONES = defaultdict(list)  # Wall name -> (angle, height, half width) of its stones, for verify_high.py.


def add(mat, co, no, uv, tone, quads):
    m = MESH[mat]
    co = np.asarray(co, np.float32).reshape(-1, 3)
    m["co"].append(co)
    m["no"].append(np.asarray(no, np.float32).reshape(-1, 3))
    m["uv"].append(np.asarray(uv, np.float32).reshape(-1, 2))
    m["tone"].append(np.broadcast_to(np.asarray(tone, np.float32), co.shape) if np.ndim(tone) < 2 else np.asarray(tone, np.float32).reshape(-1, 3))
    m["quad"].append(np.asarray(quads) + m["n"])
    m["who"].append(WHO)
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
    if mat == "pale":  # Dressed stone is smooth in the concept; the picture is two metres wide.
        rough *= .5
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
GAP = .007  # Width of a joint.
JOINT = .021  # Its depth: the stones lie flush, as in the concept (owner, 2026-12-24).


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
KEEP = Body("keep", 0, KY, 5.65, 4.12, 5.7)
WEST, EAST = Body("west tower", -5.0, 3.6, 2.42, 1.68, 5.6), Body("east tower", 5.0, 3.6, 2.42, 1.68, 4.9)
PORCH = Body("gate tower", 0, -2.7, 1.72, 1.2, 5.0)
FORGE, HOME = Body("forge", -6.6, -1.5, 2.62, 2.1, 2.35), Body("quarters", 6.6, -1.5, 2.5, 2.0, 2.15)
GATES = [Body(f"gatehouse {s}", s * 2.7, -11.0, 1.78, 1.32, 3.5) for s in (-1, 1)]
DRUM = Body("drum", 0, KY, 2.36, 2.36, 9.36)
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
    "drum": [(30 * k, 8.52, .13, 8.80, 8.93) for k in range(12)],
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


def weather(h, high):
    """Tone of a stone: its age, grey, tan or olive, moss at the foot, soot under the eaves."""
    hue = np.array(((1.03, 1.0, .96), (.97, 1.0, 1.05), (.98, 1.01, .90), (1.05, 1.0, .92)))[rng.choice(4, p=(.42, .26, .18, .14))]
    age = (.65 + .35 * hue) * np.clip(rng.normal(1.0, .15), .64, 1.30)
    damp = math.exp(-h / .45)
    k = damp * rng.uniform(.2, .7)
    age = age * (1 - k + k * np.array((.92, .95, .84))) * (1 - .18 * damp)
    return age * (1 - .22 * math.exp(-(high - h) / .3))


def stain(p):
    """Age of the whole wall: wide stains that run over the joints, so the stones read as one wall."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    wide = np.sin(x * 1.1 + 1.7 * np.sin(z * .9 + y * .5)) * np.sin(y * 1.3 + z * .8 + 2) + .6 * np.sin(x * 2.7 - y * 2.1 + z * 1.9 + np.sin(x * 1.7))
    run = np.sin(x * 9 + 2 * np.sin(y * 3)) * np.sin(y * 8 + 1.5 * np.sin(x * 4)) * (.6 + .4 * np.sin(z * 1.3 + x))
    moss = np.clip(np.sin(x * 1.9 + 2 * np.sin(y * 1.3 + z)) * np.sin(z * 2.1 + y * 1.1 + 1) - .45, 0, 1)[..., None]
    return (1 + .11 * wide + .05 * run)[..., None] * (1 - moss * np.array((.05, .02, .11)))


def bed_lines(hs, turn=None):
    """The beds between the courses. Laid by hand, they rise and fall with the stones; the first and last are level.
    With `turn`, the length of the circle at each bed, they take an angle in radians and meet at its ends."""
    lines = []
    for i, h in enumerate(hs):
        room = 0 if i in (0, len(hs) - 1) else min(h - hs[i - 1], hs[i + 1] - h)
        waves = []
        for long, part in ((.55, .035), (1.05, .055), (2.3, .075)):
            k = 2 * math.pi / (long * rng.uniform(.85, 1.15))
            if turn is not None:
                k = max(1, round(k * turn[i] / 2 / math.pi))
            waves.append((k, rng.random() * 6.28, room * part))
        lines.append(lambda u, h=h, waves=waves: h + sum(w * np.sin(np.asarray(u) * k + f) for k, f, w in waves))
    return lines


def lay_course(place, xs, low, high, tone, laid=None, **k):
    """The stones of one stretch of a course, between two beds. Neighbours share their slanted joint."""
    mean = float(high(xs[0]) - low(xs[0]))
    slant = np.concatenate([[0], rng.uniform(-1, 1, len(xs) - 2) * .07 * mean, [0]]) if len(xs) > 2 else np.zeros(2)
    for i in range(len(xs) - 1):
        u0, u1 = xs[i], xs[i + 1]
        sides = (u0 - slant[i], u0 + slant[i], u1 - slant[i + 1], u1 + slant[i + 1])
        if laid and not laid(u0, u1):
            if BURIED:
                state = rng.bit_generator.state
                stone(place, sides, low, high, tone(), **k, mat=BURIED)
                rng.bit_generator.state = state
            continue
        if mean > .24 and rng.random() < .10:  # Two thin stones instead of one.
            f = rng.uniform(.4, .6)
            cut = lambda u: low(u) + (high(u) - low(u)) * f
            m = [sides[0] + (sides[1] - sides[0]) * f, sides[2] + (sides[3] - sides[2]) * f]
            stone(place, (sides[0], m[0], sides[2], m[1]), low, cut, tone(), **k)
            stone(place, (m[0], sides[1], m[1], sides[3]), cut, high, tone(), **k)
        else:
            stone(place, sides, low, high, tone(), **k)


def stone(place, sides, low, high, tone, out=0.0, step=.052, depth=JOINT, swell=1.0, mat="stone"):
    """One stone on a wall: worn round at corners and edges, a little bulged, with a flat blow of the hammer or two.
    place(u, h, out) gives the point; sides: left at the bottom and top, right at the bottom and top."""
    l0, l1, r0, r1 = sides
    mid = (l0 + l1 + r0 + r1) / 4
    w, t = (r0 + r1 - l0 - l1) / 2 - GAP, float(high(mid) - low(mid)) - GAP
    nx, ny = max(6, int(w / step) + 2), max(6, int(t / step) + 2)
    ease = lambda n: .5 - .5 * np.cos(np.linspace(0, np.pi, n)) * (1 - .22 * np.sin(np.linspace(0, np.pi, n)))
    s, v = np.meshgrid(ease(nx), ease(ny))
    x, y = s * w, v * t
    # Round corners, each its own: the square of a corner becomes a quarter of a disc.
    for left in (0, 1):
        for foot in (0, 1):
            c = min(t * rng.uniform(.05, .24), w * .3)
            a, b = (s if left else 1 - s) * w, (v if foot else 1 - v) * t
            i, j = np.clip(1 - a / c, 0, 1), np.clip(1 - b / c, 0, 1)
            da, db = c * i * (1 - np.sqrt(1 - j * j / 2)), c * j * (1 - np.sqrt(1 - i * i / 2))
            x, y = x + (da if left else -da), y + (db if foot else -db)
    edge = np.minimum(np.minimum(s, 1 - s) * w, np.minimum(v, 1 - v) * t) / min(.034, t * .13)
    round_ = np.sqrt(np.clip(1 - np.clip(1 - edge, 0, 1) ** 2, 0, 1))
    f = rng.random(6) * 6.28
    lump = .0045 * np.sin(x * 8 + f[0] + 1.3 * np.sin(y * 6 + f[1])) * np.sin(y * 12 + f[2]) + .0022 * np.sin(x * 21 + f[3] + y * 6) * np.sin(y * 25 + f[4])
    bulge = .006 * (1 - (2 * s - 1) ** 2) * (1 - (2 * v - 1) ** 2)
    face = rng.uniform(0, .009) + lump + bulge + rng.normal(0, .004) * (2 * s - 1) + rng.normal(0, .004) * (2 * v - 1)
    for _ in range(rng.integers(0, 3)):
        g = rng.random() * 6.28
        face = face - np.clip((s - .5) * math.cos(g) + (v - .5) * math.sin(g) - rng.uniform(.12, .34), 0, .25) * .035
    o = (out + swell * face + depth) * round_ - depth
    q, z = (x + GAP / 2) / (w + GAP), (y + GAP / 2) / (t + GAP)
    u = (l0 + (l1 - l0) * z) * (1 - q) + (r0 + (r1 - r0) * z) * q
    p = place(u, low(u) + (high(u) - low(u)) * z, o)
    turn = rng.random() < .5
    uv = np.stack([-x if turn else x, y], -1) / 2 + rng.random(2)  # A picture is two metres wide.
    grid(mat, p, uv, np.asarray(tone) * (.88 + .12 * round_)[..., None] * stain(p))


def courses(low, high, big, small, foot=0.0):
    """Heights of the courses: big at the foot, small above, no two alike."""
    h, out = low, [low]
    while h < high - small * .6:
        k = min(1, (h - low) / max(foot, .01))
        h += (big * (1 - k) + small * k) * rng.uniform(.70, 1.30)
        out.append(h)
    out = np.array(out)
    return low + (out - low) * (high - low) / (out[-1] - low)


def split(length, mean):
    parts = [rng.choice((.55, .8, 1, 1.25, 1.65), p=(.16, .24, .26, .20, .14)) * rng.uniform(.88, 1.12) for _ in range(max(1, round(length / mean)))]
    return np.concatenate([[0], np.cumsum(parts)]) * length / sum(parts)


def round_wall(body, low=0.0, high=None, big=.46, small=.235, foot=1.2, hidden=(), mean=1.8, plinth=0.0):
    global WHO
    WHO = body.name
    high = high or body.high
    holes = HOLES.get(body.name, [])
    hs = BEDS[body.name] = courses(low, high, big, small, foot)
    rs = [float(body.r((a + b) / 2)) for a, b in zip(hs, hs[1:])]
    lines = bed_lines(hs, [2 * math.pi * float(body.r(h)) for h in hs])
    tall = []  # Stones two courses high: their angle and half their width.
    for i, (h0, h1) in enumerate(zip(hs, hs[1:])):
        mid, r = (h0 + h1) / 2, rs[i]
        turn = 2 * math.pi * r
        cuts = [(math.radians(o[0]) * r % turn, max(half_width(o, x) for x in (h0 - .02, h0 + .02, mid, h1 - .02, h1 + .02))) for o in holes]
        cuts = sorted([(c, w + .03) for c, w in cuts if w > 0] + [(a * r % turn, w * r) for a, w in tall])
        if cuts:
            ends = [(c + w, cuts[(k + 1) % len(cuts)][0] - cuts[(k + 1) % len(cuts)][1] + (turn if k + 1 == len(cuts) else 0)) for k, (c, w) in enumerate(cuts)]
        else:
            start = rng.random() * turn
            ends = [(start, start + turn)]
        tall = []
        place = lambda u, h, o: body.at(np.degrees(u / r), h, o)
        bed = lambda k: lambda u: lines[k](np.asarray(u) / r)
        near = lambda u, top: any(half_width(o, x) > 0 and abs((u / r - math.radians(o[0]) + math.pi) % (2 * math.pi) - math.pi) * r < o[2] + .75 for o in holes for x in np.linspace(mid, top, 6))
        step_out = .03 * math.exp(-mid / .35) + (.07 if mid < plinth else 0)

        def tone():
            if mid < plinth:  # Dressed grey stone at the foot of the forge.
                return np.array((.80, .84, .92)) * rng.uniform(.80, 1.0)
            return weather(mid, high)

        def laid(u0, u1):
            corners = np.array([place(u, h, .0) for u in (u0, (u0 + u1) / 2, u1) for h in (h0, h1)])
            if any(o.inside(corners).all() and mid < o.high for o in hidden):
                return False
            STONES[body.name].append((math.degrees((u0 + u1) / 2 / r) % 360, mid, (u1 - u0) / 2))
            return True
        for start, stop in ends:
            if stop - start < .08:
                continue
            xs = start + split(stop - start, (h1 - h0) * mean)
            runs, last = [], 0
            for k in range(1, len(xs) - 2):
                if (i + 2 < len(hs) and mid >= plinth and hs[i + 2] - h0 < .72 and xs[k + 1] - xs[k] > .30 and rng.random() < .07
                        and k > last and not near((xs[k] + xs[k + 1]) / 2, hs[i + 2])):
                    runs.append(xs[last:k + 1])
                    last = k + 1
                    u0, u1 = xs[k], xs[k + 1]
                    if laid(u0, u1):
                        STONES[body.name].append((math.degrees((u0 + u1) / 2 / r) % 360, (h1 + hs[i + 2]) / 2, (u1 - u0) / 2))
                    stone(place, (u0, u0, u1, u1), bed(i), bed(i + 2), tone(), out=step_out)
                    tall.append(((u0 + u1) / 2 / r % (2 * math.pi), (u1 - u0) / 2 / r))
            runs.append(xs[last:])
            for part in runs:
                if len(part) > 1:
                    lay_course(place, part, bed(i), bed(i + 1), tone, laid, out=step_out)
    # What shows in the joints: old mortar, behind the stones.
    # Openings: cut the backing where a hole is.
    a, h = np.linspace(0, 360, 181), np.linspace(low, high, 41)
    A, H = np.meshgrid(a, h)
    co = body.at(A, H, -JOINT * .75)
    r, c = A.shape
    i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)).ravel()
    ac, hc = (A[:-1, :-1] + 1).ravel(), (H[:-1, :-1] + (h[1] - h[0]) / 2).ravel()
    keep = np.ones(len(i), bool)
    for o in holes:
        near = np.abs((ac - o[0] + 180) % 360 - 180) * math.pi / 180 * body.r(hc)
        keep &= ~((hc > o[1]) & (hc < o[4]) & (near < o[2] + .02))
    no = np.stack([np.sin(np.radians(A)), -np.cos(np.radians(A)), np.zeros_like(A)], -1)
    add("mortar", co, no, np.stack([np.radians(A) * body.top, H], -1), np.where(H[..., None] < .5, (1.05, 1.1, .85), (1.22, 1.2, 1.1)), np.stack([i, i + 1, i + c + 1, i + c], 1)[keep])
    WHO = ""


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
            block("pale", local(s * (half + w / 2), y0 + (k + .5) * t, -.07), ax, (w, t - .012, .30), .022, pale(), 4, .004)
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
            block("pale", local(p[0], ys + p[1], -.05 if key else -.07), np.stack([q[1] * ax[0] - q[0] * ax[1], q[0] * ax[0] + q[1] * ax[1], ax[2]]),
                  (long * 1.04, wide * (1.3 if key else 1), .34 if key else .30), .022, pale(), 4, .004)
    else:
        block("pale", local(0, yt + wide / 2, 0), ax, (2 * half + 2 * wide, wide, .3), .022, pale(), 4, .004)
    if sill:
        block("pale", local(0, y0 - .06, -.04), ax, (2 * half + 2.6 * wide, .13, .36), .025, pale(), 4, .004)
    deep = -.24
    out = [(-half - .05, y0 - .05), (half + .05, y0 - .05)] + [(x, ys + y) for x, y in arch_line(hole, .05, 14)]
    if door != "arch":
        c = len(out)
        pts = np.array([local(x, y, deep) for x, y in out] + [local(0, (y0 + ys) / 2, deep)])
        add("dark", pts, np.broadcast_to(ax[2], pts.shape), np.zeros((c + 1, 2)), (1, 1, 1), [(i, (i + 1) % c, c, c) for i in range(c)])
        # The sides of the opening: without them the sky shows through from an angle.
        ring = [out[i % c] for i in range(c + 1)]
        grid("dark", [[local(x, y, z) for x, y in ring] for z in (.02, deep - .01)], np.zeros((2, c + 1, 2)))
    if door == "planks":
        k = max(4, round(2 * half / .17))
        for i in range(k):
            x = -half + (i + .5) * 2 * half / k
            t = ys + np.interp(-x, -arch_line(hole, .02)[:, 0], arch_line(hole, .02)[:, 1])
            block("wood", local(x, (y0 + t) / 2, -.13 + rng.uniform(-.006, .006)), np.stack([ax[1], -ax[0], ax[2]]), (t - y0, 2 * half / k - .012, .07), .012, np.ones(3) * rng.uniform(.52, .70), 5)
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


def dome(x, y, z, r, squash, ribs=8, crown=.22, rings=(), brackets=0, rim=.16, start=0.0, seams=True, thin=1.0):
    global WHO
    WHO = f"dome {x} {y}"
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
        rib(p, n, (.045 + r * .012) * thin, .022 + r * .005, every=.34, size=.012 + r * .003)
        if not seams:
            continue
        p, n = meridian(2 * np.pi * (i + .5) / ribs + math.radians(start), .06, end)  # A thin seam between ribs.
        rib(p, n, .012, .005, "iron")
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
    WHO = ""


# ---------------------------------------------------------------- the building
FOLD = .11  # Radius of the upper edge of the foot of the ring wall.


def ring_place(sign, foot):
    """The outer (+1) or inner (-1) face of the ring wall; u runs to the right for who looks at it."""
    def place(u, h, o):
        h, o = np.broadcast_arrays(np.asarray(h, float), np.asarray(o, float))
        k = np.clip(h / 2.1, 0, 1)
        r = 11.3 + sign * ((.85 if foot else .66) - .06 * k + o)
        if foot:  # The big stones turn over at the top, into the step.
            f = np.clip((h - .66) / FOLD, 0, math.pi / 2)
            over = np.clip(h - .66 - FOLD * math.pi / 2, 0, None)
            r = r - sign * ((FOLD + o) * (1 - np.cos(f)) + over)
            h = np.minimum(h, .66) + (FOLD + o) * np.sin(f)
        a = sign * u / 11.3
        return np.stack(np.broadcast_arrays(r * np.sin(a), -r * np.cos(a), np.asarray(h, float)), -1)
    return place


EDGE = 16.5  # The ring wall stops at the gatehouse, degrees from the front.


def ring_wall():
    length0, length1 = math.radians(EDGE) * 11.3, math.radians(360 - EDGE) * 11.3
    for sign in (1, -1):
        lo, hi = (length0, length1) if sign > 0 else (-length1, -length0)
        for foot, hs in ((True, np.array((0, .36, 1.0))), (False, courses(.72, 2.1, .21, .21))):
            place = ring_place(sign, foot)
            lines = bed_lines(hs)
            BEDS[("ring foot" if foot else "ring wall") + (" out" if sign > 0 else " in")] = hs
            for i, (h0, h1) in enumerate(zip(hs, hs[1:])):
                xs = lo + split(hi - lo, .62 if foot else (h1 - h0) * 1.75)
                mid = min((h0 + h1) / 2, .75) if foot else (h0 + h1) / 2

                def laid(u0, u1):
                    STONES["ring outside" if sign > 0 else "ring inside"].append((math.degrees(sign * (u0 + u1) / 2 / 11.3), mid))
                    return True
                lay_course(place, xs, lines[i], lines[i + 1], lambda: weather(mid, 2.15), laid, swell=2.0 if foot else 1.0, depth=.05 if foot else JOINT, step=.07 if foot else .06)
            u, h = np.meshgrid(np.linspace(lo, hi, 241), np.linspace(0 if foot else .70, hs[-1], 12 if foot else 5))
            grid("mortar", place(u, h, -(.05 if foot else JOINT) * .75), np.stack([u, h], -1), (1.15, 1.17, 1.02))
    # Iron cap in plates, a strap on each joint, every fourth strap goes down the wall.
    N = 40
    for i in range(N):
        a0, a1 = (math.radians(EDGE + (360 - 2 * EDGE) * (i + t) / N) for t in (0, 1))
        a = np.linspace(a0 + .0006, a1 - .0006, 9)
        lift = rng.uniform(-.008, .012)
        sec = [(-.74, 2.06), (-.76, 2.12), (-.76, 2.27), (-.73, 2.31), (-.36, 2.345), (0, 2.355), (.36, 2.345), (.73, 2.31), (.76, 2.27), (.76, 2.12), (.74, 2.06)]
        l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(sec), axis=0).T))])
        off = rng.random(2)
        tone = np.ones(3) * rng.uniform(.80, .96)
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


SIDES = 12  # The roof of the keep has flat sides, with a beam on each edge.
EAVE, TOP = (5.06, 6.74), (2.36, 8.12)  # Radius and height of the edges, at the beams.


def crown(x, y, z, r, squash, size):
    """The round plate on top of the large dome."""
    f = np.linspace(math.acos(size) + .02, np.pi / 2, 9)
    prof = np.stack([r * np.cos(f), z + r * squash * np.sin(f) + .035], 1)
    prof[-1, 0] = .004
    lathe("iron", x, y, prof, 96, (.92, .92, .92), .42, .002)


def slate_roof():
    (r0, z0), (r1, z1) = EAVE, TOP
    half = math.pi / SIDES
    flat = math.cos(half)  # From the middle to a flat side, as a part of the radius at a beam.
    centre = np.array((0, KY, 0))
    rows = 9
    for f in range(SIDES):
        a = 2 * half * (f + .5)
        d, side = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        up = d * (r1 - r0) * flat + (0, 0, z1 - z0)
        slope = np.linalg.norm(up)
        up /= slope
        no = np.cross(side, up)
        foot = centre + d * r0 * flat + (0, 0, z0)
        wide = lambda t: 2 * math.sin(half) * (r0 + (r1 - r0) * t)
        # Boards under the slates: no gap can show the inside.
        s, t = np.meshgrid((-.5, 0, .5), np.linspace(0, 1, 5))
        co = foot + (s * wide(t))[..., None] * side + (t * slope)[..., None] * up
        grid("mortar", co, np.stack([s, t], -1), (.25, .25, .27))
        for k in range(rows):
            t0, long = k / rows, slope / rows * 1.32
            w = wide(t0 + .5 / rows)
            xs = -w / 2 + split(w, .36)
            if k % 2:  # Joints never run on from row to row.
                xs = -xs[::-1]
            for x0, x1 in zip(xs, xs[1:]):
                shade = np.clip(rng.normal(.95, .19), .5, 1.36) * np.array(((1.0, 1.0, .98), (.95, 1.0, 1.07), (1.04, 1.0, .95))[rng.integers(3)])
                if rng.random() < .06:
                    shade = shade * (1.04, 1.05, .82)  # Lichen.
                y = up - no * .055 / long
                y /= np.linalg.norm(y)
                turn = rng.normal(0, .012)
                x, y = side * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - side * math.sin(turn)
                p = foot + side * (x0 + x1) / 2 + up * (t0 * slope + long / 2 - rng.uniform(.0, .025)) + no * (.05 + rng.uniform(-.005, .008))
                block("slate", p, np.stack([x, y, np.cross(x, y)]), (x1 - x0 - .012, long, .04), .009, shade * stain(p[None])[0], 3, .0, SLATES[rng.integers(len(SLATES))])
        # Iron edge of the eave, and the boards that close it from below.
        edge = foot + (0, 0, -.03)
        out = np.stack([side, d, (0, 0, 1)])
        block("band", edge + d * .03, out, (wide(0) + .03, .09, .2), .015, n=6)
        for x in np.linspace(-wide(0) / 2 + .3, wide(0) / 2 - .3, 6):
            rivet(edge + d * .075 + side * x, d, .026)
        s, t = np.meshgrid((-.5, 0, .5), (0, 1))
        r = r0 + (4.2 - r0) * t
        co = centre + (s * 2 * math.sin(half) * r)[..., None] * side + (r * flat)[..., None] * d + np.array((0, 0, z0 - .12))
        grid("wood", co[::-1], np.stack([s, t], -1)[::-1], (.5, .47, .44))
    for i in range(SIDES):  # Beams on the edges; their ends hang over the eave.
        a = 2 * half * i
        d, side = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        t = np.linspace(-.02, 1, 14)[:, None]
        p = d * (r0 + (r1 - r0) * t) + centre + np.array((0, 0, z0)) + np.array((0, 0, z1 - z0)) * t
        n = d * (z1 - z0) + np.array((0, 0, r0 - r1))
        n = n / np.linalg.norm(n)
        rib(p + n * .07, np.broadcast_to(n, p.shape), .2, .085, every=.5, size=.034)
        block("band", centre + d * (r0 + .06) + (0, 0, z0 - .06), np.stack([side, d, (0, 0, 1)]), (.21, .16, .42), .02)
        rivet(centre + d * (r0 + .14) + (0, 0, z0 - .12), d, .04)
    hoop(0, KY, z1 + .02, r1, .18, .12, rivets=36, size=.03)


def timber_band():
    """The gallery under the roof: a wooden breastwork, a dark gap to shoot from, posts and brackets."""
    r, low, mid, top = 4.5, 5.42, 5.98, EAVE[1] - .1
    n = 72
    axes = lambda a: np.stack([(math.cos(a), math.sin(a), 0), (math.sin(a), -math.cos(a), 0), (0, 0, 1)])
    at = lambda a, q, z: np.array((q * math.sin(a), KY - q * math.cos(a), z))
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        side, d, z = axes(a)
        block("wood", at(a, r, (low + mid) / 2), np.stack([z, -side, d]), (mid - low, 2 * math.pi * r / n - .012, .09), .012, np.array((1.15, 1.22, 1.22)) * rng.uniform(.8, 1.1), 4)
    lathe("dark", 0, KY, [(r - .28, mid - .1), (r - .28, top)], 72)  # Seen through the gap.
    lathe("wood", 0, KY, [(r - .5, low + .02), (r + .04, low + .02)], 72, (.45, .42, .4))  # Its floor, from below.
    lathe("wood", 0, KY, [(r + .03, mid - .02), (r - .3, mid - .02)], 72, (.6, .55, .5))
    hoop(0, KY, low + .06, r + .02, .17, .07, rivets=72, size=.028)
    hoop(0, KY, mid, r + .02, .13, .06, rivets=72, size=.026)
    for i in range(24):
        a = 2 * math.pi * i / 24
        ax = axes(a)
        block("band", at(a, r + .08, (low + top) / 2), ax, (.15, .13, top - low), .02)
        block("band", at(a, r - .08, low - .1), ax, (.17, .5, .2), .025)
        block("band", at(a, r - .2, low - .27), ax, (.14, .26, .2), .025)


def chimney(x, y, z, r, tall, lip):
    lathe("iron", x, y, [(r * 1.35, z - .1), (r * 1.12, z + .12), (r, z + .3), (r * .82, z + tall), (r * .82 + .01, z + tall + .01)], 48, (.56, .55, .54), dent=.003)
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
        lines = bed_lines(hs)
        for i, (h0, h1) in enumerate(zip(hs, hs[1:])):
            m = (h0 + h1) / 2
            edge = R - .05 if m < zc else math.sqrt(max(0, (R - .05) ** 2 - (m - zc) ** 2))
            hole = half + .16 if m < spring else (half + .16) * math.sqrt(max(0, 1 - ((m - spring) / (half + .16)) ** 2))
            for a, b in (((-edge, -hole), (hole, edge)) if hole > 0 else ((-edge, edge),)):
                if b - a > .1:
                    lay_course(place, a + split(b - a, (h1 - h0) * 1.6), lines[i], lines[i + 1], lambda: weather(m, 3.6))
                    STONES["gate wall"].append((0, m))
        # Dressed arch.
        ax = np.array(((s, 0, 0), (0, 0, 1), (0, -s, 0)), float)
        pale = lambda: np.array((.98, .97, .92)) * rng.uniform(.8, 1.08)
        for e in (-1, 1):
            for k in range(4):
                t = spring / 4
                block("pale", np.array((e * (half + .13), y - s * .02, (k + .5) * t)), ax, (.28 if k % 2 else .34, t - .014, .42), .028, pale(), 4, .006)
        for k in range(13):
            f = math.pi * (k + .5) / 13
            c, z = math.cos(f), math.sin(f)
            key = k == 6
            block("pale", np.array((s * c * (half + .15), y - s * (.07 if key else .02), spring + z * (half + .15 + (.05 if key else 0)))), np.stack([z * ax[0] - c * ax[1], c * ax[0] + z * ax[1], ax[2]]),
                  (.345, .42 if key else .32, .44), .028, pale(), 4, .006)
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
        block("band", np.array((x, y, (.22 + top) / 2)), np.eye(3), (.075, .07, top - .22), .012, (.42, .41, .42), 2)
        lathe("band", x, y, [(.004, .02), (.045, .24), (.004, .245)], 6)
    for z in np.arange(.5, 2.6, .3):
        w = half if z < spring else math.sqrt(max(0, half ** 2 - (z - spring) ** 2))
        block("band", np.array((0, y - .03, z)), np.eye(3), (2 * w, .05, .07), .01, (.42, .41, .42), 2)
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
        block("pale", np.array((x, y, z + .18)), turn(d), (.56, .42, .35), .03, np.ones(3) * rng.uniform(.85, 1.05), 5, .006)


def ground():
    a, r = np.meshgrid(np.linspace(0, 2 * np.pi, 321), np.linspace(10.75, .01, 120))
    z = .015 + .022 * np.sin(r * 3 + np.sin(a * 5)) * np.sin(a * 9 + r) + .015 * np.sin(r * 9 + a * 13)
    co = np.stack([r * np.sin(a), -r * np.cos(a), z], -1)
    tone = np.broadcast_to((1.0, .95, .88), co.shape) * (1 - .38 * np.exp(-(10.6 - r) / .5))[..., None]
    grass = np.zeros(a.shape)  # Green at the foot of the walls, straw by the door and the iron.
    for b in YARD:
        d = np.hypot(co[..., 0] - b.x, co[..., 1] - b.y) - b.foot
        grass = np.maximum(grass, np.exp(-(np.clip(d, 0, 9) / .28) ** 2) * (.35 + .35 * np.sin(a * 23 + r * 5)))
    straw = sum(np.exp(-((co[..., 0] - x) ** 2 + (co[..., 1] - y) ** 2 * 1.8) / k) for x, y, k in ((3.4, -5.5, .8), (-1.9, -5.7, .3)))
    straw = np.clip(straw * (.75 + .35 * np.sin(co[..., 0] * 17) * np.sin(co[..., 1] * 21)), 0, 1)
    tone = tone * (1 - grass[..., None] * (.38, .16, .45)) * (1 + straw[..., None] * (.45, .42, .10))
    grid("mud", co, co[..., :2] / 3, tone, close=True)
    x, y = np.meshgrid(np.linspace(-1.3, 1.3, 9), np.linspace(-12.1, -9.9, 12))
    grid("mud", np.stack([x, y, .02 + 0 * x], -1), np.stack([x, y], -1) / 3, (.9, .85, .78))


def build():
    MESH.clear()
    STONES.clear()
    round_wall(KEEP, hidden=(WEST, EAST, PORCH))
    for b in (WEST, EAST, PORCH):
        round_wall(b, small=.22, hidden=(KEEP,), foot=1.0)
    for b in (FORGE, HOME):
        round_wall(b, small=.21, big=.34 if b is FORGE else .38, foot=.7, hidden=(KEEP, WEST, EAST), plinth=.5 if b is FORGE else 0)
    for b in GATES:
        round_wall(b, small=.22, foot=1.0)
    round_wall(DRUM, 7.95, 9.36, .20, .20)
    for b in (KEEP, WEST, EAST, *GATES):
        for h in HOLES[b.name]:
            if not any(o is not b and o.inside(b.at(h[0], h[3], .1)) for o in YARD):
                opening(b, h, .12)
    opening(PORCH, HOLES["gate tower"][0], .19, "planks", sill=False)
    opening(PORCH, HOLES["gate tower"][1], .11)
    for h in HOLES["drum"]:
        opening(DRUM, h, .065, sill=False)
    opening(HOME, HOLES["quarters"][0], .18, "planks", sill=False)
    local, ax = opening(FORGE, HOLES["forge"][0], .22, sill=False)
    for i in range(5):  # The hearth stone, in five pieces.
        block("pale", local((i - 2) * .46, -.68, .2), ax, (.45, .2, .75), .03, np.ones(3) * rng.uniform(.6, .8), 5, .006)
    hole = HOLES["forge"][0]  # Fire at the back of the hearth.
    rim = arch_line(hole, .04, 14)
    pts = [(-hole[2] - .04, -.57), (hole[2] + .04, -.57)] + [(x, hole[3] - (hole[1] + hole[4]) / 2 + y) for x, y in rim]
    add("fire", [local(x, y, -.225) for x, y in pts + [(0, 0)]], np.broadcast_to(ax[2], (len(pts) + 1, 3)),
        [(x * .5 + .5, np.clip((y + .57) / 1.2, .01, .99)) for x, y in pts + [(0, 0)]], (1, 1, 1), [(i, (i + 1) % len(pts), len(pts), len(pts)) for i in range(len(pts))])
    for _ in range(90):  # Embers in the fire.
        q, _r = np.linalg.qr(rng.normal(size=(3, 3)))
        q[0] *= np.sign(np.linalg.det(q))
        block("ember", local(rng.uniform(-.7, .7), -.56 + rng.random() * .22, rng.uniform(-.2, .2)), q, rng.uniform(.09, .2, 3), .025, np.ones(3) * rng.uniform(.4, 1), 2)
    block("pale", np.array((0, -4.62, .06)), np.eye(3), (1.7, .7, .14), .03, (.9, .9, .86), 5, .005)
    timber_band()
    slate_roof()
    dome(0, KY, 9.4, 2.46, .57, 18, .36, rim=.2, seams=False, thin=.62)
    crown(0, KY, 9.4, 2.46, .57, .36)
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
    for b, a, top, low, w in ((GATES[0], 0, 1.72, .5, .95), (GATES[1], 0, 1.72, .5, .95), (KEEP, 48, 5.05, 2.75, 1.05)):
        p, q = b.at(a, top, .14), b.at(a, low, .16)
        ax = frame_axes(b, a, top)
        ax[1] = (p - q) / np.linalg.norm(p - q)
        ax[2] = np.cross(ax[0], ax[1])
        banner(p, ax, w, float(np.linalg.norm(p - q)))
    yard()
    return MESH
