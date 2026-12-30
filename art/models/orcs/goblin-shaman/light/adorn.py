"""What the Goblin Shaman wears and the Goblin does not, high detail and light, painted by the approved views (T680). No Tripo.

    blender -b --factory-startup --python-exit-code 1 -P adorn.py -- <bare.glb> <views/body dir> <out dir>

Crown of nine feathers, small beast skull, thin bones and shells, apron of eight bones on leather, crystal, locks of grey hair. Everything
stands where the drawings have it: `yz` turns a pixel of front.png (2000 px tall, 1650 px for 1) into a place on the model of `bare.py`,
front +X, his left +Y, up +Z. Both models take their colours from one picture, `sheet`. Writes adorn-high.glb and adorn-light.glb.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import load_high

src, views, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True)
body = load_high(src); bm = bmesh.new(); bm.from_mesh(body.data); TREE = BVHTree.FromBMesh(bm); bm.free(); bpy.ops.wm.read_factory_settings(use_empty=True)
UNIT = 1650; SIZE = 2048


def view(name):
    im = Image.open(os.path.join(views, name + '.png')).convert('RGB'); ink = np.asarray(im).min(2) < 245; r, c = np.where(ink.sum(1) > 3)[0], np.where(ink.sum(0) > 3)[0]
    im = im.crop((c[0], r[0], c[-1] + 1, r[-1] + 1)); return np.asarray(im.resize((round(im.width * 2000 / im.height), 2000), Image.LANCZOS), np.float32) / 255


def bleed(a, ok, times=40):
    """Colour of the figure over the white round it, so that no edge is white."""
    a, ok = a.copy(), ok.copy()
    for _ in range(times):
        s, k = np.zeros_like(a), np.zeros(ok.shape, np.float32)
        for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1)): o = np.roll(ok, d, x); s += np.roll(a, d, x) * o[..., None]; k += o
        new = ~ok & (k > 0); a[new] = (s / np.maximum(k, 1)[..., None])[new]; ok |= new
    return a


def resize(a, w, h): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
def shrink(m, k):
    for _ in range(k): m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return m


front, back, left = view('front'), view('back'), view('left'); sheet = np.full((SIZE, SIZE, 3), .3, np.float32)
def put(a, x, y): sheet[y:y + a.shape[0], x:x + a.shape[1]] = a


# --- the picture: front of the crown, apron, side of the skull, three feathers, hair, leather, crystal
def cut(pic, c0, c1, r0, r1, k, x, y):
    a = pic[r0:r1, c0:c1]; a = bleed(a, shrink(a.min(2) < .93, 2)); put(resize(a, round((c1 - c0) * k), round((r1 - r0) * k)), x, y); return lambda c, r: ((x + (c - c0) * k) / SIZE, 1 - (y + (r - r0) * k) / SIZE)


on_front, on_apron, on_side = cut(front, 360, 1060, 0, 540, 1.5, 0, 0), cut(front, 588, 814, 1130, 1612, 2, 1060, 0), cut(left, 30, 270, 240, 530, 2, 1530, 0)
on_leather, on_gem = cut(back, 700, 930, 885, 1062, 1.5, 1060, 1100), cut(front, 675, 727, 846, 942, 3, 1790, 600)

sheet[1100:1366, 1060:1405] *= np.array([.52, .46, .42], np.float32)                                        # the back of the apron: the leather of his jerkin, dark as the front
rough = np.random.default_rng(1).uniform(.55, 1.45, (2 * 36, 452, 1)); sheet[:2 * 36, 1060:1512] = np.apply_along_axis(lambda v: np.convolve(v, np.ones(5) / 5, 'same'), 1, np.array([.150, .098, .072]) * rough)      # over the first bone the drawing has the edge of the buckle

def strands(w=560, h=420):
    """Grey hair as in the views, darker at the root: drawn here, for theirs has the blue of the back between the locks."""
    g = np.random.default_rng(7); t = np.linspace(0, 1, h)[:, None]; u = np.arange(w)[None]; v = np.full((h, w), .15, np.float32)
    for x, wide, light, bow, turn in zip(g.uniform(0, w, 330), g.uniform(1.3, 4.2, 330), np.sort(g.uniform(.20, .64, 330)) * g.uniform(.8, 1.15, 330), g.normal(0, 7, 330), g.uniform(0, 6, 330)):
        d = (u - x - bow * np.sin(t * 3.5 + turn) + w / 2) % w - w / 2; k = np.exp(-.5 * (d / wide) ** 2) * np.interp(t, [0, .06, 1], [.4, 1, 1]); v += (light * (1 - .35 * abs(d) / wide * (d > 0)) - v) * np.clip(k, 0, 1) ** .8
    return (np.clip(v, .08, .7) * np.interp(t, [0, .12, .35], [.45, .7, 1.]))[..., None] * np.array([1.04, 1., .93])


put(strands(), 1060, 1400); on_hair = lambda u, t: ((1064 + 552 * u) / SIZE, 1 - (1404 + 410 * t) / SIZE)


def feather(pic, tip, base, half, wide=None):
    """A feather of the drawing laid straight, tip up: 240 x 1000 px and its shape."""
    tip, base = np.array(tip, float), np.array(base, float); a = base - tip; n = np.array([-a[1], a[0]]) / np.hypot(*a); u, t = np.meshgrid((np.arange(240) + .5) / 120 - 1, (np.arange(1000) + .5) / 1000)
    c = tip[0] + a[0] * t - n[0] * u * half; r = tip[1] + a[1] * t - n[1] * u * half; c, r = np.clip(c, 0, pic.shape[1] - 2), np.clip(r, 0, pic.shape[0] - 2); i, j = r.astype(int), c.astype(int); f, g = (r - i)[..., None], (c - j)[..., None]
    p = pic[i, j] * (1 - f) * (1 - g) + pic[i, j + 1] * (1 - f) * g + pic[i + 1, j] * f * (1 - g) + pic[i + 1, j + 1] * f * g; ink = p.min(2) < .80
    if wide is not None: ink &= abs(u) < wide[:, None] * 1.04
    return p, ink


A, ma = feather(back, (807.7, 0), (804, 393), 62)
edge = np.array([np.max(np.where(m)[0] / 120 - 1) if m.any() else 0 for m in ma]); edge = np.maximum(edge, [np.max(1 - np.where(m)[0] / 120) if m.any() else 0 for m in ma]); k = np.ones(41) / 41; edge = np.convolve(np.pad(edge, 20, 'edge'), k, 'valid')
low = np.linspace(0, 1, 1000); taper = np.interp(low, [0, .62, .80, .97, 1], [1, 1, .72, .10, .06]); edge = np.minimum(edge, taper); ma &= abs((np.arange(240) + .5) / 120 - 1)[None] < edge[:, None]
B, mb = feather(front, (700, 0), (702, 400), 62, edge); C, mc = feather(back, (976.7, 55), (850, 403), 55, edge)
mb[560:] = ma[560:]; w = np.clip((np.arange(1000) - 500) / 60, 0, 1)[:, None, None]; B = B * (1 - w) + A * w                                    # below, the skull of the drawing stands before it
MASK, SPOT = [ma, mb, mc], []
for i, (p, m) in enumerate(((A, ma), (B, mb), (C, mc))):
    p = bleed(p, shrink(m & (p.min(2) < .50), 3), 90); lum = p.mean(2, keepdims=True); blue = np.clip((p[..., 2] - p[..., 0] - .05) / .08, 0, 1)[..., None]; p = p * 1.22 + blue * np.array([-.01, .015, .10], np.float32)                                    # the team colour must be seen from the game camera
    put(p, 20 + i * 260, 1000); SPOT.append((20 + i * 260, 1000))

yz = lambda c, r: ((c - 700) / UNIT, .38 + (548 - r) / UNIT)
F = lambda x, y: (360 + x / 3, y / 3)                                                                       # a place on the crown of the drawing, enlarged three times
MESH = {True: ([], [], []), False: ([], [], [])}                                                            # points, faces, uv of each corner


def add(fine, points, faces, uvs):
    P, Q, U = MESH[fine]; n = len(P); P.extend(tuple(map(float, p)) for p in points); Q.extend(tuple(i + n for i in f) for f in faces); U.extend(uvs)


def grid(fine, at, uv, rows, cols, turn=False, ring=False):
    """at(i, j) and uv(i, j) over a grid; ring: the last column meets the first."""
    n = cols if ring else cols + 1; P = [at(i, j) for i in range(rows + 1) for j in range(n)]; Q, U = [], []
    for i in range(rows):
        for j in range(cols):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q[::-1] if turn else q; Q.append(tuple(a * n + b % n for a, b in q)); U.append([uv(a, b) for a, b in q])
    add(fine, P, Q, U)


# --- feathers ----------------------------------------------------------------------------------------------------------------
FEATHERS = [  # base and tip on the drawing, depth of base and tip, look, mirrored, layer
    ((700, 402), (700, 2), .004, .012, 0, 0, 0), ((668, 392), (536, 55), .000, -.030, 2, 1, -1), ((732, 392), (863, 55), .000, -.030, 2, 0, -1),
    ((640, 405), (419, 172), -.006, -.066, 1, 0, 1), ((762, 405), (998, 146), -.006, -.066, 1, 1, 1), ((622, 424), (373, 282), -.016, -.092, 0, 1, 0), ((780, 424), (1040, 274), -.016, -.092, 0, 0, 0),
    ((612, 452), (428, 380), -.026, -.090, 2, 0, 1), ((792, 452), (974, 378), -.026, -.090, 2, 1, 1)]
def outline(m, notches=3):
    """The shape of a feather in few points: its widest places, and the deepest cuts of each side."""
    h, pts = {}, []
    for s in (1, -1):
        w = np.array([(np.max(np.where(r)[0]) / 120 - 1 if s > 0 else 1 - np.min(np.where(r)[0]) / 120) if r.any() else 0 for r in m]); w = np.maximum(w, .03); t = np.arange(1000)
        env = np.array([w[max(0, i - 45):i + 46].max() for i in t]); deep = env - w; own = [(0.0, .0)]; cuts = []
        for i in np.argsort(-deep):
            if len(cuts) == notches: break
            if 240 < i < 660 and deep[i] > .10 and all(abs(i - c) > 130 for c in cuts): cuts.append(int(i))
        keep = {28: max(w[28], .10), 85: max(w[85], .3), 190: env[190], 330: env[330], 620: env[620], 830: env[830], 1000: .05}
        for c in cuts: keep = {k: v for k, v in keep.items() if abs(k - c) > 45}; keep[max(c - 42, 20)] = env[max(c - 42, 20)]; keep[c] = max(w[c], .30); keep[min(c + 30, 990)] = env[min(c + 30, 990)]
        h[s] = [(k / 1000, s * keep[k]) for k in sorted(keep)]
    return [(0, 0)] + h[1] + h[-1][::-1]


for (b, t, xb, xt, look, flip, layer) in FEATHERS:
    b, t = (Vector((x, *yz(*p))) for p, x in ((b, xb), (t, xt))); b.x += layer * .004; t.x += layer * .004; a = t - b; L = a.length; a.normalize(); wide = .0375 * min(1, L / .235) ** .5
    n = (Vector((1, 0, 0)) - a * a.x).normalized(); sunk = TREE.find_nearest(b); deep = (sunk[0] - sunk[1] * .008 - b) if (b - sunk[0]).dot(sunk[1]) > -.004 else Vector(); s = a.cross(n) * -1; m = MASK[look]; x0, y0 = SPOT[look]                      # n: its front; s: to his left
    def place(u, v, side, thick): bow = .010 * math.sin(v * math.pi) - .022 * abs(u) ** 1.2; return b + a * (L * (1 - v)) + s * (u * wide) + n * (bow + side * thick) + deep * max(0, (v - .80) / .20) ** 2      # folded along the quill, seen from the side too; its foot is in the cap
    def paint(u, v): u = -u if flip else u; return (x0 + 120 + u * 120) / SIZE, 1 - (y0 + v * 1000) / SIZE
    sign = -1 if flip else 1
    R, K = 200, 48; cell = m[(np.arange(R) * 1000 // R + 2)][:, (np.arange(K) * 240 // K + 2)]
    for side in (1, -1):                                                                                    # high: every barb of the drawing
        P, ix, Q, U = [], {}, [], []
        def pt(i, j):
            if (i, j) not in ix: u = (j / K * 2 - 1) * sign; ix[i, j] = len(P); P.append(place(u, i / R, side, .0009 + .0016 * math.exp(-(u / .07) ** 2)))
            return ix[i, j]
        for i, j in zip(*np.nonzero(cell)):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q[::-1] if (side * sign) > 0 else q; Q.append(tuple(pt(*c) for c in q)); U.append([paint((c[1] / K * 2 - 1) * sign, c[0] / R) for c in q])
        add(True, P, Q, U)
    poly = [(v, u * sign) for v, u in outline(m)]; tip = poly[0]; k_ = (len(poly) - 1) // 2; halves = [poly[1:k_ + 1], poly[k_ + 1:][::-1]]; spine = [.33, .68]          # light: closed, front and back meet at the outline
    P = [place(u, v, 0, 0) for v, u in poly] + [place(0, v, side, .0022) for side in (1, -1) for v in spine]; places_ = poly + [(v, 0) for _ in (0, 1) for v in spine]; Q = []; n_ = len(poly)
    ways = [list(range(1, k_ + 1)), list(range(n_ - 1, k_, -1))]
    for q_, side in enumerate((1, -1)):
        c0, c1 = n_ + 2 * q_, n_ + 2 * q_ + 1
        for h_, way in enumerate(ways):
            f = [0] + way; vs = [places_[i][0] for i in f]; ring_ = []
            for i, j in zip(f, f[1:]): ring_.append((i, j, c0 if (places_[i][0] + places_[j][0]) / 2 < .5 else c1))
            turn_ = next(i for i, t_ in enumerate(ring_) if t_[2] == c1); ring_.insert(turn_, (ring_[turn_][0], c1, c0))
            Q += [t_ if (side * sign > 0) == (h_ == 0) else t_[::-1] for t_ in ring_]
        e = (ways[0][-1], ways[1][-1], c1); Q.append(e[::-1] if side * sign > 0 else e)
    good = Q[0]; nn = (P[good[1]] - P[good[0]]).cross(P[good[2]] - P[good[0]]); Q = [f[::-1] for f in Q] if (nn.dot(n) < 0) else Q
    add(False, P, Q, [[paint(places_[i][1], places_[i][0]) for i in f] for f in Q])

# --- the skull ---------------------------------------------------------------------------------------------------------------
ROWS = [372, 380, 392, 404, 414, 426, 440, 455, 464, 471, 482, 494, 508]; HALF = [9, 10, 22, 40, 52, 58, 57, 59, 55, 30, 24, 19, 13]; FACE = [118, 116, 110, 98, 84, 71, 62, 57, 54, 51, 48, 45, 43]
def skull(fine):
    n, k = (110, 72) if fine else (9, 6); rows = np.linspace(372, 508, n + 1) if fine else np.array([372, 392, 408, 424, 440, 458, 470, 484, 496, 508]); ts = np.linspace(-1, 1, k + 1)
    def at(i, j):
        r, t = rows[i], ts[j]; h, col = np.interp(r, ROWS, HALF), np.interp(r, ROWS, FACE); y, z = yz(701 + t * h, r); x = .1317 - (col - 3) / UNIT + .017 - .036 * abs(t) ** 2.4
        for c, q, w, v, d in ((659, 428, 12, 14, .012), (743, 428, 12, 14, .012), (701, 482, 9, 13, .009)): e = ((701 + t * h - c) / w) ** 2 + ((r - q) / v) ** 2; x -= d * math.exp(-e ** 1.6)
        return x, y, z
    def uv(i, j):
        r, t = rows[i], ts[j]; h = np.interp(r, ROWS, HALF); return on_front(701 + t * h * .90, min(r, 505))
    grid(fine, at, uv, n, k); add(fine, [at(n, j) for j in range(k + 1)], [tuple(range(k + 1))[::-1]], [[uv(n // 2, j) for j in range(k + 1)][::-1]])


# --- thin bones, spine and shells: tubes and eggs with the paint of the drawing that lies on them ---------------------------------
def tube(fine, path, radii, sides=None, steps=None, squeeze=.75):
    """path: (place on the enlarged drawing, depth); radii in its pixels."""
    sides, steps = sides or (20 if fine else 5), steps or (24 if fine else len(path) - 1); q = np.linspace(0, len(path) - 1, steps + 1); idx = np.arange(len(path)); X, Y, D = (np.interp(q, idx, [p[i] for p in path]) for i in range(3)); r = np.interp(q, idx, radii)
    mid = [Vector((d, *yz(*F(x, y)))) for x, y, d in zip(X, Y, D)]; way = [(mid[min(i + 1, steps)] - mid[max(i - 1, 0)]).normalized() for i in range(steps + 1)]
    def frame(i): n = (Vector((1, 0, 0)) - way[i] * way[i].x).normalized(); return n, way[i].cross(n)
    def at(i, j): n, s = frame(i); g = 2 * math.pi * j / sides; k = r[i] / 3 / UNIT; return mid[i] + n * (math.cos(g) * k) + s * (math.sin(g) * k)
    def uv(i, j): s = frame(i)[1]; g = 2 * math.pi * j / sides; k = math.sin(g) * r[i] * squeeze; return on_front(*F(X[i] + s.y * k, Y[i] - s.z * k))
    grid(fine, at, uv, steps, sides, ring=True, turn=True)
    P = [at(steps, j) for j in range(sides)]; add(fine, P, [tuple(range(sides))], [[uv(steps, j) for j in range(sides)]])


def egg(fine, x, y, d, rx, ry, tilt, deep):
    n, k = (16, 28) if fine else (3, 6); c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def spot(i, j): a, g = math.pi / 2 * i / n * .98 + .02, 2 * math.pi * j / k; u, v = math.cos(g) * math.sin(a), math.sin(g) * math.sin(a); return u * rx * c - v * ry * s, u * rx * s + v * ry * c, math.cos(a)
    def at(i, j): u, v, h = spot(i, j); return (d + h * deep, *yz(*F(x + u, y + v)))
    def uv(i, j): u, v, h = spot(i, j); return on_front(*F(x + u * .9, y + v * .9))
    grid(fine, at, uv, n, k, ring=True, turn=True); add(fine, [at(n, j) for j in range(k)] + [(d - .016, *yz(*F(x, y)))], [((j + 1) % k, j, k) for j in range(k)], [[uv(n, (j + 1) % k), uv(n, j), uv(n, j)] for j in range(k)])      # its back


def crown(fine):
    skull(fine)
    tube(fine, [(930, 1215, .060), (856, 1035, .046), (790, 890, .036), (722, 768, .022)], [30, 34, 27, 5]); tube(fine, [(1160, 1215, .060), (1236, 1030, .046), (1312, 880, .036), (1396, 735, .022)], [30, 34, 27, 5])
    tube(fine, [(850, 1295, .058), (745, 1175, .040), (640, 1060, .016), (566, 975, -.004)], [32, 30, 19, 10]); tube(fine, [(745, 1215, .036), (634, 1180, .020)], [20, 9], steps=None if fine else 1)
    tube(fine, [(1205, 1300, .058), (1322, 1185, .040)], [32, 26], steps=None if fine else 1); tube(fine, [(1300, 1250, .046), (1555, 1168, .004)], [18, 10], steps=None if fine else 1)
    tube(fine, [(1032, 1130, .072), (1036, 1000, .058), (1050, 925, .050), (1062, 826, .040)], [32, 42, 78, 34])
    for x, y, rx, ry, t in ((775, 1090, 66, 112, -18), (935, 1050, 66, 100, -8), (1142, 1040, 66, 100, 8), (1312, 1085, 66, 112, 18)): egg(fine, x, y, .030, rx, ry, t, .024)


# --- apron ---------------------------------------------------------------------------------------------------------------------
BONES = [1180, 1236, 1292, 1349, 1406, 1458, 1504, 1557]; LEATHER = .046
def apron(fine):
    k = 24 if fine else 1; r1, h = 1604, 104; rows = [1116, *np.linspace(1141, r1, 48 if fine else 5)]; n = len(rows) - 1; row = lambda i, j: rows[i] + ragged(j) * i / n   # it begins behind the buckle
    sides_ = {}; ragged = lambda j: (4 * math.sin(j * 2.1) + 3 * math.sin(j * 5.3)) if fine else 0
    for side in (1, -1):
        def at(i, j): r = row(i, j); y, z = yz(701 + (j / k * 2 - 1) * h, r); return LEATHER + side * .0025 - .004 * (j / k * 2 - 1) ** 2 * fine - .002 * (not fine), y, z
        def uv(i, j): return on_apron(701 + (j / k * 2 - 1) * h * .97, max(rows[i], 1141 + 2 * i)) if side > 0 else on_leather(706 + 218 * j / k, 888 + 170 * abs((4 * i / n) % 2 - 1))
        grid(fine, at, uv, n, k, turn=side < 0); sides_[side] = [at(i, 0) for i in range(n + 1)] + [at(n, j) for j in range(1, k + 1)] + [at(i, k) for i in range(n - 1, -1, -1)] + [at(0, j) for j in range(k - 1, 0, -1)]
    a_, b_ = sides_[1], sides_[-1]; t_ = len(a_); add(fine, a_ + b_, [(i, i + t_, (i + 1) % t_ + t_, (i + 1) % t_) for i in range(t_)], [[on_leather(712 + 20 * (i % 9 + d) / 9, 900 + 9 * e) for d, e in ((0, 0), (0, 1), (1, 1), (1, 0))] for i in range(t_)])      # its edge
    for r in BONES:
        half = 100 - max(0, (r - 1400) / 157 * 7); S = np.linspace(-1, 1, 61) if fine else np.array([-1, -.80, -.45, .45, .80, 1]); m = 24 if fine else 5
        thick = lambda s: np.interp(abs(s), [0, .45, .72, .86, .95, 1], [13, 13.5, 18, 22, 20, 12 if fine else 17])
        def spot(i, j): s = S[i]; g = 2 * math.pi * j / m; t = thick(s); up = math.sin(g); lobe = 1 - (.16 * max(0, abs(s) - .75) / .25 * (1 - abs(up)) if fine else 0); return 701 + s * half * lobe, r - up * t, LEATHER + (.0098 if fine else .0062) + math.cos(g) * t * .92 / UNIT
        def at(i, j): c, q, x = spot(i, j); return (x, *yz(c, q))
        def uv(i, j): c, q, x = spot(i, j); return on_apron(701 + np.clip(c - 701, -.86 * half, .86 * half), r + (q - r) * .62)
        grid(fine, at, uv, len(S) - 1, m, ring=True)
        for e, turn in ((0, 1), (len(S) - 1, -1)): add(fine, [at(e, j) for j in range(m)], [tuple(range(m))[::turn]], [[uv(e, j) for j in range(m)][::turn]])


def touch(y, z, way): h = TREE.ray_cast(Vector((way, y, z)), Vector((-way, 0, 0)))[0]; return h.x if h else 0.
def crystal(fine):
    y, z0 = yz(701, 852); _, z1 = yz(701, 938); zm = z0 + (z1 - z0) * .36; x = max(touch(0, z, 1) for z in np.linspace(z1 + .02, z0 - .01, 5)) - .001; w = 22 / UNIT; m = 6
    ring = [(x + math.cos(g) * .010, math.sin(g) * w, zm) for g in np.arange(m) * 2 * math.pi / m]; P = [(min(x, touch(0, z0, 1) + .003), 0, z0), *ring, (min(x, touch(0, z1, 1) + .004), 0, z1)]; c = lambda p: on_gem(701 + p[1] * UNIT * .85, 548 - (p[2] - .38) * UNIT * 1)
    c = lambda p: on_gem(701 + p[1] * UNIT * .85, min(max(548 + (.38 - p[2]) * UNIT, 856), 934)); Q = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [(m + 1, 1 + (i + 1) % m, 1 + i) for i in range(m)]; add(fine, P, Q, [[c(P[i]) for i in f] for f in Q])


def cast(p, d): h = TREE.ray_cast(Vector(p), Vector(d))[0]; return np.array(h) if h else None
def smooth(a, k):
    """Along the first axis, the ends held."""
    if k < 1: return a
    w = np.exp(-.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); w /= w.sum(); return np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3 * k, 'edge'), w, 'valid'), 0, a)


def drape(roots, tips, up, n, k):
    """Lines of hair from roots to tips, lifted along `up` (one for each line) over what lies below, evenly beside each other; the first part stays hidden under what covers the root."""
    T = np.linspace(0, 1, n + 1); L = roots[:, None] * (1 - T)[None, :, None] + tips[:, None] * T[None, :, None]; h = np.zeros(L.shape[:2])
    for i in range(len(L)):
        for j, t in enumerate(T):
            if t < .2: continue
            near = [L[i, j]] if k else [L[i, j] * (1 - a - b) + L[min(max(i + di, 0), len(L) - 1), j] * a + L[i, min(max(j + dj, 0), n)] * b for di in (-1, 1) for dj in (-1, 1) for a in (0, .25, .5) for b in (0, .25, .5)]      # wide faces look for lumps between their corners too
            far = .032 + .020 * (up[i][0] < -.6); high = [np.clip((q - v) @ up[i], -.03, far) for v in [L[i, j]] + near for q in [cast(v + up[i] * far, -up[i])] if q is not None]; h[i, j] = min(max(high), high[0] + .010) if high else 0
    if k: h = np.max([np.roll(h, d, 0) if d == 0 else np.concatenate([h[max(d, 0):], np.repeat(h[-1:], d, 0)]) if d > 0 else np.concatenate([np.repeat(h[:1], -d, 0), h[:d]]) for d in range(-k // 2, k // 2 + 1)], 0)
    h = smooth(h, k) + (.005 if k else .006) * (T > .2) * (1 - .5 * T); return L + h[..., None] * up[:, None]


def lock(fine, lines, away, u0, u1, under=True):
    """A closed mass of hair over some lines with the same number of points: outside and underside share the border. away: where each line looks."""
    m, n = len(lines), len(lines[0]) - 1; T = np.linspace(0, 1, n + 1); P = np.array(lines); N = np.zeros_like(P)
    for i in range(m):
        for j in range(n + 1): c = np.cross(P[min(i + 1, m - 1), j] - P[max(i - 1, 0), j], P[i, min(j + 1, n)] - P[i, max(j - 1, 0)]); c /= max(np.linalg.norm(c), 1e-9); N[i, j] = c if c @ (np.array(away[i]) + (0, 0, .5)) > 0 else -c
    inner = np.array([0 < i < m - 1 for i in range(m)]); ridge = np.random.default_rng(3).normal(size=m) * .0012 * fine
    top = P + N * ((np.sin(np.pi * np.clip(T * .9 + .08, 0, 1)) * .0055 + ridge[:, None] * T) * inner[:, None])[..., None]; low = P - N * (.001 * inner[:, None] * ((T > 0) & (T < 1)))[..., None]
    w = lambda j, i: on_hair(u0 + (u1 - u0) * i / (m - 1), T[j]); turn = np.cross(top[1, 0] - top[0, 0], top[1, 1] - top[1, 0]) @ N[1, 0] < 0
    grid(fine, lambda j, i: top[i, j], w, n, m - 1, turn=turn)
    if under: grid(fine, lambda j, i: low[i, j], w, n, m - 1, turn=not turn)


def hair(fine):
    """His grey hair: a fringe from under the cap, from one ear round the nape to the other, over the shoulders as the side views have it; and a lock before each shoulder."""
    m, n = (221, 14) if fine else (19, 3); A = np.radians(np.linspace(72, 288, m))
    ends = np.random.default_rng(11).uniform(.72, 1.06, 40); teeth = 27 if fine else 9
    def tooth(i): q = i / (m - 1) * teeth; f = abs((q % 1) * 2 - 1); a, b = ends[int(q)], ends[int(q) + 1]; return (.60 + .40 * f) * (b if q % 1 > .5 else a)      # pointed locks of uneven length
    roots, tips, ups = [], [], []
    for i, g in enumerate(A):
        d = np.array([math.cos(g), math.sin(g), 0]); c = np.array([-.010, 0, 0]); x = .0
        for _ in range(4): z = .300 + .555 * (.025 - x) + .004; r = cast(c + (0, 0, z) + d * .3, -d); x = r[0]
        b = max(0, -d[0]) ** 1.5; roots.append(r - d * .006); q = tooth(i); tips.append(r + d * (.052 - .030 * b) * q + (0, 0, -(.045 + .075 * b) * q)); u = d * (.35 + b) + (0, 0, 1 - .9 * b); ups.append(u / np.linalg.norm(u))
    k = 6 if fine else 0; lines = drape(smooth(np.array(roots), k), np.array(tips), np.array(ups), n, k)
    lock(fine, lines, ups, 0, 1, fine)
    for s in (1, -1):
        k = 41 if fine else 4; roots, tips = [], []
        for i in range(k):
            y = s * (.062 + .020 * i / (k - 1)); h = cast((.3, y, .304), (-1, 0, 0)); x = min(h[0], .055) - .008; q = i / (k - 1) * (4.5 if fine else 1.5) % 1; z = .304 - .082 * (.60 + .40 * abs(q * 2 - 1)); h = cast((x + .05, y * 1.04, z), (-1, 0, 0)); roots.append((x, y, .304)); tips.append((h[0] if h is not None else x, y * 1.04, z))
        k = 8 if fine else 0; L = drape(np.array(roots), np.array(tips), np.tile([1., 0, 0], (len(roots), 1)), n, k); lock(fine, L, [(1, 0, 0)] * len(L), .1 if s > 0 else .5, .3 if s > 0 else .7)


for fine in (True, False): crown(fine); apron(fine); crystal(fine); hair(fine)
def orm(nt, s):
    """Dull all over, as a picture: join_unit.py bakes from pictures."""
    i = bpy.data.images.get('dull') or bpy.data.images.new('dull', 16, 16, alpha=False)
    if not i.packed_file: i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.tile(np.array([1, .80, 0, 1], np.float32), 256)); i.update(); i.pack()
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], s.inputs['Roughness']); nt.links.new(q.outputs[2], s.inputs['Metallic'])


im = bpy.data.images.new('adorn', SIZE, SIZE, alpha=False); a = np.ones((SIZE, SIZE, 4), np.float32); a[..., :3] = np.clip(sheet, 0, 1)[::-1]; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
for fine, name in ((True, 'adorn-high'), (False, 'adorn-light')):
    P, Q, U = MESH[fine]; me = bpy.data.meshes.new(name); me.from_pydata(P, [], Q); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array([c for f in U for c in f], np.float32).ravel())
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; s = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], s.inputs['Base Color']); orm(nt, s); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); print('STATS', name, len(bm.faces)); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    if not fine: me.set_sharp_from_angle(angle=math.radians(60))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), use_selection=True, export_format='GLB')
