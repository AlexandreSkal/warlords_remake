"""Shape and paint of the Firebat's body and wing, from the approved drawings of VA02 (T521).

    python3 paint_parts.py <sheet.png> <character-front.png> <side.png> <out folder>

side.png (beside this script) is the drawn side of T517 after `../flatten_body.py side`, twice as large as on the sheet.
Unit: a pixel of the sheet (body 727 long, both wings 1836). x to the side, t from the muzzle back, z up
from the belly. Writes body.npz, body.png, ear.png, ear-back.png, wing.png, wing-under.png for build_firebat.py.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

out = Path(sys.argv[4])
out.mkdir(parents=True, exist_ok=True)
load = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
sheet, face, side = map(load, sys.argv[1:4])
LEN, K = 727.0, 727 / 1448          # side.png: muzzle at x 101, belly at y 728


def step(v, a, b):
    q = np.clip((v - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def smooth(points, n):
    """Curve through (t, value) points, rounded a little."""
    t, v = np.array(points, float).T
    fine = np.linspace(0, LEN, 1455)
    y = np.interp(fine, t, v)
    def round_off(size):
        ker = np.hanning(size)
        return np.convolve(np.pad(y, size // 2, mode="reflect", reflect_type="odd"), ker / ker.sum(), "valid")

    egg = step(fine, 255, 310) * (1 - step(fine, 670, 695))      # the long curves of the body
    return np.interp(n, fine, round_off(27) * (1 - egg) + round_off(111) * egg)


def sample(im, x, y):
    x, y = np.clip(x, 0, im.shape[1] - 1.01), np.clip(y, 0, im.shape[0] - 1.01)
    i, j = x.astype(int), y.astype(int)
    a, b = x - i, y - j
    if im.ndim == 3:
        a, b = a[..., None], b[..., None]
    return (im[j, i] * (1 - a) + im[j, i + 1] * a) * (1 - b) + (im[j + 1, i] * (1 - a) + im[j + 1, i + 1] * a) * b


def blur(im, r):
    """Box blur, twice, in both directions."""
    im = im.astype(np.float64)
    for axis in (0, 1, 0, 1):
        size = im.shape[axis]
        pad = [(0, 0)] * im.ndim
        pad[axis] = (r + 1, r)
        c = np.cumsum(np.pad(im, pad, mode="edge"), axis=axis)
        im = (np.take(c, range(2 * r + 1, 2 * r + 1 + size), axis) - np.take(c, range(size), axis)) / (2 * r + 1)
    return im


# --- shape of the body: half width from above, top and belly from the side
WIDE = [(0, 7), (1, 9), (6, 18), (13, 23.5), (25, 30), (37, 35), (49, 40), (62, 45), (73, 48.5), (85, 51), (97, 52.5), (115, 52), (140, 49), (170, 45),
        (205, 42), (229, 42), (241, 47), (253, 58), (270, 77), (290, 96), (314, 113), (339, 125), (364, 133.5), (389, 138.5), (414, 141.5),
        (439, 144), (464, 145), (489, 145), (514, 143.5), (539, 140), (564, 135.5), (589, 128.5), (614, 119.5), (639, 107), (664, 90), (689, 66), (700, 51),
        (710, 32), (716, 15), (719, 6), (724, 5), (727, 1)]
mask = side.min(2) < 225
TOP, BELLY = [(0, 119)], [(0, 110)]
for t in list(range(4, 60, 7)) + list(range(145, 704, 9)):
    q = np.flatnonzero(mask[:, round(101 + t / K)])
    TOP.append((t, (728 - q[0]) * K)), BELLY.append((t, (728 - q[-1]) * K))
TOP = sorted(TOP + [(60, 178), (83, 188), (105, 190), (122, 185)])
for t in (60, 83, 105, 122):
    BELLY.append((t, (728 - np.flatnonzero(mask[:, round(101 + t / K)])[-1]) * K))
BELLY.sort()
END = (143 + 127) / 2
REAR = [(708, 53), (713, 38), (717, 15), (719, 6), (724, 5), (727, 1)]      # closes round, with the tiny point
TOP, BELLY = TOP + [(a, END + b) for a, b in REAR], BELLY + [(a, END - b) for a, b in REAR]


def ring(t):
    ends = np.sqrt(np.clip(np.minimum(t / 3, (LEN - t) / 3), 0, 1))
    up, low = smooth(TOP, t), smooth(BELLY, t)
    return smooth(WIDE, t) * ends, (up + low) / 2 + (up - low) / 2 * ends, (up + low) / 2 - (up - low) / 2 * ends


def bump(t, th):
    """The low closed bulge at the shoulder, where the wing will be joined."""
    return 9 * np.exp(-((t - 272) / 26) ** 2 - ((np.abs(th) - np.radians(88)) / np.radians(20)) ** 2)


def surface(t, th):
    """th 0 = middle of the back, 90 degrees = flank, 180 = belly; negative on the other side."""
    w, up, low = ring(t)
    s, r = np.sin(th), bump(t, th)
    return s * (w + r), (up + low) / 2 + np.cos(th) * (up - low) / 2


# --- paint of the body, in (t, th)
NT, NA = 2400, 2400
t = LEN * (.5 - .5 * np.cos(np.pi * np.linspace(0, 1, NT))) * .35 + LEN * np.linspace(0, 1, NT) * .65
th = np.linspace(0, np.pi, NA // 2)
tt, aa = np.meshgrid(t, th)
x, z = surface(tt, aa)
P = np.stack([x, tt, z], -1)
n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
n[:, :3] = (0, -1, 0)                   # the very tip of the muzzle
n *= np.sign((n * np.stack([x, 0 * x, z - z.mean(0)], -1)).sum(2, keepdims=True) + 1e-9)

# clean parts of the side: without wing, ears and stripes
keep = Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.MinFilter(7))
d = ImageDraw.Draw(keep)
d.polygon([(495, 455), (490, 400), (560, 365), (620, 335), (740, 340), (770, 350), (1330, 345), (1500, 372), (1500, 436), (900, 452), (700, 480), (570, 520), (500, 512)], fill=0)
d.polygon([(228, 380), (225, 200), (300, 200), (385, 330), (382, 420), (350, 455), (290, 455), (262, 390), (262, 350)], fill=0)
stripe = [(445, 415), (520, 385), (640, 353), (760, 343), (1000, 340), (1180, 346), (1330, 368), (1420, 400), (1545, 440)]
d.polygon([(445, 0), *stripe, (1600, 440), (1600, 0)], fill=0)
keep = np.asarray(keep).astype(np.float32) / 255
soft, total, weight = np.zeros_like(side), 0, 0
for r, k in ((14, .12), (45, .3), (110, .06)):
    total = total + k * blur(side * keep[..., None], r)
    weight = weight + k * blur(keep, r)
soft = total / (weight[..., None] + 1e-9)
fur = side[478:640, 640:1340].mean(2)
fur = np.clip(fur / blur(np.pad(fur, 20, mode="reflect"), 7)[20:-20, 20:-20], .45, 2.1)


def grain(a, b):
    """Fur of the flank anywhere: mirrored tile, a along the body and b across, in units."""
    fold = lambda v, size: size - 1.5 - np.abs(np.mod(v, 2 * (size - 1.5)) - (size - 1.5))
    return sample(fur, fold(a / K, fur.shape[1]), fold(b / K, fur.shape[0]))[..., None]


along = np.cumsum(np.linalg.norm(np.diff(P, axis=1, prepend=P[:, :1]), axis=2), 1)
mid = along[NA // 4][None]
hair = grain(mid + 0 * aa, aa * 150 + 37)
w, up, low = ring(tt)
inside = np.clip(z, low + 9, up - 7)
sx, sy = 101 + tt / K, 728 - inside / K
base = sample(soft, sx, sy) * hair
clean = blur(keep, 3)
here = step(sample(clean, 101 + tt / K, 728 - z / K), .6, .98) * step(np.abs(n[..., 0]), .3, .62)
col = base + (sample(side, 101 + tt / K, 728 - z / K) - base) * here[..., None]

# the shoulder lay in the shadow of the wing
lit = .75 * step(tt, 215, 290) * (1 - step(tt, 320, 390)) * step(z, 115, 160)
col = col + (np.array((140, 23, 21)) * hair - col) * lit[..., None]

# the back: red, one black stripe on each side, the spindle of the team in the middle
RED, BLACK, TEAM = (np.array(c, np.float32) for c in ((196, 24, 22), (27, 26, 27), (38, 76, 176)))
deg = np.degrees(aa)
wave = (hair[..., 0] - 1) * .9
edge = lambda v, at, s=.8: step(v + wave, at - s, at + s)
half = np.degrees(np.arcsin(np.clip(np.interp(tt, [244, 270, 300, 339, 414, 489, 564, 639, 681, 700], [0, 9, 19, 28, 35, 34, 27, 14, 0, 0]) / np.maximum(w, 1), 0, .5)))
start = step(tt, 250, 300)
back = (1 - edge(deg, 51 + 0 * tt)) * step(tt, 215, 315)
col = col + (RED * hair - col) * back[..., None]
dark = edge(deg, 44 - 6 * start) * (1 - edge(deg, 44 + 7 * start)) * step(tt, 250, 262)
col = col + (BLACK * hair - col) * dark[..., None]
team = (1 - edge(deg, half)) * (half > .3)
col = col + (TEAM * (1 + .7 * (hair - 1)) - col) * team[..., None]
tip = step(tt, 717.5, 718.5)[..., None]
col = col + (BLACK * hair - col) * tip

# the face from the front drawing: eyes 39.5 from the middle, heights brought to those of the side
fx = 1023.5 + x * 1.04
fz = np.interp(z, [70, 84, 98, 111, 137, 165, 200], [59, 73, 90, 114, 147, 178, 216])
front = sample(face, fx, 1192 - fz)
f = np.maximum(step(-n[..., 1], .30, .55), 1 - step(tt, 3, 6)) * (1 - step(tt, 60, 100)) * (1 - step(z, 166, 178))
col = col + (front - col) * f[..., None]
half_paint = np.clip(col, 0, 255)
Image.fromarray(np.vstack([half_paint[::-1], half_paint]).astype("uint8")).save(out / "body.png")

# mesh: rings by angles, x to both sides
gt = np.linspace(0, 1, 420)
row = np.interp(gt * (NT - 1), np.arange(NT), t)
ang = np.linspace(-np.pi, np.pi, 257)
mt, ma = np.meshgrid(row, ang)
mx, mz = surface(mt, ma)
uv = np.stack([np.broadcast_to(gt, mt.shape), (ma + np.pi) / (2 * np.pi)], -1)
np.savez(out / "body.npz", verts=np.stack([mx, mt, mz], -1), uv=uv)

# --- the ear: its inside from the side drawing, straightened between its two edges
E = np.array([(105, 566, 574), (140, 554, 622), (200, 548, 682), (300, 543, 765), (430, 545, 832), (560, 572, 850), (680, 640, 806), (765, 668, 705)], float)
s, u = np.meshgrid(np.linspace(0, 1, 900), np.linspace(-1, 1, 500))       # s from the base to the tip
yy = 765 + (105 - 765) * s
lo, hi = np.interp(yy, E[:, 0], E[:, 1]) + 5, np.interp(yy, E[:, 0], E[:, 2]) - 5
ear = sample(side, 90 + (lo + (u + 1) / 2 * (hi - lo)) / 3, 190 + yy / 3)
rim = np.maximum(step(np.abs(u), .9, .97) * step(s, .12, .4), step(s, .955, .985))[..., None]
ear = ear * 1.35
Image.fromarray(np.clip(ear + (BLACK - ear) * rim, 0, 255).astype("uint8")).save(out / "ear.png")
rough = np.array((112, 20, 20)) * grain(s * 180, u * 40)
Image.fromarray(np.clip(rough + (BLACK - rough) * rim, 0, 255).astype("uint8")).save(out / "ear-back.png")

# --- the wing: the right half of the view from above, the body cut away along the flank
X0, Y0 = 1080, 350
crop = sheet[Y0:780, X0:1950]
yy, xx = np.mgrid[0:crop.shape[0], 0:crop.shape[1]].astype(float)
flank = smooth(WIDE, np.clip(yy + Y0 - 181, 0, LEN)) + 1024 - X0
skin = (crop.min(2) < 200) & (xx > flank + 3) & (xx > 24) & ~((yy < 40) & (xx < 200))
big = 4
size = (crop.shape[1] * big, crop.shape[0] * big)
a, ok = crop.copy(), skin.copy()
for _ in range(2):
    ok[1:-1, 1:-1] &= ok[:-2, 1:-1] & ok[2:, 1:-1] & ok[1:-1, :-2] & ok[1:-1, 2:]
for _ in range(60):                      # carry the colours outwards, so no white lands on the edges
    for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
        new = np.roll(ok, st, ax) & ~ok
        a[new] = np.roll(a, st, ax)[new]
        ok |= new
skin |= (xx > flank + 3 - 12 * (1 - step(yy, 175, 222))) & (xx <= flank + 3) & (yy > 122) & (yy < 222)      # reaches a little into the body
im = Image.fromarray(a.astype("uint8")).resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(5, 110, 0))
im.save(out / "wing.png")
top = np.asarray(im).astype(np.float32)
# underside, a guess: the same skin, darker and plainer, stretched over the bones, which show as dull ridges
red = (top[..., 0] - top[..., 1:].max(2))
thumb = np.zeros(top.shape[:2], np.float32)
thumb[:85 * big, 385 * big:450 * big] = step(red[:85 * big, 385 * big:450 * big], 25, 60)
bone = 1 - step(blur(red, 5), 20, 70)
under = (.62 * top + .38 * blur(top, 14)) * np.array([.74, .72, .72])
ridge = np.array([64, 17, 17]) * (.55 + .45 * top.mean(2, keepdims=True) / 45)
under = under + (ridge - under) * (.62 * bone[..., None])
under = under + (top * .9 - under) * thumb[..., None]
Image.fromarray(np.clip(under, 0, 255).astype("uint8")).save(out / "wing-under.png")
Image.fromarray((skin * 255).astype("uint8")).resize(size, Image.BICUBIC).point(lambda v: 255 * (v > 127)).save(out / "wing-mask.png")
