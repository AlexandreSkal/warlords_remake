"""Curves fitted to the Tripo model (T183), front -Y, up +Z, metres. Only bake.py uses them;
the shape of the building is in shape.py.
The curves were fitted to the high detail Tripo model (width 14 m); the error is
a few centimetres. Everything is a list of quads with their own corners, normals
and texture coordinates, so the finished model and the building site share the
same walls and the same picture.
"""
import math

import numpy as np

# where each part lies in the picture: left, bottom, width, height (0..1)
RECT = {
    "body": (0, 0, 1, .205), "tower-1": (0, .21, .36, .155), "tower1": (.36, .21, .36, .155), "porch": (.72, .21, .28, .165),
    "ring": (0, .385, 1, .026), "rim": (0, .415, 1, .014),
    "dome-1": (.005, .44, .165, .165), "dome1": (.175, .44, .165, .165), "domeporch": (.345, .44, .135, .135), "domeroof": (.485, .44, .1, .1),
    "door": (.60, .44, .12, .164), "window-1": (.73, .44, .1, .17), "window1": (.84, .44, .1, .17),
    "roof": (.005, .625, .26, .26), "timber": (.275, .625, .36, .36), "mortar": (.65, .625, .05, .05), "rope": (.71, .625, .05, .05), "soil": (.77, .625, .05, .05),
}
WALL_TOP = {"body": 6.25, "tower-1": 4.65, "tower1": 4.65, "porch": 4.9}
# degrees of each wall that stand free; angle 0 is the front, + towards +X
ARC = {"body": (-180, 180), "tower-1": (-200, 25), "tower1": (-25, 200), "porch": (-112, 112)}


def wall(part, a, h):
    """Point on the outside of a wall at angle a (degrees) and height h."""
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    if part == "body":
        return np.array(((4.53 - .125 * h) * s, -.02 - .025 * h - (5.58 - .32 * h) * c, h))
    if part == "porch":
        return np.array(((1.04 + .13 * (4.5 - h)) * s, -4.3 - (1.04 + .03 * (4.5 - h)) * c, h))
    side, r = int(part[5:]), 2.04 - .145 * h
    return np.array((side * (4.97 - .135 * h) + r * s, -.15 - r * c, h))


def normal(part, a, h):
    du = wall(part, a + .5, h) - wall(part, a - .5, h)
    dh = wall(part, a, h + .05) - wall(part, a, h - .05)
    n = np.cross(du, dh)
    return n / np.linalg.norm(n)


def inside(part, p, margin=0.0):
    """True when point p is inside a wall part (or its dome)."""
    x, y, h = p
    if part == "porch":
        return h < 6.1 and (x / (1.04 + .13 * max(0, 4.5 - h) + margin)) ** 2 + ((y + 4.3) / (1.07 + margin)) ** 2 < 1
    side = int(part[5:])
    return h < 6.1 and math.hypot(x - side * (4.97 - .135 * min(h, 4.6)), y + .15) < 2.04 - .145 * min(h, 4.6) + margin


def in_doorway(part, a, h):
    """True for the wall that must stay open behind the door."""
    return part == "body" and abs(a) < 13 and h < 4.9 or part == "porch" and abs(a) < 28 and h < 2.45


def wall_uv(part, a, h):
    u, v, w, t = RECT[part]
    lo, hi = ARC[part]
    return u + w * (a - lo) / (hi - lo), v + t * h / WALL_TOP[part]


def plain_uv(a, h):
    """Brickwork without windows: the back of the body, folded so that it never ends."""
    k = (a % 100) if (a // 100) % 2 == 0 else 100 - a % 100
    return wall_uv("body", 128 + k * .5, min(h, 6.1))


class Quads:
    """Loose quads: corners, normals and texture coordinates, 4 of each per face."""

    def __init__(self):
        self.co, self.no, self.uv = [], [], []

    def add(self, co, uv, no=None):
        co = [np.asarray(c, float) for c in co]
        if no is None:
            n = np.cross(co[2] - co[0], co[3] - co[1])
            no = [n / max(np.linalg.norm(n), 1e-9)] * 4
        self.co += co; self.no += list(no); self.uv += [tuple(u) for u in uv]

    def box(self, a, b, thick, wide=None, uv="timber", row=0, up=(0, 0, 1)):
        """A beam from a to b; its grain runs along it."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a; n = np.linalg.norm(d); d = d / n
        side = np.cross(d, up)
        if np.linalg.norm(side) < .05: side = np.cross(d, (0, 1, 0))
        side = side / np.linalg.norm(side); top = np.cross(side, d)
        s, t = side * (wide or thick) / 2, top * thick / 2
        ring = [a - s - t, a + s - t, a + s + t, a - s + t]
        end = [p + d * n for p in ring]
        u, v, w, h = RECT[uv]
        long = min(1, n / 4.0) if uv == "timber" else 1
        for i in range(4):
            j = (i + 1) % 4
            r = ((row + i) % 10) / 10 if uv == "timber" else 0
            v0, v1 = v + h * (r + .012), v + h * (r + (.088 if uv == "timber" else 1))
            u1 = u + w * (.01 + .98 * long)
            self.add([ring[i], ring[j], end[j], end[i]], [(u + w * .01, v0), (u + w * .01, v1), (u1, v1), (u1, v0)])
        e = [(u + w * .02, v + h * .02), (u + w * .04, v + h * .02), (u + w * .04, v + h * .06), (u + w * .02, v + h * .06)]
        self.add(ring[::-1], e); self.add(end, e)

    def lathe(self, profile, centre, rect, segments=24, polar=True):
        """Turn (height, radius) round a vertical axis, with a disc picture."""
        u, v, w, h = RECT[rect]
        arc = [0]
        for (h0, r0), (h1, r1) in zip(profile, profile[1:]): arc.append(arc[-1] + math.hypot(h1 - h0, r1 - r0))
        rad = [.5 * (1 - x / arc[-1]) for x in arc]
        for i in range(len(profile) - 1):
            (h0, r0), (h1, r1) = profile[i], profile[i + 1]
            n0 = np.array((h1 - h0, r0 - r1)); n0 = n0 / np.linalg.norm(n0)
            for k in range(segments):
                a = [2 * math.pi * (k + d) / segments for d in (0, 1)]
                pt = lambda t, z, r: np.array((centre[0] + r * math.sin(t), centre[1] - r * math.cos(t), z))
                tex = lambda t, q: (u + w * (.5 + q * math.sin(t)), v + h * (.5 - q * math.cos(t)))
                nn = lambda t: np.array((n0[0] * math.sin(t), -n0[0] * math.cos(t), n0[1]))
                self.add([pt(a[0], h0, r0), pt(a[1], h0, r0), pt(a[1], h1, r1), pt(a[0], h1, r1)],
                         [tex(a[0], rad[i]), tex(a[1], rad[i]), tex(a[1], rad[i + 1]), tex(a[0], rad[i + 1])],
                         [nn(a[0]), nn(a[1]), nn(a[1]), nn(a[0])])


def wall_quad(q, part, a0, a1, h0, h1, inner=0.0):
    """One piece of wall; with `inner` it is the inside face that far behind the outside."""
    pts = [(a0, h0), (a1, h0), (a1, h1), (a0, h1)]
    no = [normal(part, a, h) for a, h in pts]
    co = [wall(part, a, h) for a, h in pts]
    if inner:
        flat = [n * (1, 1, 0) / np.linalg.norm(n[:2]) for n in no]
        q.add([c - n * inner for c, n in zip(co, flat)][::-1], [plain_uv(a, h) for a, h in pts][::-1], [-n for n in flat][::-1])
    else:
        q.add(co, [wall_uv(part, a, h) for a, h in pts], no)


DOME = [(4.6, 1.30), (4.6, 1.41), (4.95, 1.40), (4.98, 1.31), (5.25, 1.23), (5.5, 1.07), (5.7, .87), (5.87, .6), (5.98, .28), (6.03, 0)]
DOME_PORCH = [(4.87, .98), (4.87, 1.09), (5.15, 1.08), (5.18, 1.02), (5.4, .95), (5.6, .83), (5.77, .65), (5.9, .42), (5.98, .2), (6.02, 0)]
DOME_ROOF = [(6.83, .86), (7.0, .8), (7.11, .7), (7.23, .5), (7.31, .3), (7.345, 0)]
AXIS = (0, -.15)
RING, RING_IN, RING_Z, ROOF_Z, STEP = 3.74, 3.42, (6.22, 6.86), 6.62, 1.62


def dome(name):
    q = Quads()
    if name == "domeroof": q.lathe(DOME_ROOF, AXIS, name, 20)
    elif name == "domeporch": q.lathe(DOME_PORCH, (0, -4.3), name, 20)
    else: q.lathe(DOME, (int(name[4:]) * 4.37, -.15), name)
    return q


def ring(k, n=48):
    """One of n pieces of the blue iron ring."""
    q = Quads(); a = [2 * math.pi * (k + d) / n for d in (0, 1)]
    p = lambda t, r, z: np.array((AXIS[0] + r * math.sin(t), AXIS[1] - r * math.cos(t), z))
    o = lambda t, s=1: np.array((s * math.sin(t), -s * math.cos(t), 0))
    f = lambda rect, d, e: (RECT[rect][0] + RECT[rect][2] * (k + d) / n, RECT[rect][1] + RECT[rect][3] * e)
    z0, z1 = RING_Z
    q.add([p(a[0], RING, z0), p(a[1], RING, z0), p(a[1], RING, z1), p(a[0], RING, z1)], [f("ring", 0, 0), f("ring", 1, 0), f("ring", 1, 1), f("ring", 0, 1)], [o(a[0]), o(a[1]), o(a[1]), o(a[0])])
    q.add([p(a[0], RING, z1), p(a[1], RING, z1), p(a[1], RING_IN, z1), p(a[0], RING_IN, z1)], [f("rim", 0, 0), f("rim", 1, 0), f("rim", 1, 1), f("rim", 0, 1)])
    q.add([p(a[0], RING_IN, z1), p(a[1], RING_IN, z1), p(a[1], RING_IN, ROOF_Z), p(a[0], RING_IN, ROOF_Z)], [f("rim", 0, 1), f("rim", 1, 1), f("rim", 1, 0), f("rim", 0, 0)])
    q.add([p(a[0], RING_IN, z0), p(a[1], RING_IN, z0), p(a[1], RING, z0), p(a[0], RING, z0)], [f("rim", 0, 1), f("rim", 1, 1), f("rim", 1, 0), f("rim", 0, 0)])
    return q


def roof(k, n=32):
    """One of n slices of the roof: the low part, the brick step and the raised part."""
    q = Quads(); a = [2 * math.pi * (k + d) / n for d in (0, 1)]
    u, v, w, h = RECT["roof"]
    p = lambda t, r, z: np.array((AXIS[0] + r * math.sin(t), AXIS[1] - r * math.cos(t), z))
    tex = lambda t, r: (u + w * (.5 + .5 * r / 3.6 * math.sin(t)), v + h * (.5 - .5 * r / 3.6 * math.cos(t)))
    top = ROOF_Z + .22
    for r0, r1, z in ((RING_IN + .02, STEP, ROOF_Z), (STEP, .0, top)):
        q.add([p(a[0], r0, z), p(a[1], r0, z), p(a[1], r1, z), p(a[0], r1, z)], [tex(a[0], r0), tex(a[1], r0), tex(a[1], r1), tex(a[0], r1)], [np.array((0, 0, 1.))] * 4)
    b = [k * 360 / n * .28, (k + 1) * 360 / n * .28]
    q.add([p(a[0], STEP, ROOF_Z), p(a[1], STEP, ROOF_Z), p(a[1], STEP, top), p(a[0], STEP, top)], [plain_uv(b[0], 2.03), plain_uv(b[1], 2.03), plain_uv(b[1], 2.3), plain_uv(b[0], 2.3)])
    return q


def ogive(half, low, spring, apex, steps=6):
    """Pointed arch from the lower left corner round to the lower right one."""
    left = [(-half, low), (-half, (low + spring) / 2), (-half, spring)]
    for i in range(1, steps + 1):
        t = i / steps
        left.append((-half * (1 - t * t), spring + (apex - spring) * t))
    return left + [(-x, z) for x, z in left[-2::-1]]


def opening(name):
    """Stone frame of the door or of a window; returns its stones, lowest first."""
    if name == "door":
        o = np.array((0, -5.53, 0.)); right = np.array((1., 0, 0)); out = np.array((0, -1., 0)); lean = np.zeros(3)
        outer, inner, depth, back, span = ogive(1.07, 0, 1.54, 3.12), ogive(.64, 0, 1.5, 2.57), .7, .32, (1.2, 0, 3.2)
    else:
        side = int(name[6:]); a = 32.8 * side
        o = wall("body", a, 0) * (1, 1, 0); n = normal("body", a, 3) * (1, 1, 0); out = n / np.linalg.norm(n)
        right = np.array((-out[1], out[0], 0)); lean = np.array((0, .27 / -out[1], 0)) - side * .086 * right; o = o + out * .27 - side * .09 * right
        outer, inner, depth, back, span = ogive(.80, 1.74, 3.3, 4.70), ogive(.44, 2.08, 3.0, 4.14), .5, .3, (.9, 1.45, 4.95)
    u, v, w, h = RECT[name]
    P = lambda x, z, d=0: o + right * x + lean * z - out * d + np.array((0, 0, z))
    T = lambda x, z: (u + w * (.5 + .5 * x / span[0]), v + h * (z - span[1]) / (span[2] - span[1]))
    M = lambda i, t: T(*[outer[i][k] + (inner[i][k] - outer[i][k]) * t for k in (0, 1)])  # between the two outlines
    stones = []
    for i in range(len(outer) - 1):
        (x0, z0), (x1, z1), (a0, b0), (a1, b1) = outer[i], outer[i + 1], inner[i], inner[i + 1]
        q = Quads()
        q.add([P(x0, z0), P(a0, b0), P(a1, b1), P(x1, z1)], [T(x0, z0), T(a0, b0), T(a1, b1), T(x1, z1)])
        q.add([P(x1, z1), P(x1, z1, depth), P(x0, z0, depth), P(x0, z0)], [M(i + 1, .08), M(i + 1, .4), M(i, .4), M(i, .08)])
        q.add([P(a0, b0), P(a0, b0, back), P(a1, b1, back), P(a1, b1)], [M(i, .92), M(i, .6), M(i + 1, .6), M(i + 1, .92)])
        stones.append(((z0 + z1) / 2, q))
    fill = Quads()  # the door leaf, or the dark of the window
    for i in range(len(inner) // 2):
        (x0, z0), (x1, z1) = inner[i], inner[i + 1]
        fill.add([P(x0, z0, back), P(-x0, z0, back), P(-x1, z1, back), P(x1, z1, back)], [T(x0, z0), T(-x0, z0), T(-x1, z1), T(x1, z1)])
    if name != "door":  # sill
        q = Quads(); (x0, z0), (x1, z1) = outer[0], inner[0]
        q.add([P(x0, z0), P(-x0, z0), P(-x1, z1), P(x1, z1)], [T(x0, z0), T(-x0, z0), T(-x1, z1), T(x1, z1)])
        q.add([P(x0, z0, depth), P(-x0, z0, depth), P(-x0, z0), P(x0, z0)], [T(x0, z0 + .1), T(-x0, z0 + .1), T(-x0, z0), T(x0, z0)])
        q.add([P(x1, z1), P(-x1, z1), P(-x1, z1, back), P(x1, z1, back)], [T(x1, z1 - .05), T(-x1, z1 - .05), T(-x1, z1), T(x1, z1)])
        stones.append((z0, q))
    return sorted(stones, key=lambda s: s[0]), fill


def finished(body=56, tower=18, porch=16):
    """The finished building as one list of quads."""
    q = Quads()

    def join(o): q.co += o.co; q.no += o.no; q.uv += o.uv
    for part, n, rows in (("body", body, 5), ("tower-1", tower, 3), ("tower1", tower, 3), ("porch", porch, 4)):
        lo, hi = ARC[part]; top = WALL_TOP[part]
        for i in range(n):
            for j in range(rows):
                if in_doorway(part, lo + (hi - lo) * (i + .5) / n, top * (j + .5) / rows): continue
                wall_quad(q, part, lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n, top * j / rows, top * (j + 1) / rows)
    for name in ("dome-1", "dome1", "domeporch", "domeroof"): join(dome(name))
    for k in range(48): join(ring(k))
    for k in range(32): join(roof(k))
    for name in ("door", "window-1", "window1"):
        stones, fill = opening(name); join(fill)
        for _, s in stones: join(s)
    return q


def to_object(q, name, bpy, merge=True):
    n = len(q.co)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(c) for c in q.co], [], [tuple(range(i, i + 4)) for i in range(0, n, 4)])
    layer = mesh.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.array(q.uv, np.float32).ravel())
    for f in mesh.polygons: f.use_smooth = True
    mesh.normals_split_custom_set_from_vertices([tuple(v) for v in q.no])
    o = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(o)
    return o
