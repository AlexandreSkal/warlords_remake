"""Shape and colours of the high detail Griffon body, from its approved drawings (T504).

    uv run --with numpy,pillow,scipy,scikit-image python3 shape_body.py <views/body folder> <character/sheet.png> <out folder> [voxel]

Tripo's file server refuses downloads here, so this one is ours. Everything is in pixels of the 2048 px drawings:
u along the left view (beak to tail), v down, x to the side from the middle of the animal. The left view gives the
outlines, the front and back views the widths, the view from above the widths of the back. Each point takes its colour
from the drawings that really see it. Writes body.npz and padded drawings for paint.py.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage import measure

views, sheet, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
S = float(sys.argv[4]) if len(sys.argv) > 4 else 3.
MID, GROUND = 1024, 1612
out.mkdir(parents=True, exist_ok=True)


def drawing(path):
    """Colours without the white page (carried out over the rim), outline, and tufts: light stands out, dark lies deep."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255
    on = nd.binary_opening(nd.binary_fill_holes(a.min(2) < .92) if "sheet" not in str(path) else a.min(2) < .92, iterations=2)
    deep = nd.binary_erosion(on, iterations=9)
    core = deep | (nd.binary_erosion(on, iterations=2) & ~nd.binary_dilation(deep, iterations=26) & (a.min(2) < .7))    # thin claws and tips keep theirs
    near = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
    a = a[tuple(near)]
    lum = a.mean(2)
    return a, on, np.clip(nd.gaussian_filter(lum, 2.5) - nd.gaussian_filter(lum, 18), -.16, .16) / .16


pics = {n: drawing(views / f"{n}.png") for n in ("left", "front", "back")}
pics["top"] = drawing(sheet)
for n, (a, _, _) in pics.items():
    Image.fromarray((a * 255).round().astype("uint8")).save(out / f"{n}-full.png")

side = pics["left"][1]
u, v, x = np.arange(90, 1960, S), np.arange(400, 1640, S), np.arange(0, 330, S)
U, V = np.meshgrid(u, v, indexing="ij")
at = V.astype(int), U.astype(int)
table = lambda q, rows: np.interp(q, *zip(*rows))
soft = lambda m, k: nd.gaussian_filter(m.astype(np.float32), k / S)


def melt(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def relief(mask, wide, deep=None, blur=5):
    """A body symmetrical to the middle: outline from the side, half width 'wide'. deep: how far in it reaches that width,
    None for an oval over the whole height."""
    smooth = soft(mask, blur) > .5
    d = (nd.distance_transform_edt(smooth) - nd.distance_transform_edt(~smooth)) * S
    if deep is None:
        top = np.where(smooth.any(1), smooth.argmax(1), 0)
        low = np.where(smooth.any(1), smooth.shape[1] - smooth[:, ::-1].argmax(1), 1)
        j = np.arange(len(v))
        t = np.minimum(j - top[:, None], low[:, None] - 1 - j) * 2 / np.maximum(low - top, 1)[:, None]
        t = np.clip(nd.gaussian_filter(t, (12 / S, 0)), 0, 1)
    else:
        t = np.clip(nd.gaussian_filter(d, 6 / S) / deep, 0, 1)
    half = np.where(d > 0, wide * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)), 0)
    half = nd.gaussian_filter(half, 3 / S)
    X = x[:, None, None]
    return np.where(d > 0, (X - half) * .75, np.hypot(X, d)).astype(np.float32)


G = [g.astype(np.float32) for g in np.broadcast_arrays(x[:, None, None], U[None], V[None])]


def bar(pts, flat=1.):
    """A bent round bar: rows of (x, u, v, radius)."""
    best = None
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float)
        d = b[:3] - a[:3]
        q = [g - c for g, c in zip(G, a)]
        h = np.clip(sum(p * c for p, c in zip(q, d)) / (d @ d + 1e-9), 0, 1)
        s = np.sqrt(sum((p - h * c) ** 2 for p, c in zip(q, d))) - (a[3] + (b[3] - a[3]) * h)
        best = s if best is None else np.minimum(best, s)
    return best.astype(np.float32)


# Trunk: outline of the side view without mane, legs and tail; widths of the view from above.
belly = table(u, [(430, 1080), (520, 1150), (700, 1160), (900, 1152), (1100, 1108), (1250, 1080), (1345, 1100), (1420, 1160), (1560, 1165), (1640, 1090), (1700, 960)])
back = table(u, [(430, 690), (560, 640), (700, 655), (850, 690), (900, 700)])
trunk = side[at] & (V < belly[:, None]) & (V > np.where(u < 900, back, 0)[:, None]) & (U > 430) & (U < 1712) & (V > (U - 1655) * 1.15 + 800)
wide = table(u, [(430, 90), (500, 150), (600, 185), (720, 196), (850, 185), (994, 158), (1100, 148), (1200, 158), (1289, 178), (1380, 196), (1480, 205), (1570, 196), (1630, 168), (1680, 115), (1712, 20)])
field = relief(trunk, wide[:, None])

# Mane: its height gives the width in the front view, its length the width from above.
shot = pics["left"][0][at]
blue = side[at] & (shot[..., 2] > shot[..., 0] * 1.08) & (U < 930) & (V < 1240)
neck = side[at] & (U > 340) & (U < 640) & (V > 560) & (V < 900)
mane = nd.binary_fill_holes(nd.binary_closing(soft(blue | neck, 4) > .5, iterations=round(24 / S)))
front = table(v, [(430, 60), (450, 100), (480, 131), (520, 161), (570, 186), (640, 208), (710, 222), (770, 220), (830, 200), (880, 172), (930, 146), (1000, 112), (1080, 84), (1140, 55), (1190, 28), (1240, 8)])
above = table(u, [(330, 118), (403, 160), (460, 186), (514, 207), (600, 212), (699, 206), (780, 180), (850, 130), (900, 60)])
wm = -np.log(np.exp(-front[None] / 14) + np.exp(-above[:, None] / 14)) * 14
lower = np.clip((V - 800) / 200, 0, 1)                             # the chest is a rounded keel, the neck a full collar
collar = relief(mane, np.maximum(wm, 4), 92 + 30 * lower)
field = melt(field, collar, 7)

# Head and beak.
head = side[at] & (U < 520) & (V < table(u, [(120, 760), (205, 700), (290, 712), (330, 745), (430, 800), (520, 820)])[:, None]) & (V > table(u, [(400, 0), (430, 478), (520, 520)])[:, None])
wh = table(u, [(119, 4), (127, 14), (145, 24), (182, 35), (205, 42), (225, 52), (250, 64), (287, 80), (330, 99), (380, 116), (430, 126), (520, 130)])
low = table(v, [(480, 1.), (590, 1.), (640, .97), (690, .80), (760, .7)])
field = melt(field, relief(head, wh[:, None] * low[None], None, 2.5), 9)
brow = bar([(26, 224, 566, 8), (50, 252, 567, 12), (70, 285, 567, 14), (86, 330, 572, 9)])
field = melt(field, brow, 14)
field = np.maximum(field, -bar([(82, 268, 596, 13), (90, 300, 596, 13)]))        # the socket under the brow
field = np.minimum(field, bar([(57, 283, 592, 19), (58, 288, 592, 19)]))

# Legs: one oval for each height; lengths from the side view, widths from the front view (front legs) and back view.
def rows_of(part):
    got = []
    for h in np.arange(1180, 1612, 8):
        c = np.flatnonzero(side[h, part])
        got.append((h, part.start + c[0], part.start + c[-1]))
    return np.array(got, float)


def leg(upper, part, widths, paw):
    r = rows_of(part)
    r[:, 1:] = nd.gaussian_filter1d(r[:, 1:], .8, axis=0)
    r[r[:, 0] > 1515, 1] += table(r[r[:, 0] > 1515, 0], [(1515, 0), (1545, 34), (1612, 40)])      # toes are apart
    top = np.array(upper, float)
    lengths = np.vstack([top[:, :3], r])
    c0, c1 = (np.interp(v, lengths[:, 0], lengths[:, k]) for k in (1, 2))
    w = np.array([(q[0], q[3], q[4]) for q in upper] + widths, float)
    x0, x1 = (np.interp(v, w[:, 0], w[:, k]) for k in (1, 2))
    c0, c1, x0, x1 = (np.where((v > 1385) & (v < 1520), q, nd.gaussian_filter1d(q, 10 / S)) for q in (c0, c1, x0, x1))
    ru, rx = np.maximum((c1 - c0) / 2, 3), np.maximum((x1 - x0) / 2, 3)
    n = 2.35
    f = ((np.abs(G[1] - (c0 + c1) / 2) / ru) ** n + (np.abs(G[0] - (x0 + x1) / 2) / rx) ** n) ** (1 / n) - 1
    f = f * np.minimum(ru, rx) * .8
    f = melt(np.maximum(f, upper[0][0] - G[2]), np.float32(1e3), 1)
    for dx, claw in ((196, 507), (157, 452), (112, 414), (70, 424)):
        du, sx = paw
        a = dx + sx
        toe = bar([(a, claw + du + 38, 1573, 31), (a - (dx - 131) * .25, claw + du + 78, 1548, 34)])
        f = melt(f, toe, 6)
        f = np.minimum(f, bar([(a, claw + du + 14, 1562, 10), (a, claw + du + 3, 1580, 8), (a, claw + du + 4, 1598, 3)]))
    return np.maximum(f, G[2] - (GROUND - 1)).astype(np.float32)


fore = leg([(735, 660, 690, 150, 170), (770, 600, 760, 110, 215), (830, 540, 800, 80, 256), (900, 512, 800, 60, 275), (980, 500, 782, 40, 270), (1060, 494, 735, 30, 255), (1120, 494, 706, 32, 243)],
           slice(485, 745), [(1200, 47, 234), (1300, 65, 201), (1385, 71, 189), (1395, 60, 192), (1502, 59, 193), (1510, 62, 190), (1525, 58, 196), (1560, 48, 214), (1612, 54, 208)], (0, 0))
hind = leg([(790, 1520, 1560, 130, 150), (830, 1440, 1640, 95, 195), (880, 1385, 1690, 65, 222), (960, 1350, 1706, 55, 236), (1040, 1345, 1690, 52, 239), (1100, 1352, 1642, 55, 239)],
           slice(1380, 1765), [(1200, 68, 238), (1250, 87, 229), (1300, 101, 214), (1350, 96, 218), (1385, 106, 215), (1395, 104, 226), (1502, 104, 227), (1510, 107, 222), (1525, 100, 236), (1560, 90, 257), (1612, 100, 248)], (1081, 43))
tail = bar([(0, 1640, 812, 30), (0, 1690, 842, 32), (0, 1737, 890, 32), (0, 1778, 960, 31), (0, 1805, 1030, 28), (0, 1826, 1100, 27), (0, 1836, 1190, 27), (0, 1850, 1270, 33), (0, 1873, 1345, 42), (0, 1881, 1410, 37), (0, 1888, 1465, 18), (0, 1889, 1496, 3)])
field = melt(field, fore, 16)
field = melt(field, hind, 24)
field = melt(field, tail, 10)

full = np.concatenate([field[:0:-1], field])
p, f, _, _ = measure.marching_cubes(full, 0.)
p = p * S + (-x[-1], u[0], v[0])
part = measure.label(full < 0)
print("solid pieces", part.max(), "corners", len(p), "faces", len(f))


def normals(p):
    t = p[f]
    c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n = np.stack([np.bincount(f.ravel(), np.repeat(c[:, k], 3), len(p)) for k in range(3)], 1)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


edges = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
count = np.bincount(edges.ravel(), minlength=len(p))


def even(q, times, keep=0.):
    q = q.astype(float)
    for _ in range(times):
        m = np.stack([np.bincount(edges[:, 0], q[edges[:, 1], k], len(p)) + np.bincount(edges[:, 1], q[edges[:, 0], k], len(p)) for k in range(q.shape[1])], 1) / count[:, None]
        q = q * keep + m * (1 - keep)
    return q


p = even(p, 3, .4)
no = normals(p)
if (no * (p - p.mean(0))).sum() < 0:
    f = f[:, ::-1]
    no = normals(p)


def seen(a, b, depth):
    """1 where nothing lies in front of the point, looking along 'depth' (small is near)."""
    i, j = ((a - a.min()) / S).astype(int), ((b - b.min()) / S).astype(int)
    z = np.full((i.max() + 1, j.max() + 1), 1e9)
    np.minimum.at(z, (i, j), depth)
    return (depth <= nd.minimum_filter(z, 3)[i, j] + 9 + 6 * S).astype(float)


X, A, B = p.T
hindleg = (A > 1300) & (B > 1060) & (A < 1770)
paws = B > 1375
# where each point lies in each drawing (px)
spot = {"left": (A, B), "front": (MID - X, B), "back": (MID + X, B),
        "top": (850 - X / 1.845, np.interp(A, [123, 205, 420, 880, 1665, 1800, 1960], [90, 133, 212, 484, 938, 1050, 1200]))}
look = {"left": np.abs(no[:, 0]) ** 3 + .02, "front": np.maximum(-no[:, 1], 0) ** 3, "back": np.maximum(no[:, 1], 0) ** 3, "top": np.maximum(-no[:, 2], 0) ** 3}
look["front"] *= seen(X, B, A)
look["back"] *= seen(X, B, -A)
look["top"] *= seen(X, A, B) * (B < 1000) * np.clip((np.interp(A, [450, 560, 900, 980, 1090, 1130, 1480, 1560, 1640, 1700], [400, 225, 215, 165, 165, 400, 210, 160, 85, 40]) - np.abs(X)) / 25, 0, 1)
look["left"] *= .15 + .85 * seen(A, B, -np.abs(X))
# Hind legs from the front: hidden behind the front legs in the drawing, so they take the colours of those.
q = spot["front"][0].copy()
q[hindleg] = MID - np.sign(X[hindleg]) * (np.abs(X[hindleg]) - 43)
look["front"][hindleg] = np.maximum(-no[hindleg, 1], 0) ** 3 * (paws[hindleg])
spot["front"] = (q, B)
foreleg = (A < 760) & (B > 1100)                                   # and front legs from behind those of the hind ones
q = spot["back"][0].copy()
q[foreleg] = MID + np.sign(X[foreleg]) * (np.abs(X[foreleg]) + 43)
spot["back"] = (q, B)
look["back"][foreleg] = np.maximum(no[foreleg, 1], 0) ** 3 * (B[foreleg] > 1330)
look["back"][(A < 760) & (B > 760) & ~foreleg] = 0                 # the back view shows the rump there
look["back"][(A > 760) & (A < 1500) & (B < 1200)] *= .0
look["front"][(A > 560) & ~hindleg] = 0
look["front"][(A > 1500) & ~hindleg] = 0
look["left"][(np.abs(X) < 30) & (B > 1000) & (A < 560)] += .02
# No blue of the mane or tail on the body beside it, and no body colour on them, where the drawings differ a little.
place = np.stack([np.abs(X) / S, (A - u[0]) / S, (B - v[0]) / S])
on_mane = np.clip(.5 - (nd.map_coordinates(collar, place, order=1, mode="nearest") - 7) / 8, 0, 1)
for n, w in look.items():
    a = pics[n][0]
    q = a[spot[n][1].clip(0, a.shape[0] - 1).astype(int), spot[n][0].clip(0, a.shape[1] - 1).astype(int)]
    is_blue = np.clip((q[:, 2] / np.maximum(q[:, 0], .02) - .85) / .2, 0, 1)
    off = (A > 480) & (B < 1330) & ~((A > 1655) & (np.abs(X) < 42))
    w[off] *= (1 - np.abs(is_blue - on_mane.round()))[off] ** 2 + .01
total = sum(look.values())
lift = np.zeros(len(p))
weights = {}
for n, w in look.items():
    w = even((w / total)[:, None], 4)[:, 0]
    weights[n] = w
s = sum(weights.values())
colour = np.zeros((len(p), 3))
for n in weights:
    weights[n] /= s
    a, _, t = pics[n]
    c = [spot[n][1].clip(0, a.shape[0] - 1), spot[n][0].clip(0, a.shape[1] - 1)]
    lift += weights[n] * nd.map_coordinates(t, c, order=1)
    colour += weights[n][:, None] * np.stack([nd.map_coordinates(a[..., k], c, order=1) for k in range(3)], 1)
is_blue = np.clip((colour[:, 2] / np.maximum(colour[:, 0], .02) - 1.05) / .2, 0, 1)
scales = np.clip(1 - np.hypot((A - 640) / 190, (B - 900) / 200), 0, .4) / .4
tall = 2.0 + 7.5 * is_blue * (B < 1230) + 5 * scales + 1.5 * is_blue * (B > 1300)
tall[(A < 330) & (B < 760)] = 1.2
p = p + no * (even((lift * tall)[:, None], 1)[:, 0])[:, None]
p[:, 2] = np.minimum(p[:, 2], GROUND)
np.savez(out / "body.npz", p=p, f=f, **{"w_" + n: w for n, w in weights.items()}, **{"s_" + n: np.stack(q, 1) for n, q in spot.items()},
         **{"n_" + n: np.array(pics[n][0].shape[:2]) for n in pics}, colour=colour)
print("u", p[:, 1].min().round(), p[:, 1].max().round(), "v", p[:, 2].min().round(), p[:, 2].max().round(), "half width", np.abs(p[:, 0]).max().round())
