"""The four sides of the Harpy's body from Tripo's multiview pictures, corrected (T526).

    python3 finish_body.py <body-front.png of compose_front.py> <sheet.png of option-a v001> <out folder>

wip/tripo-back.jpg: multiview of the T-pose. wip/tripo-left.jpg: multiview of the body without arms, so that the
face is seen. Corrected here: the hair ends at the nape as a round mop, the back is bare between the straps (skin of
the approved sheet), each foot has its hind toe, one leg only from the side, no arm across the face.
The arm from its tip is computed from the front: arm and claws as round shapes. right is left mirrored.
Heights are drawn to those of the front (ROWS). Points are in 1024 px pictures, pages in 2048.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
N = 2048
ROWS = dict(back=[(0, 0), (83, 74.5), (242, 242.5), (278, 285), (420, 420), (599, 590), (658, 645), (716, 723), (946, 950), (1023, 1023)],
            left=[(0, 0), (86, 74.5), (167, 154), (224, 213), (236, 238), (274, 285), (420, 422), (564, 575), (650, 645), (729, 723), (963, 950), (1023, 1023)])


def load(path):
    """Picture at 2048, premultiplied, without its off-white ground."""
    p = np.asarray(Image.open(path).convert("RGB").resize((N, N), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))).astype(float)
    pale = (p.min(2) > 226) & (np.ptp(p, 2) < 16)
    lab, _ = ndimage.label(pale)
    size = np.bincount(lab.ravel()); size[0] = 0
    ground = size[lab] > 400
    a = np.where(ndimage.binary_dilation(ground, iterations=3), np.clip((250 - p.min(2)) / 70, 0, 1), 1.) * ~ground
    return np.dstack([(p - 255 * (1 - a[..., None])).clip(0, 255) * (a[..., None] > 0), a])


def shape(points, soft=1.):
    im = Image.new("L", (N, N)); ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in points], fill=255)
    return ndimage.gaussian_filter(np.asarray(im) / 255., soft)[..., None]


def over(top, under): return top + under * (1 - top[..., 3:])


def rows(px, pairs):
    src, dst = np.array(pairs, float).T * 2
    y = np.interp(np.arange(N), dst, src)
    y = ndimage.gaussian_filter1d(y, 10, mode="nearest")
    f = np.floor(y).astype(int).clip(0, N - 2); t = (y - f)[:, None, None]
    return px[f] * (1 - t) + px[f + 1] * t


def piece(px, points, at, to, scale, turn=0., flip=False):
    """A cut piece of the front, moved so that `at` lands on `to`."""
    cut = px * shape(points)
    c, s = np.cos(np.radians(turn)) / scale, np.sin(np.radians(turn)) / scale
    yy, xx = np.mgrid[:N, :N]
    dx, dy = (xx - to[0] * 2) * (-1 if flip else 1), yy - to[1] * 2
    sx, sy = at[0] * 2 + c * dx + s * dy, at[1] * 2 - s * dx + c * dy
    return np.dstack([ndimage.map_coordinates(cut[..., i], [sy, sx], order=1) for i in range(4)])


def ragged(x, base, seed, deep=7):
    n = np.random.default_rng(seed).standard_normal(400)
    wave = np.interp(x / 9, np.arange(400), n) + .6 * np.interp(x / 4 % 399, np.arange(400), n[::-1])
    return base + deep * wave


def save(px, path):
    Image.fromarray((px[..., :3] + 255 * (1 - px[..., 3:])).clip(0, 255).astype("uint8")).save(path, optimize=True)


def blue(px): return (px[..., 2] > px[..., 0] * 1.12) & (px[..., 3] > .4)


def back(front, sheet):
    px = load(HERE / "wip/tripo-back.jpg")
    yy, xx = np.mgrid[:N, :N] / 2.
    col = px[..., :3] / np.maximum(px[..., 3:], .05)
    lum = col.mean(2)
    # Dark ends of the hair become blond like the rest, strand by strand; then the mop is cut at the nape.
    zone = (yy > 90) & (yy < 330) & (np.abs(xx - 510) < np.where(yy > 240, 54, 95)) & ~blue(px)
    dark = ndimage.gaussian_filter(np.clip((92 - lum) / 40, 0, 1) * np.clip((yy - 166) / 34, 0, 1), 1.2) * zone
    tone = np.clip(70 + (lum - 22) * 1.9, 56, 190)[..., None] * np.array([1.34, .98, .58])
    px[..., :3] = px[..., :3] * (1 - dark[..., None]) + tone * px[..., 3:] * dark[..., None]
    mop = px * shape([(400, 60), (620, 60), (620, 190), (600, 214), (580, 232), (556, 275), (464, 275), (440, 232), (420, 214), (400, 190)], 2)
    end = ragged(xx, 261 - .0035 * (xx - 510) ** 2, 3, 5)
    mop *= (np.clip((end - yy) * 1.2 + .5, 0, 1) * (np.abs(xx - 510) < 95))[..., None]
    # Without hair: cloth everywhere between the armholes, then the bare back of the approved sheet.
    clear = (yy < 243) & (np.abs(xx - 510) < 96)
    px *= ~clear[..., None]
    near = blue(px) & (yy > 345) & (yy < 385)
    cloth = np.median(col[near], 0) * 1.04
    grain = ndimage.gaussian_filter(np.random.default_rng(5).standard_normal((N, N)), 1.1) * 14
    hidden = shape([(446, 243), (575, 243), (566, 345), (455, 345)], 3)
    paint = np.dstack([(cloth + grain[..., None]), np.ones((N, N))])
    px = paint * hidden + px * (1 - hidden)
    v = np.clip((yy - 243) / 154, 0, 1)
    half = 40 * np.interp(v, (0, .25, .44, .62, .81, .93, 1), (1, .94, .85, .69, .47, .27, 0)); half = ndimage.gaussian_filter(half, (8, 0))
    inside = half - np.abs(xx - 510.5)
    m = np.clip(inside * 1.4, 0, 1) * (yy >= 243) * (yy < 397)
    sx = 1090 + (xx - 510.5) / 1.33; sy = 684 + (yy - 243) / 154 * 84
    skin = np.dstack([ndimage.map_coordinates(sheet[..., i], [sy, sx], order=3) for i in range(3)])
    skin = (skin + grain[..., None] * .7) * (1 - .35 * np.exp(-np.maximum(inside, 0) / 2.5))[..., None]
    seam = np.clip(1 - np.abs(inside + 2.2) / 1.6, 0, 1) * (yy >= 243) * (yy < 402)
    px[..., :3] *= (1 - .45 * seam)[..., None]
    px = np.dstack([skin, np.ones((N, N))]) * m[..., None] + px * (1 - m[..., None])
    shade = np.clip(1 - (yy - end) / 14, 0, 1) * (yy > end) * (np.abs(xx - 510) < 60)
    px[..., :3] *= (1 - .45 * shade)[..., None]
    px = over(mop, px)
    px = rows(px, ROWS["back"])
    for x in (427.7, 593.3):
        px = over(piece(front, TOE_MID, (433.5, 836), (x, 838), .62), px)
    # The arms are those of the front seen from behind: the same outline.
    k = np.clip((np.abs(xx - 511.5) - 100) / 9, 0, 1) * (yy < 420)
    return front * k[..., None] + px * (1 - k)[..., None]


def tip_of_arm(front):
    """The arm at the right of the front, seen from its claws. Returns a picture around z = 0 and its middle column."""
    yy, xx = np.mgrid[:N, :N]
    arm = front * ((xx > 1232) & (yy < 760))[..., None]
    x0, x1, y0, y1 = 1232, 1920, 420, 720
    arm = arm[y0:y1, x0:x1]; solid = arm[..., 3] > .5
    d = ndimage.distance_transform_edt(solid)
    r = ndimage.gaussian_filter(ndimage.maximum_filter(d, 19), 4)
    r = np.maximum(r, d)
    half = np.sqrt(np.maximum(d * (2 * r - d), 0))
    along = np.arange(x1 - x0)
    curl = 26 * np.clip((along - 470) / 200, 0, 1) ** 2             # claws bend towards the palm, to the back
    z = np.arange(-90, 91)
    pic = np.zeros((y1 - y0, len(z), 4))
    near = ndimage.distance_transform_edt(~ndimage.binary_erosion(solid, iterations=4), return_distances=False, return_indices=True)
    col = ndimage.gaussian_filter(arm[..., :3], (1, 2, 0))[tuple(near)]
    order = along[::-1]
    for i in range(y1 - y0):
        hit = solid[i, order, None] & (np.abs(z[None] - curl[order, None]) <= half[i, order, None])
        c, seen = order[hit.argmax(0)], hit.any(0)
        t = np.abs(z - curl[c]) / np.maximum(half[i, c], 1)
        pic[i, seen] = np.c_[col[i, c] * (1 - .35 * t[:, None] ** 3), np.ones(len(z))][seen]
    pic = np.dstack([ndimage.gaussian_filter(ndimage.median_filter(pic[..., j], 3), .7) for j in range(4)])
    out = np.zeros((N, N, 4)); out[y0:y1, N // 2 - 90:N // 2 + 91] = pic
    return out


def left(front):
    px = load(HERE / "wip/tripo-left.jpg")
    yy, xx = np.mgrid[:N, :N] / 2.
    a = lambda pts: [(440 + x / 3, 620 + y / 3) for x, y in pts]
    # Only the near leg.
    px *= 1 - shape(a([(412, 256), (404, 300), (388, 390), (360, 480), (318, 570), (268, 655), (245, 705), (200, 765), (158, 812), (118, 890), (0, 890), (60, 600), (300, 400), (398, 266)]))
    px *= 1 - shape(a([(128, 143), (180, 133), (250, 140), (320, 152), (400, 132), (470, 115), (530, 112), (572, 132), (597, 165), (640, 165), (640, 70), (215, 84), (160, 113)]))
    # Round mop: what hangs behind the strap goes.
    b = blue(px)
    end = ragged(xx, np.interp(xx, [480, 505, 530, 550, 566, 580, 592, 605], [214, 218, 232, 238, 233, 220, 200, 170]), 7, 4)
    strap = np.array([np.flatnonzero(r[1030:1140])[-1] + 1030 if r[1030:1140].any() else 0 for r in b]) / 2
    strap = ndimage.median_filter(strap, 9)[:, None]
    tail = (yy > end) & (yy < 330) & (xx > np.where(strap > 0, strap, np.interp(yy, [208, 222, 238], [506, 514, 532]))) & (xx > 500)
    px *= 1 - ndimage.gaussian_filter(tail.astype(float), .8)[..., None]
    px = rows(px, ROWS["left"])
    px = over(px, piece(front, TOE_SIDE, (452, 838), (556, 842), .95, 24))
    c = np.flatnonzero((px[..., 3] > .5).sum(0) > 3)
    move = N // 2 - (c[0] + c[-1]) // 2
    px = np.roll(px, move, 1)
    return over(np.roll(tip_of_arm(front), 2 * 516 + move - N // 2, 1), px)


c = lambda pts: [((720 + (x - 1680) / 1.5) / 2, (1240 + y / 1.5) / 2) for x, y in pts]
TOE_MID = c([(1866, 645), (1922, 645), (1928, 780), (1928, 830), (1904, 995), (1888, 995), (1858, 830), (1862, 780)])
TOE_SIDE = c([(1925, 640), (1965, 660), (2022, 728), (2052, 830), (2025, 930), (1995, 930), (1996, 840), (1945, 785), (1920, 700)])


def main(front, sheet, out):
    out.mkdir(parents=True, exist_ok=True)
    img = Image.open(front).convert("RGB"); img.save(out / "front.png", optimize=True)
    p = np.asarray(img).astype(float)
    ground = p.min(2) > 246
    rim = ndimage.binary_dilation(ground, iterations=3)
    al = np.where(rim, np.clip((252 - p.min(2)) / 110, 0, 1), 1.)[..., None]
    # Thin edges take the colour just inside them: no pale line round a cut piece.
    near = ndimage.distance_transform_edt(ndimage.binary_dilation(ground, iterations=5), return_distances=False, return_indices=True)
    fr = np.dstack([np.where(rim[..., None], p[tuple(near)], p) * al, al])
    save(back(fr, np.asarray(Image.open(sheet).convert("RGB")).astype(float)), out / "back.png")
    side = left(fr)
    save(side, out / "left.png"); save(side[:, ::-1], out / "right.png")


main(*map(Path, sys.argv[1:4]))
