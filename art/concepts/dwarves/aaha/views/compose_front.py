"""Body of the Harpy in T-pose, without wings, from the drawn front (T526). No image generator.

    python3 compose_front.py ../character-wip/front-1.png <body-front.png> [no-arms]

The arms are unrolled along their own middle line, from hanging to horizontal; every pixel is of the drawing.
Coordinates: the drawing, 1254 px, middle at x = 627. The arm at the left of the picture serves both sides.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_front as bf

SIDE = 220                                      # room added left and right for the arms
LINE = [(560, 312), (530, 314), (506, 330), (490, 362), (477, 405), (463, 450), (447, 500), (428, 550), (411, 600), (400, 640), (393, 690), (388, 740), (384, 800), (380, 840)]
LEVEL = 322                                     # height of the straight arm
# Outer edge of strap and garment: what lies outside is arm.
EDGE = [(236, 520), (252, 531), (268, 533), (300, 541), (322, 541), (345, 530), (372, 522), (420, 521), (470, 527), (500, 536), (520, 531), (545, 522), (600, 505), (640, 487), (700, 480)]

# Outline of the mop, row and column; the wing stood behind it.
HAIR = [(138, 505), (150, 509), (180, 510), (196, 514), (210, 524), (222, 535), (234, 545), (244, 553), (262, 555)]


def middle(points):
    p = np.array(points, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.arange(0, d[-1])
    q = np.stack([np.interp(s, d, p[:, i]) for i in (0, 1)], 1)
    q = ndimage.gaussian_filter1d(q, 14, axis=0, mode="nearest")
    t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]
    return q, t


def main(src, out, arms="arms"):
    col, a = bf.body(src)
    h, w = a.shape
    pre = np.dstack([col * a[..., None], a])
    yy, xx = np.mgrid[:h, :w]
    blue = col[..., 2] > col[..., 0] * 1.1
    # Left of the wings between hair and shoulder: only light strands stay.
    lum = col.mean(2)
    side = np.minimum(xx, w - 1 - xx)
    light = np.clip((ndimage.gaussian_filter(lum, .7) - 88) / 45, 0, 1) * (col[..., 0] > col[..., 2] * 1.3)
    inside = side - np.interp(yy, *zip(*HAIR))    # over 0: in the mop; its dark depths stay
    fade = np.clip(inside / 5 + .5, 0, 1)
    loose = light * np.clip(inside / 16 + 1, 0, 1)    # single strands reach 16 pixels out
    pre *= np.where((yy > 138) & (yy < 262) & ~blue, np.maximum(fade, loose), 1)[..., None]
    top = np.interp(side, [525, 533, 566, 572], [262, 257, 248, 246])
    pre *= np.where((side < 572) & (yy > 230) & blue, np.clip(yy - top + .5, 0, 1), 1)[..., None]     # strap ends in one line
    pre *= np.where((side > 515) & (side < 548) & (yy > 240) & (yy < 292) & ~blue & (lum < 75), 0, 1)[..., None]
    # The shadow of the wing in the lowest hair becomes the brown of its depths.
    dark = np.clip((95 - lum) / 45, 0, 1) * np.clip((yy - 195) / 20, 0, 1) * (yy < 264) * np.clip((578 - side) / 8, 0, 1) * ~blue
    brown = np.array([124, 88, 52.]) * (.62 + .5 * np.clip(lum / 95, 0, 1))[..., None]
    pre[..., :3] = pre[..., :3] * (1 - dark[..., None]) + brown * pre[..., 3:] * dark[..., None]
    edge = np.interp(np.arange(h), *zip(*EDGE))
    for y in range(340, 600):                     # the garment begins where the blue does
        run = np.convolve(blue[y, 500:600], np.ones(6), "valid") >= 6
        if run.any(): edge[y] = 501 + np.argmax(run)
    edge[340:600] = ndimage.gaussian_filter1d(ndimage.median_filter(edge[340:600], 21, mode="nearest"), 3, mode="nearest")
    edge = edge[:, None]
    zone = (yy > 236) & (yy < 850)
    keep = np.where(zone, np.clip(xx - edge + .5, 0, 1), 1.)
    keep = np.where(yy > 600, np.where(xx > np.interp(yy, [600, 640, 850], [484, 482, 474]), 1., 0.) * (yy < 1000) + (yy >= 1000), keep)
    keep = np.where((yy > 780), 1., keep) * np.where((yy >= 640) & (yy < 850) & (xx < 468), 0, 1)
    trunk = pre * keep[..., None]
    trunk[:, 627:] = 0

    # The arm alone, then straight.
    pre[(side > 500) & (side < 548) & (yy > 236) & (yy < 292) & ~blue & (lum < 80)] = 0
    arm = pre * (np.where(zone, np.clip(np.where(yy < 600, edge + 3, 484) - xx, 0, 1), 0))[..., None]
    q, t = middle(LINE)
    n = np.stack([t[:, 1], -t[:, 0]], 1) * 1.     # towards the body: below the straight arm
    big = np.zeros((h, w + 2 * SIDE, 4))
    X0 = LINE[0][0]
    gy, gx = np.mgrid[LEVEL - 110:LEVEL + 111, -SIDE:X0 + 1]
    s = (X0 - gx).clip(0, len(q) - 1); v = gy - LEVEL
    ok = (X0 - gx) < len(q)
    sx, sy = q[s, 0] + n[s, 0] * v, q[s, 1] + n[s, 1] * v
    lay = np.dstack([ndimage.map_coordinates(arm[..., i], [sy, sx], order=1) * ok for i in range(4)])
    # Under the arm: skin ends where feathers or cloth begin. The hand has nothing behind it.
    c = lay[..., :3] / np.maximum(lay[..., 3:], .05)
    skin = (c[..., 0] > c[..., 2] * 1.25) & (c[..., 2] > c[..., 0] * .30) & (c[..., 0] > 78) & (lay[..., 3] > .5)
    low = np.full(X0 + 1 + SIDE, 78.)
    for i in range(len(low)):
        at = X0 - (i - SIDE)
        if at < 345:
            bad = ~skin[110 + 18:, i]
            low[i] = 18 + (np.argmax(bad) if bad.any() else 60)
    wrist = X0 + SIDE - 345
    low[wrist:] = ndimage.gaussian_filter1d(ndimage.median_filter(low[wrist:], 25, mode="nearest"), 4, mode="nearest") - 1
    lay *= np.clip(low[None] - v + .5, 0, 1)[..., None]
    if arms != "arms":                             # a round shoulder only: for a side view with nothing before the face
        lay *= np.clip(1 - np.hypot((gx - 528) / 58, (v + 4) / 46), 0, .04)[..., None] / .04
    big[LEVEL - 110:LEVEL + 111, :X0 + 1 + SIDE] = lay
    full = np.zeros_like(big); full[:, SIDE:SIDE + w] = trunk
    half = full + big * (1 - full[..., 3:])
    m = 627 + SIDE
    pic = half.copy()
    right = np.zeros_like(big); right[:, SIDE:SIDE + w] = pre * np.where(xx >= 627, 1, 0)[..., None]
    # Right half: the drawn face, hair and garment; without its arm, with the mirrored one.
    fl = keep[:, ::-1]
    right[:, SIDE:SIDE + w] *= np.roll(fl, 1, 1)[..., None]
    armr = np.roll(big[:, ::-1], 1, 1)
    pic += (right + armr * (1 - right[..., 3:]))
    rgb = pic[..., :3] + 255 * (1 - pic[..., 3:])
    al = pic[..., 3]
    r, c = np.flatnonzero(al.max(1) > .1), np.flatnonzero(al.max(0) > .1)
    im = Image.fromarray(rgb.clip(0, 255).astype("uint8")).crop((c[0], r[0], c[-1] + 1, r[-1] + 1))
    k = 1.4486                                    # the T-pose fills 88 % of the page
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    page = Image.new("RGB", (2048, 2048), "white")
    page.paste(im, ((2048 - im.width) // 2, (2048 - im.height) // 2))
    page.save(out, optimize=True)


main(*sys.argv[1:])
