"""A design of designs.py as meshes (T607): the finished building, the work that raises it, and the work from one level to the next.

    blender -b --factory-startup --python-exit-code 1 -P work.py -- <building> <level> <out dir>

<building>[-<level>]-light.npz    t [n][3][8] place, normal, place on the picture; mark [n][3][2] kind (7: colour of the side), shade
<building>-going-up.npz           every piece with its hours, as building_fbx.site() reads it (level 1)
<building>-<level>-upgrade.npz    the same for the work from the level below
<building>[-<level>].json         crane, triangles, simple shapes, lights
One number drives the work, progress P from 0 to 1: a face is there while start <= P < end and comes along `path` during `dur`."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import designs
import kit
import textures
from kit import UP, Building, unit, vec

SIDE, BEFORE, AFTER = 7, -1.0, 2.0
KINDS = {"still": 0, "wheel": 1, "jib": 2, "load": 3}
LIMIT = 15000


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Crane:
    """Mast, turning jib, tread wheel, a load that is lifted, swung over the wall and set down, again and again."""
    COUNT, FIRST, CYCLE = 8, .10, .09
    parts = (.02, .36, .48, .55, .67, .71, .81, 1)

    def __init__(self, at, hook, head, walls, first=FIRST, cycle=CYCLE):
        self.BASE, self.HOOK, self.HEAD = vec(*at, 0), vec(*hook, 0), head
        side = 1 if at[0] >= hook[0] else -1
        self.WHEEL = vec(at[0] + side * 3.6, at[1], 2.1)
        self.LOAD, self.SPIN = 2.4, math.pi / 2 / 6.0
        self.first, self.cycle, self.count = first, cycle, self.COUNT
        self.last = first + cycle * self.count
        self.put = [float(walls(first + cycle * (k + .6))) + .25 for k in range(self.count)]
        self.put = [min(p, head - 2.6) for p in self.put]
        self.over = [min(p + 1.1, head - 1.6) for p in self.put]
        self.aim, self.pick, self.grow, self.raised = 0.0, math.radians(70) * side, None, 0.0

    def at(self, p):
        q = min(max(p, self.first), self.last - 1e-6)
        n = (q - self.first) / self.cycle
        c, k = n % 1, min(int(n), self.count - 1)
        t = self.parts
        put, over = self.put[k], max(self.put[k] + .5, self.over[k])
        there = float(smooth((c - t[1]) / (t[2] - t[1])) - smooth((c - t[5]) / (t[6] - t[5])))
        lift = float(np.interp(c, t, (0, over, over, put, put, over, over, 0)))
        return self.pick * (1 - there), lift, self.SPIN * (lift - self.LOAD)


def cycle_code(C):
    """The movement as shader code: given P, A, Hours, Path, More and Kind it leaves the moved corner in B or returns GONE."""
    num = lambda v: f"{float(v):.6g}" if "." in f"{float(v):.6g}" else f"{float(v):.6g}.0" if "e" not in f"{float(v):.6g}" else f"{float(v):.8f}"  # noqa: E731
    v3 = lambda v: "float3(" + ", ".join(num(x) for x in v) + ")"  # noqa: E731
    row = lambda v: "{" + ", ".join(num(x) for x in v) + "}"  # noqa: E731
    ramp = lambda a, b: f"saturate((c - {num(a)}) / {num(b - a)})"  # noqa: E731
    t = C.parts
    over = [max(a + .5, b) for a, b in zip(C.put, C.over)]
    return f"""
#define EASE(x) (saturate(x) * saturate(x) * (3.0 - 2.0 * saturate(x)))
if (P < Hours.x || P >= Hours.y) return GONE;
int k = int(round(Kind));
float far = 1.0 - EASE((P - Hours.x) / abs(More.y));
if (More.y > 0.0 && Hours.y < 1.5) far = max(far, EASE((P - Hours.y + More.y) / More.y));
float side = far;
if (abs(Path.x) + abs(Path.y) > 0.001) {{ side = saturate(far * 2.0); far = saturate(far * 2.0 - 1.0); }}
float3 B = A + float3(Path.x * side, Path.y * side, More.x * far);
if (k >= 1 && k <= 3) {{
  const float puts[{C.count}] = {row(C.put)};
  const float overs[{C.count}] = {row(over)};
  float n = (min(max(P, {num(C.first)}), {num(C.last - 1e-6)}) - {num(C.first)}) / {num(C.cycle)}, c = frac(n);
  int i = min(int(n), {C.count - 1});
  float put = puts[i], over = overs[i];
  float lift = over * {ramp(t[0], t[1])} + (put - over) * ({ramp(t[2], t[3])} - {ramp(t[4], t[5])}) - over * {ramp(t[6], t[7])};
  float there = EASE((c - {num(t[1])}) / {num(t[2] - t[1])}) - EASE((c - {num(t[5])}) / {num(t[6] - t[5])});
  if (k == 1) {{
    float a = {num(C.SPIN)} * (lift - {num(C.LOAD)});
    float3 w = {v3(C.WHEEL)}, d = B - w;
    B = w + float3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a));
  }} else {{
    float a = {num(C.pick)} * (1.0 - there);
    float3 m = {v3(C.BASE)}, d = B - m;
    B = m + float3(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a), d.z + (k == 3 ? lift - {num(C.LOAD)} : 0.0));
  }}
}}"""


class Sheet:
    """Faces with their hours, as arrays at the end."""
    KEYS = ("size", "co", "no", "uv", "kind", "tone", "start", "end", "dur", "leaves", "path", "team", "pic")

    def __init__(self):
        self.rows = {k: [] for k in self.KEYS}

    def piece(self, piece, start, end=AFTER, path=(0, 0, .6), dur=.02, kind=0, leaves=False, tone=None, raw=None):
        """kind: a number, or a function of a corner. tone: shades of the faces, else a middle one."""
        for i, f in enumerate(raw if raw is not None else [g for h in piece.faces for g in kit.on_picture(h, piece.mat)]):
            n = len(f.co)
            r = self.rows
            r["size"].append(n)
            r["co"].append(f.co)
            r["no"].append(kit.corners_of(f))
            r["uv"].append(f.uv)
            r["kind"].append(np.array([kind(p) for p in f.co], float) if callable(kind) else np.full(n, float(kind)))
            r["tone"].append(np.full(n, .9) if tone is None else tone[i])
            r["start"].append(start)
            r["end"].append(end)
            r["dur"].append(dur)
            r["leaves"].append(leaves)
            r["path"].append(np.tile(np.asarray(path, float), (n, 1)))
            r["team"].append(piece.mat in textures.TEAM)
            r["pic"].append(0)

    def arrays(self):
        out = {}
        for k, v in self.rows.items():
            out[k] = np.concatenate(v) if k in ("co", "no", "uv", "kind", "tone", "path") else np.array(v)
        return out


def position(d, crane, p):
    """Where every corner is at progress p, and which faces are there: what the shader does, in numpy."""
    face = np.repeat(np.arange(len(d["size"])), d["size"])
    there = (d["start"] <= p) & (p < d["end"])
    far = 1 - smooth((p - d["start"]) / d["dur"])
    away = d["leaves"] & (np.minimum(d["end"], 2) < 1.5)
    far = np.where(away, np.maximum(far, smooth((p - d["end"] + d["dur"]) / d["dur"])), far)
    far, aside = far[face], np.abs(d["path"][:, :2]).sum(1) > .001      # a path to the side: first straight up, then in (the cages of the Prison, T687)
    co = d["co"] + d["path"] * np.stack([np.where(aside, np.clip(far * 2, 0, 1), far)] * 2 + [np.where(aside, np.clip(far * 2 - 1, 0, 1), far)], 1)
    turn, lift, wheel = crane.at(p)
    for k in (1, 2, 3):
        use = d["kind"].round() == k
        if not use.any():
            continue
        a, m = (wheel, crane.WHEEL) if k == 1 else (turn, crane.BASE)
        q, c, s = co[use] - m, math.cos(a), math.sin(a)
        if k == 1:
            co[use] = m + np.stack([q[:, 0] * c - q[:, 2] * s, q[:, 1], q[:, 0] * s + q[:, 2] * c], 1)
        else:
            co[use] = m + np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c, q[:, 2] + (lift - crane.LOAD if k == 3 else 0)], 1)
    return co, there, face


# ---------------------------------------------------------------- light and shade
def tree_of(faces):
    from mathutils.bvhtree import BVHTree
    verts, polys = [], []
    for f in faces:
        polys.append(list(range(len(verts), len(verts) + len(f.co))))
        verts += f.co.tolist()
    n = len(verts)
    return BVHTree.FromPolygons(verts + [(-60, -60, -.02), (60, -60, -.02), (60, 60, -.02), (-60, 60, -.02)], polys + [[n, n + 1, n + 2, n + 3]])


def rays_round(normal, rays):
    x = np.cross(normal, (0, 0, 1) if abs(normal[2]) < .9 else (1, 0, 0))
    x = x / np.linalg.norm(x)
    return rays @ np.stack([x, np.cross(normal, x), normal])


def sky(n):
    k = np.arange(n) + .5
    z, turn = np.sqrt(1 - k / n), k * math.pi * (1 + 5 ** .5)
    return np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)


def seen(faces, tree):
    """Faces a camera above the ground can see."""
    from mathutils import Vector
    rays, keep = np.concatenate([sky(26), sky(14) * (1, 1, .35)]), []
    for f in faces:
        n = f.normal()
        if not np.linalg.norm(n) or n[2] < -.95 and f.co[:, 2].max() < 1.5:
            keep.append(False)
            continue
        c = f.co.mean(0)
        around = [Vector(r) for r in rays_round(n, rays) if r[2] > -.08]
        spots = [c] + [c * .06 + p * .94 for p in f.co] + [c * .06 + (p + q) * .47 for p, q in zip(f.co, np.roll(f.co, -1, 0))] + [(c + p) / 2 for p in f.co]
        keep.append(any(tree.ray_cast(Vector(s + n * .006), r)[0] is None for s in spots for r in around))
    return keep


def shade(faces, tree, reach=1.8):
    from mathutils import Vector
    rays, out = sky(28), []
    for f in faces:
        n = f.normal()
        if not np.linalg.norm(n):
            out.append(np.ones(len(f.co)))
            continue
        around, c, tone = [Vector(r) for r in rays_round(n, rays)], f.co.mean(0), []
        for p in f.co:
            start, near = Vector(p * .90 + c * .10 + n * .04), 0
            for r in around:
                hit = tree.ray_cast(start, r, reach)[3]
                near += 0 if hit is None else (1 - hit / reach) ** .8
            tone.append(1 - .66 * min(1, max(0, near / len(rays) - .05)))
        out.append(np.array(tone))
    return out


# ---------------------------------------------------------------- the hours
def turn_of(p):
    m = p.middle()
    return math.atan2(m[1], m[0]) / math.tau % 1


class Plan:
    """When each piece comes. Walls grow with `height(P)`."""
    WALL = (.13, .56)

    def __init__(self, b):
        self.top = max([p.high() for p in b.pieces if p.phase == "wall"] + [2.0])
        roofs = [p for p in b.pieces if p.phase == "roof"]
        self.roof = min([p.low() for p in roofs] + [self.top]), max([p.high() for p in roofs] + [self.top + 1])
        self.many = {}
        for phase in ("base", "frame", "top", "ware"):
            use = sorted((p for p in b.pieces if p.phase == phase), key=lambda p: (round(p.low() / 1.5), turn_of(p)))
            self.many.update({id(p): i / max(1, len(use) - 1) for i, p in enumerate(use)})

    def wall(self, z):
        a, c = self.WALL
        return a + (c - a) * min(1, max(0, z / self.top)) ** .85

    def height(self, p):
        a, c = self.WALL
        return self.top * min(1, max(0, (p - a) / (c - a))) ** (1 / .85)

    def pieces(self, p):
        """(part, start, path, dur) of a piece."""
        if p.phase == "wall":
            return [(s, self.wall(s.low()) + .016 * turn_of(p), (0, 0, .7), .016) for s in p.hollow()]
        if p.phase == "roof":
            lo, hi = self.roof
            return [(s, .645 + .175 * (s.low() - lo) / (hi - lo) + .010 * turn_of(p), (0, 0, .55), .016) for s in p.slices()]
        t = self.many.get(id(p))
        if p.phase == "base":
            return [(p, .025 + .095 * t, (0, 0, .5), .018)]
        if p.phase == "frame":
            return [(p, .575 + .065 * t, (0, 0, 1.2), .016)]
        if p.phase == "trim":
            return [(p, min(.80, self.wall(p.high()) + .045 + .01 * turn_of(p)), (0, 0, .35), .016)]
        return [(p, .825 + .085 * t if p.phase == "top" else .895 + .085 * t, (0, 0, .5), .014)]


def scaffold(areas, plan, when=None, leave=(.86, .93)):
    """Poles, planks and braces round each area (x0, x1, y0, y1, height): (building of pieces, hours)."""
    b, hours = Building("scaffold"), []
    LIFT, OUT = 2.2, 1.05
    for x0, x1, y0, y1, h in areas:
        decks = max(1, int(h / LIFT))
        ring = [(x0 - OUT, y0 - OUT), (x1 + OUT, y0 - OUT), (x1 + OUT, y1 + OUT), (x0 - OUT, y1 + OUT)]
        for i in range(4):
            a, c = np.array(ring[i]), np.array(ring[(i + 1) % 4])
            d, long = unit(c - a), np.linalg.norm(c - a)
            inward = np.array((-d[1], d[0]))
            n = max(2, round(long / 2.8))
            for k in range(decks):
                z = LIFT * (k + 1)
                t0 = max(.09, plan.wall(z - 1.4) - .03) if when is None else when[0] + (when[1] - when[0]) * k / decks
                t1 = leave[1] - (leave[1] - leave[0]) * k / max(1, decks)
                first = len(b.pieces)
                for j in range(n):
                    p = a + d * long * j / n
                    b.beam("timber", (*p, z - LIFT), (*p, z + (1.0 if k == decks - 1 else 0)), .15)
                    b.beam("timber", (*(p - inward * .1), z - .16), (*(p + inward * .95), z - .16), .1)
                for off in (.18, .48, .78):
                    p, q = a + inward * off, c + inward * off
                    for j in range(max(1, round(long / 4))):
                        m = max(1, round(long / 4))
                        b.beam("fresh", (*(p + (q - p) * j / m), z - .08), (*(p + (q - p) * (j + 1) / m), z - .08 + .03 * (j % 2)), .27, .055, across=(*inward, 0))
                b.beam("timber", (*a, z + .85) if k == decks - 1 else (*a, z - .3), (*c, z + .85) if k == decks - 1 else (*c, z - .3), .09)
                j = (i + k) % n
                b.beam("timber", (*(a + d * long * j / n), z - LIFT + .1), (*(a + d * long * (j + 1) / n), z - .2), .09)
                new = b.pieces[first:]
                hours += [(p, t0 + .03 * e / len(new), t1 + .02 * (1 - e / len(new))) for e, p in enumerate(new)]
    return hours


def crane_pieces(C, up=.045, down=.845):
    """(piece, start, end, kind, path, leaves) of the crane."""
    b, out = Building("crane"), []
    B, H, W = C.BASE, C.HEAD, C.WHEEL
    side = 1 if W[0] > B[0] else -1

    def take(kind, t, end, path=(0, 0, .6), leaves=True):
        out.extend((p, t + .0006 * i, end, kind, path, leaves) for i, p in enumerate(b.pieces))
        b.pieces.clear()
    for a in ((1, 0, 0), (0, 1, 0)):  # foot
        b.beam("timber", B - vec(*a) * 1.7 + UP * .15, B + vec(*a) * 1.7 + UP * .15, .34, .3)
    for a in (vec(1, 0, 0), vec(-1, 0, 0), vec(0, 1, 0), vec(0, -1, 0)):
        b.beam("timber", B + a * 1.5 + UP * .3, B + a * .15 + UP * 3.0, .18)
    b.box("timber", (B[0] - .22, B[0] + .22), (B[1] - .22, B[1] + .22), (0, H - .5))
    for z in (3.2, H * .55, H - .7):
        b.box("iron", (B[0] - .26, B[0] + .26), (B[1] - .26, B[1] + .26), (z, z + .16))
    for y in (-.62, .62):  # frame of the wheel
        for e in (-1, 1):
            b.beam("timber", (W[0] + e * 1.3, B[1] + y, 0), (W[0], B[1] + y, W[2] + .1), .2)
        b.beam("timber", (B[0], B[1] + y, .5), (W[0] + side * 1.3, B[1] + y, .5), .16)
    b.turned("iron", (W[0], B[1] - .8, W[2]), [(0, .09), (1.6, .09)], 8, axis=(0, 1, 0), solid=False)
    take(0, up, down + .03)
    n, R = 14, 1.85
    for y in (-.45, .45):
        for i in range(n):
            a, c = i * math.tau / n, (i + 1) * math.tau / n
            p, q = (vec(W[0] + math.cos(v) * R, B[1] + y, W[2] + math.sin(v) * R) for v in (a, c))
            b.beam("timber", p, q, .12, .2, across=(0, 1, 0))
        for i in range(4):
            a = i * math.pi / 4
            v = vec(math.cos(a) * R, 0, math.sin(a) * R)
            b.beam("timber", vec(W[0], B[1] + y, W[2]) - v, vec(W[0], B[1] + y, W[2]) + v, .1)
    for i in range(n * 2):
        a = i * math.tau / n / 2
        p = vec(W[0] + math.cos(a) * (R - .04), B[1], W[2] + math.sin(a) * (R - .04))
        b.beam("fresh", p - (0, .5, 0), p + (0, .5, 0), .3, .05, across=(-math.sin(a), 0, math.cos(a)))
    take(KINDS["wheel"], up + .02, down + .01)
    d = unit(C.HOOK - B)
    reach = np.linalg.norm(C.HOOK - B)
    tip = B + d * reach + UP * (H + .35)
    b.beam("timber", B - d * 1.4 + UP * (H - .35), tip + d * .3, .26, .3, across=np.cross(UP, d))
    b.beam("timber", B + UP * (H - 2.6), B + d * reach * .55 + UP * (H - .02), .17)
    b.beam("timber", B - d * .0 + UP * (H - .4), B + UP * (H + 1.2), .22)
    b.beam("iron", B + UP * (H + 1.15), tip, .05)
    b.beam("iron", B + UP * (H + 1.15), B - d * 1.4 + UP * (H - .35), .05)
    b.turned("iron", tip + d * .05 - np.cross(UP, d) * .1 - UP * .15, [(0, .22), (.2, .22)], 10, axis=np.cross(UP, d), solid=False)
    take(KINDS["jib"], up + .03, down)
    h, L = C.HOOK, C.LOAD
    mid = lambda p: KINDS["jib"] if p[2] > H - .6 else KINDS["load"]  # noqa: E731
    rope = b.beam("hay", h + UP * (L + 1.25), h + UP * (H + .15), .05)
    for f in rope.faces:
        f.uv = f.uv * .05  # one stretch from end to end: its two ends move on their own
    take(mid, up + .045, down - .005, (0, 0, 0), False)
    b.beam("hay", h + vec(-.5, 0, L + .55), h + UP * (L + 1.25), .045)
    b.beam("hay", h + vec(.5, 0, L + .55), h + UP * (L + 1.25), .045)
    b.box("fresh", (h[0] - .7, h[0] + .7), (h[1] - .5, h[1] + .5), (L, L + .1))
    for i, j in ((-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1)):
        b.box("marble", (h[0] + i * .42 - .19, h[0] + i * .42 + .19), (h[1] + j * .22 - .2, h[1] + j * .22 + .2), (L + .1, L + .52))
    take(KINDS["load"], up + .045, down - .005, (0, 0, 0), False)
    return out


def stock(at, wall):
    """Stone, timber and shingles in rows; used up as the work goes on."""
    b, out = Building("stock"), []
    x, y = at
    for i in range(18):
        r, c = divmod(i, 6)
        b.box(wall, (x + c * .82, x + c * .82 + .74), (y, y + .55), (r * .42, r * .42 + .4))
    out += [(p, .03 + .001 * i, .20 + .34 * (17 - i) / 18) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for i in range(12):
        r, c = divmod(i, 4)
        b.beam("fresh", (x + 5.6, y + c * .3, .15 + r * .27), (x + 9.2, y + c * .3, .15 + r * .27), .24)
    out += [(p, .04 + .001 * i, .52 + .12 * (11 - i) / 12) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for i in range(12):
        r, c = divmod(i, 4)
        b.box("shingle", (x + 10.0 + c * .75, x + 10.62 + c * .75), (y, y + .6), (r * .34, r * .34 + .3))
    out += [(p, .05 + .001 * i, .66 + .15 * (11 - i) / 12) for i, p in enumerate(b.pieces)]
    return out


# ---------------------------------------------------------------- the files
def triangles(faces, tones, team):
    """[n][3][8] and [n][3][2]."""
    t, m = [], []
    for f, tone, side in zip(faces, tones, team):
        no = kit.corners_of(f)
        row = np.concatenate([f.co, no, f.uv], 1)
        mark = np.stack([np.full(len(tone), SIDE * side), tone], 1)
        for i in range(1, len(row) - 1):
            if np.linalg.norm(np.cross(f.co[i] - f.co[0], f.co[i + 1] - f.co[0])) > 1e-6:
                t.append(row[[0, i, i + 1]])
                m.append(mark[[0, i, i + 1]])
    return np.array(t), np.array(m)


def key(p):
    q = np.concatenate([f.co for f in p.faces])
    return p.mat, tuple(q.mean(0).round(3)), tuple(np.ptp(q, 0).round(3)), len(q)


def crane_for(b, plan, high=None):
    x = max(p.middle()[0] + 0 for p in b.pieces)
    x1 = max(f.co[:, 0].max() for p in b.pieces for f in p.faces if p.phase in ("wall", "base"))
    y = 1.0
    top = high or max(plan.top, 5.0)
    return Crane((x1 + 2.6, y), (x1 - 3.0, y - .4), top + 3.6, plan.height)


def main():
    which, level, out = sys.argv[sys.argv.index("--") + 1:][:3]
    level, out = int(level), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    b = designs.make(which, level)
    name = which if level == 1 else f"{which}-{level}"
    plan = Plan(b)
    faces, team, owner = [], [], {}
    for p in b.pieces:
        if p.phase == "frame":
            continue
        mine = [g for h in p.faces for g in kit.on_picture(h, p.mat)]
        faces += mine
        team += [p.mat in textures.TEAM] * len(mine)
    tree = tree_of(faces)
    keep = seen(faces, tree)
    faces, team = [f for f, k in zip(faces, keep) if k], [t for t, k in zip(team, keep) if k]
    t, mark = triangles(faces, shade(faces, tree), team)
    np.savez_compressed(out / f"{name}-light.npz", t=t.astype(np.float32), mark=mark.astype(np.float32))
    low, high = t[..., :3].reshape(-1, 3).min(0), t[..., :3].reshape(-1, 3).max(0)
    info = dict(name=b.name, triangles=len(t), low=low.round(2).tolist(), high=high.round(2).tolist(), hulls=[np.round(h, 3).tolist() for h in b.hulls], lights=b.lights, smoke=getattr(b, "smoke", None))

    s, C = Sheet(), crane_for(b, plan)
    def put(piece, start, end=AFTER, path=(0, 0, .6), dur=.02, leaves=False):
        raw = [g for h in piece.faces for g in kit.on_picture(h, piece.mat)]
        s.piece(piece, start, end, path, dur, leaves=leaves, raw=raw, tone=[np.maximum(v, .58) for v in shade(raw, tree)] if end == AFTER else None)
    wall = {"brick": "brick", "rubble": "rubble"}.get(b.pieces[0].mat, "marble") if which != "smithy" else "brick"
    if level == 1:
        for p in b.pieces:
            for part, start, path, dur in plan.pieces(p):
                put(part, start, AFTER, path, dur)
        for p, a, e in scaffold(b.scaffolds, plan):
            s.piece(p, a, e, (0, 0, .8), .014, leaves=True)
        for p, a, e in stock((low[0], low[1] - 2.2), wall):
            s.piece(p, a, e, (0, 0, .4), .010, leaves=True)
        for p, a, e, kind, path, leaves in crane_pieces(C):
            s.piece(p, a, e, path, .012, kind=kind, leaves=leaves)
        file = out / f"{name}-going-up.npz"
    else:
        old = designs.make(which, level - 1)
        have = {}
        for p in old.pieces:
            have.setdefault(key(p), []).append(p)
        new = []
        for p in b.pieces:
            if have.get(key(p)):
                have[key(p)].pop()
                put(p, BEFORE)
            else:
                new.append(p)
        gone = sorted((p for v in have.values() for p in v), key=lambda p: -p.high())
        for i, p in enumerate(gone):
            s.piece(p, BEFORE, .10 + .24 * (i + 1) / max(1, len(gone)), (0, 0, .7), .018, leaves=True)
        lo = min(p.low() for p in new)
        span = max(p.high() for p in new) - lo
        stands = lambda z: .34 + .30 * min(1, max(0, (z - lo) / span))  # noqa: E731
        tops = sorted((p for p in new if p.phase in ("top", "ware", "trim")), key=lambda p: p.low())
        for p in new:
            if p.phase == "wall":
                for part in p.hollow():
                    put(part, stands(part.low()) + .012 * turn_of(p), AFTER, (0, 0, .7), .016)
            elif p.phase == "frame":
                put(p, .66 + .03 * turn_of(p), AFTER, (0, 0, 1.0), .014)
            elif p.phase == "roof":
                for part in p.slices():
                    put(part, .71 + .12 * (part.low() - lo) / span + .008 * turn_of(p), AFTER, (0, 0, .5), .014)
        for i, p in enumerate(tops):
            put(p, .80 + .13 * i / max(1, len(tops)), AFTER, (0, 0, .45), .014)
        for p, a, e in scaffold(getattr(b, "climb", None) or [(*b.scaffolds[0][:4], 6.6)], plan, (.03, .10), (.92, .97)):
            s.piece(p, a, e, (0, 0, .8), .012, leaves=True)
        top = max(p.high() for p in new if p.phase == "wall")
        C = Crane(tuple(C.BASE[:2]), tuple(C.HOOK[:2] - (2.0, 0)), min(top, 14) + 3.6, lambda q: lo + (top - lo) * min(1, max(0, (q - .34) / .30)))
        for p, a, e, kind, path, leaves in crane_pieces(C, .03, .90):
            s.piece(p, a, e, path, .012, kind=kind, leaves=leaves)
        file = out / f"{name}-upgrade.npz"
    d = s.arrays()
    np.savez_compressed(file, **{k: v.astype(np.float32) if v.dtype == float else v for k, v in d.items()})
    most = max(int(((d["size"] - 2) * position(d, C, q)[1]).sum()) for q in np.linspace(0, 1, 41))
    info.update(siteTriangles=int((d["size"] - 2).sum()), most=most, move=cycle_code(C).strip().split("\n"),
                crane=dict(at=C.BASE[:2].tolist(), hook=C.HOOK[:2].tolist(), head=C.HEAD, put=C.put, over=C.over))
    (out / f"{name}.json").write_text(json.dumps(info, indent=1))
    print("WORK", name, len(t), "triangles,", info["siteTriangles"], "in the work, at most", most, "at once, from", low.round(1), "to", high.round(1), "" if len(t) <= LIMIT else "TOO MANY")


def saved_crane(info):
    """The crane of a file, for pictures and checks."""
    c = info["crane"]
    C = Crane(c["at"], c["hook"], c["head"], lambda p: 0)
    C.put, C.over = c["put"], c["over"]
    return C


if __name__ == "__main__":
    main()
