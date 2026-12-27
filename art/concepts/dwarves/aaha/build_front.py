"""Strict front of the final Harpy, put together without an image generator (T520).

    python3 build_front.py character-wip/front-1.png <out.png> [<harpy with alpha.png>]

Body, face, hair and legs are the drawn front (`front-1.png`). Its wings span 1.1 heights and the
original 1.7, so both wings are laid anew in the outline of `front-guide.png`, feather by feather, each
one wearing a feather cut from the drawing. No feather is stretched.
The hands get four claws and a thumb, the claws darken, and the cloth loses its denim seams.
Coordinates: the drawing, 1254 px, its middle at x = 627; wings are drawn on the left and mirrored.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 1.25                     # working scale over the drawing
W, H, MID = 2180, 1290, 1090  # canvas in drawing pixels
DX, DY = MID - 627, 20
DRAWN = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
# Feathers of the drawing that are seen whole: base, tip, width.
LONG = [((157, 462), (74, 752), 30), ((190, 455), (106, 738), 30), ((224, 432), (167, 702), 28), ((252, 405), (196, 690), 26),
        ((277, 405), (250, 658), 25), ((313, 385), (290, 570), 28), ((334, 385), (335, 577), 26)]
PRIMARY = [((75, 590), (33, 785), 20), ((107, 465), (45, 608), 20), ((120, 505), (62, 690), 22)]
BIG = [((245, 250), (208, 324), 25), ((212, 325), (162, 400), 23), ((262, 335), (225, 425), 25), ((358, 300), (354, 364), 23),
       ((392, 300), (390, 367), 25), ((337, 310), (330, 374), 21), ((312, 240), (277, 308), 24), ((275, 275), (239, 330), 23),
       ((290, 320), (263, 412), 26), ((318, 320), (298, 402), 23), ((212, 385), (182, 459), 25), ((160, 420), (125, 501), 25)]
SMALL = [((312, 205), (281, 251), 19), ((285, 205), (242, 240), 17), ((362, 212), (338, 252), 17), ((388, 218), (365, 255), 16),
         ((378, 172), (348, 200), 15), ((340, 172), (304, 199), 16), ((382, 150), (347, 174), 13), ((453, 185), (429, 198), 12)]
rng = np.random.default_rng(520)

LEAD = [(1015, 262), (968, 215), (930, 160), (890, 122), (830, 103), (750, 104), (650, 128), (540, 180), (420, 262),
        (310, 356), (215, 460), (145, 570), (108, 680), (112, 800)]
REAR = [(1000, 470), (985, 500), (950, 535), (900, 562), (840, 590), (760, 622), (670, 650), (570, 678), (470, 705),
        (380, 732), (295, 757), (225, 778), (165, 798), (118, 812)]


def curve(points, u):
    p = np.array(points, float)
    n = len(p) - 1
    x = np.clip(u, 0, 1) * n
    i = int(min(x, n - 1e-6)); f = x - i
    a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n)]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))) / 255.


def noise1(q, seed, step):
    """Smooth 1D noise."""
    t = np.random.default_rng(seed).standard_normal(512)
    q = q / step + 200
    i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f)
    return t[i % 512] * (1 - f) + t[(i + 1) % 512] * f


class Canvas:
    def __init__(self):
        self.rgb = np.zeros((round(H * K), round(W * K), 3)); self.a = np.zeros(self.rgb.shape[:2])

    def feather(self, root, tip, width, source, gain=1., root_dark=.30, bend=0., blunt=.5):
        """One feather from root to tip (drawing pixels): vane with barbs, shaft, dark rim and a soft shadow."""
        root, tip = np.array(root) * K, np.array(tip) * K
        width *= K; d = tip - root; length = np.hypot(*d); d /= length; n = np.array([-d[1], d[0]])
        pad = width + 14 * K + abs(bend) * length
        x0, y0 = np.floor(np.minimum(root, tip) - pad).astype(int).clip(0)
        x1, y1 = np.ceil(np.maximum(root, tip) + pad).astype(int)
        x1, y1 = min(x1, self.a.shape[1]), min(y1, self.a.shape[0])
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        s = ((xx - root[0]) * d[0] + (yy - root[1]) * d[1]) / length
        t = (xx - root[0]) * n[0] + (yy - root[1]) * n[1] - bend * length * (s * s - s)
        seed = int(rng.integers(1 << 30)); one = np.random.default_rng(seed)
        c = np.clip(s, 0, 1)
        half = width / 2 * np.minimum(1, (c / .12 + .35)) * np.clip(1 - np.clip((c - blunt) / (1 - blunt), 0, 1) ** 2.4, 0, 1) ** .62
        q = s * length - np.abs(t) * 1.25                    # barbs run outwards and towards the tip
        half = half * (1 + .05 * noise1(q, seed + 1, 5 * K))
        edge = half - np.abs(t)
        inside = np.clip(edge + .5, 0, 1) * (s > 0) * (s < 1)
        (bx, by), (ex, ey), wide = source
        sd = np.array([ex - bx, ey - by], float); sn = np.array([-sd[1], sd[0]]) / np.hypot(*sd)
        across = np.clip(t / (width / 2 + 1e-6), -1, 1) * wide / 2 * .92
        gx, gy = bx + sd[0] * c + sn[0] * across, by + sd[1] * c + sn[1] * across
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int); fx, fy = (gx - ix)[..., None], (gy - iy)[..., None]
        col = ((DRAWN[iy, ix] * (1 - fx) + DRAWN[iy, ix + 1] * fx) * (1 - fy) + (DRAWN[iy + 1, ix] * (1 - fx) + DRAWN[iy + 1, ix + 1] * fx) * fy)
        middle = np.median(DRAWN[by + (ey - by) // 2 - 4:by + (ey - by) // 2 + 5, (bx + ex) // 2 - 4:(bx + ex) // 2 + 5].reshape(-1, 3), 0)
        pale = np.clip((col.min(2) - 150) / 40, 0, 1)[..., None]     # white ground beside a drawn tip
        col = col * (1 - pale) + middle * pale
        fine = .05 * noise1(q, seed + 2, 1.6) + .04 * noise1(q, seed + 3, 5)
        col = col * (gain * (1 + fine - root_dark * np.exp(-c / .15) - .30 * np.exp(-np.maximum(edge, 0) / (1.1 * K)) + one.normal(0, .04)))[..., None]
        cast = .5 * np.exp(-np.maximum(-edge, 0) / (4.5 * K)) * (s > 0) * (s < 1.03) * np.clip(s * 6, 0, 1)
        part, al = self.rgb[y0:y1, x0:x1], self.a[y0:y1, x0:x1]
        part *= (1 - cast * (1 - inside))[..., None]
        part[:] = part * (1 - inside[..., None]) + col * inside[..., None]
        al[:] = np.maximum(al, inside)


def wing(coverts=None):
    """One wing; `coverts` lays the small feathers another way for the other face (T526)."""
    global rng
    cv = Canvas()
    at = lambda u, v: curve(LEAD, u) * (1 - v) + curve(REAR, u) * v

    def lean(u, v, reach, back):
        """Tip of a feather that starts at (u, v) and reaches to v + reach, a little towards the wing tip."""
        return at(min(u + back, 1), v + reach)

    ground = [at(u, .06) for u in np.linspace(0, .97, 40)] + [at(u, .80) for u in np.linspace(.97, 0, 40)]
    m = polygon([p * K for p in ground], cv.a.shape[::-1])           # no white between the feathers
    cv.rgb[:] = np.array([44, 28, 23.]) * m[..., None]; cv.a[:] = m
    pick = lambda group: group[rng.integers(len(group))]
    # 1. The long rear row, from the tip inwards.
    n = 40
    for i in range(n):
        u = .90 - i / (n - 1) * .88
        root = at(max(u - .10, 0), .30); tip = at(u, 1 + rng.uniform(-.05, .03))
        step = np.hypot(*(at(min(u + 1 / n, 1), 1) - at(max(u - 1 / n, 0), 1))) / 2
        cv.feather(root, tip, np.clip(step * 1.7, 26, 36), pick(LONG), rng.uniform(.84, 1.08), bend=-.05, blunt=.70)
    # 2. The dark long feathers that make the tip of the wing, up to the leading edge.
    for i in range(15):
        f = i / 14
        end = curve(REAR, .90 + .10 * f / .45) if f < .45 else curve(LEAD, 1 - (f - .45) / .55 * .30)
        end = end + rng.uniform(-3, 3, 2) + (np.array([-5, 4]) if f >= .45 else 0)
        start = at(.74 - .16 * f, .42 - .34 * f)
        cv.feather(start, end, 29 - 6 * f, pick(PRIMARY), rng.uniform(.88, 1.1), bend=-.07, blunt=.60)
    if coverts: rng = np.random.default_rng(coverts)
    # 3. The coverts, row over row up to the leading edge, smaller and smaller, more and more along the wing.
    #        starts at, reaches, towards the tip, how many, width, which
    rows = [(.30, .34, .05, 30, 34, BIG), (.22, .29, .055, 32, 31, BIG), (.15, .25, .06, 34, 28, BIG), (.09, .20, .065, 38, 24, BIG),
            (.05, .145, .065, 42, 20, SMALL), (.02, .10, .06, 48, 17, SMALL), (0., .055, .055, 54, 14, SMALL)]
    for v, reach, along, count, width, group in rows:
        for i in range(count):
            u = .97 - (i + rng.uniform(-.3, .3)) / count * .99
            if u < 0: continue
            a = at(np.clip(u - along, 0, 1), v + rng.uniform(-.012, .012)); b = at(min(u + along * .35, 1), v + reach * rng.uniform(.88, 1.12))
            size = np.hypot(*(b - a)); least = width * 2.1
            if size < least: b = a + (b - a) * least / max(size, 1)
            cv.feather(a, b, width * rng.uniform(.9, 1.12) * (1 - .25 * u), pick(group), rng.uniform(.86, 1.14) * (1.1 if group is SMALL else 1), .30 if v > .04 else .12, bend=rng.uniform(-.07, .01), blunt=.5)
    return cv.rgb, cv.a


def erode(m, r): return np.asarray(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MinFilter(2 * r + 1))) > 127


def dilate(m, r): return np.asarray(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MaxFilter(2 * r + 1))) > 127


def polygon(points, size):
    im = Image.new("L", size, 0); ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=255)
    return np.asarray(im) / 255.


def matte(px):
    """Alpha of the drawing on its white ground, with the white taken out of the thin edge (hair)."""
    pale = (px.min(2) > 236) & (px.max(2) - px.min(2) < 12)
    near = dilate(pale, 3)
    a = np.where(near, np.clip((247 - px.min(2)) / 70, 0, 1), 1.)
    col = np.where(a[..., None] > .02, (px - 255 * (1 - a[..., None])) / np.maximum(a[..., None], .02), px).clip(0, 255)
    return col, a


def cloth(px):
    """Same garment, matt wool: light machine stitches and stars go, the denim weave calms."""
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    blue = (b > r * 1.22) & (b > g * 1.05) & (b > 34)
    box = np.zeros(blue.shape, bool); box[245:740, 480:775] = True
    body = erode(dilate(blue & box, 5), 5)
    stitch = body & dilate((r > b * .74) & (px.sum(2) > 150), 1)
    keep = (body & ~stitch).astype(float)
    weight = blur(keep, 5)
    low = np.stack([blur(px[..., c] / 255 * keep, 5) for c in range(3)], 2) * 255 / np.maximum(weight, .05)[..., None]
    fine = np.where(stitch[..., None], 0, px - low)
    yy, xx = np.mgrid[:px.shape[0], :px.shape[1]]
    grain = rng.standard_normal(px.shape[:2])
    grain = (blur(np.clip(grain * .15 + .5, 0, 1), 1.1) - .5) * 90
    weave = 2.2 * np.sin(yy * 1.55 + np.sin(xx * .06) * 1.5) * np.sin(xx * 1.4)
    grey = low.mean(2, keepdims=True)
    new = (low * .86 + grey * .14) * .96 + fine * .82 + (grain + weave)[..., None]
    soft = blur(erode(body, 2).astype(float), 1)[..., None]
    return px * (1 - soft) + new * soft


def claws(px):
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    red = (r > g * 1.55) & (r > b * 1.3) & (r > 40)
    zone = np.zeros(red.shape, bool); zone[695:810, 315:470] = zone[695:810, 790:945] = True; zone[1095:] = True
    m = blur(dilate(red & zone, 1).astype(float), .8)[..., None]
    lum = px.mean(2, keepdims=True)
    dark = px * .60 * (1 - .22 * np.clip((lum - 70) / 90, 0, 1)) + np.array([3, 0, 2])
    return px * (1 - m) + dark * m


def hand(col, a):
    """Two more fingers behind the drawn ones on the hand at the left of the picture."""
    P = lambda pts: [(300 + x / 4, 590 + y / 4) for x, y in pts]
    size = (a.shape[1], a.shape[0])
    finger = polygon(P([(318, 300), (440, 300), (424, 470), (408, 560), (384, 600), (384, 700), (420, 850), (330, 770), (284, 600), (280, 500), (314, 420)]), size) * a
    layer = np.dstack([col * finger[..., None], finger * 255])
    knuckle = np.array([300 + 375 / 4, 590 + 320 / 4])
    under_rgb, under_a = np.zeros_like(col), np.zeros_like(a)
    #          turn  scale  where the knuckle goes (drawing pixels)
    for turn, k, to in ((52, .74, (372, 660)), (-17, .90, (404, 668))):
        t = np.radians(turn); c, s = np.cos(t) / k, np.sin(t) / k
        A = (c, s, knuckle[0] - c * to[0] - s * to[1], -s, c, knuckle[1] + s * to[0] - c * to[1])
        ch = [np.asarray(Image.fromarray(layer[..., i].astype("float32")).transform(size, Image.AFFINE, A, Image.BICUBIC)) for i in range(4)]
        al = np.clip(ch[3] / 255, 0, 1)[..., None]
        under_rgb = np.dstack(ch[:3]) * .86 + under_rgb * (1 - al); under_a = al[..., 0] + under_a * (1 - al[..., 0])
    zone = polygon([(300, 640), (470, 640), (470, 830), (300, 830)], size)
    under_rgb *= zone[..., None]; under_a *= zone
    out_a = a + under_a * (1 - a)
    rgb = (col * a[..., None] + under_rgb * (1 - a[..., None])) / np.maximum(out_a, .01)[..., None]
    return rgb, out_a


def body(path):
    px = np.asarray(Image.open(path).convert("RGB")).astype(float)
    px = cloth(px)
    col, a = matte(px)
    h, w = a.shape
    lum, ratio = px.mean(2), px[..., 2] / np.maximum(px[..., 0], 1)
    # Edge of the body on the left: hair, shoulder, arm. Skin is lighter than the coverts, less orange than the rear row.
    skin = (lum > 92) & (ratio > .36) & (px[..., 0] > px[..., 2] * 1.25)

    def cut(flip):
        s, al = (skin[:, ::-1], a[:, ::-1]) if flip else (skin, a)
        guess = np.interp(np.arange(h), [0, 130, 200, 240, 262, 285, 330, 450, 520, 600, 625, 660, 700, 1254],
                          [495, 492, 503, 520, 530, 485, 462, 440, 412, 388, 352, 335, 305, 295])
        edge = guess.copy()
        for y in range(272, 600):
            band = s[y, int(guess[y]) - 26:int(guess[y]) + 34]
            run = np.convolve(band, np.ones(7), "valid") >= 7
            if run.any(): edge[y] = int(guess[y]) - 26 + np.argmax(run)
        mid = edge[272:600].copy()
        pad = np.pad(mid, 7, mode="edge")
        edge[272:600] = np.median(np.stack([pad[i:i + len(mid)] for i in range(15)]), 0) + 1
        pad = np.pad(edge, 6, mode="edge")
        edge = np.convolve(pad, np.ones(13) / 13, "valid")
        return np.clip(np.arange(w)[None] - edge[:, None] + .5, 0, 1)

    left, right = cut(False), cut(True)[:, ::-1]
    # Strands of hair stand over the wing: near the head only the light pixels stay.
    hair = np.clip((lum - 78) / 40, 0, 1) * (px[..., 0] > px[..., 2] * 1.25)
    yy, xx = np.mgrid[:h, :w]
    inwards = np.minimum(xx, w - 1 - xx) - np.interp(yy, [150, 200, 240, 268], [495, 503, 520, 528])
    fringe = np.clip((15 - inwards) / 13, 0, 1) * np.clip((yy - 150) / 12, 0, 1) * np.clip((262 - yy) / 8, 0, 1)
    a = a * left * right * (1 - fringe * (1 - hair))
    col = claws(col)
    # The hand and the leg at the left of the picture serve both sides.
    col, a = hand(col, a)
    a[(yy > 1000) & (xx > 606) & (xx < 645)] = 0          # a claw of the other foot reaches over the middle
    mc, ma = col[:, ::-1], a[:, ::-1]

    def slide(y, x0, x1):
        """Mirrored part moved sideways so that its outline meets the drawn one at row y."""
        x = np.arange(w)
        own, other = ((x > x0) & (x < x1) & (v[y] > .5) for v in (a, ma))
        dx = round(x[own].mean() - x[other].mean()); print("slide at", y, dx)
        return np.roll(mc, dx, 1), np.roll(ma, dx, 1)

    half = np.clip(xx - 627 + .5, 0, 1)
    low = np.clip((yy - 742) / 18, 0, 1) * half
    wrist = np.clip((yy - 612) / 14, 0, 1) * (xx > 785) * (yy < 850)
    legs, hands = slide(751, 634, 800), slide(619, 785, 960)
    for m, (c, al) in ((low, legs), (wrist, hands)):
        both = a * (1 - m) + al * m
        col = (col * (a * (1 - m))[..., None] + c * (al * m)[..., None]) / np.maximum(both, .01)[..., None]
        a = both
    return col, a


if __name__ == "__main__":                                # the views import the pieces (views/compose_front.py)
    wc, wa = wing()
    size = (round(W * K), round(H * K))
    wc = np.maximum(wc, 0); full_c = np.where((wa > 0)[..., None], wc, 0); full_a = wa
    flip_c, flip_a = full_c[:, ::-1], full_a[:, ::-1]
    rgb = full_c + flip_c * (1 - full_a[..., None]); alpha = np.maximum(full_a, flip_a)

    bc, ba = body(sys.argv[1])
    pre = np.dstack([bc * ba[..., None], ba * 255])
    A = (1 / K, 0, -DX, 0, 1 / K, -DY)
    ch = [np.asarray(Image.fromarray(pre[..., i].astype("float32")).transform(size, Image.AFFINE, A, Image.BICUBIC)) for i in range(4)]
    al = np.clip(ch[3] / 255, 0, 1)
    near = blur(al, 7 * K)                                   # the body shades the wing close to it
    rgb = rgb * (1 - .45 * near[..., None])
    rgb = np.dstack(ch[:3]) + rgb * (1 - al[..., None])       # premultiplied by alpha
    alpha = al + alpha * (1 - al)

    rows, cols = np.where(alpha.max(1) > .1)[0], np.where(alpha.max(0) > .1)[0]
    box = (cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)
    print("span / height: %.2f" % ((box[2] - box[0]) / (box[3] - box[1])))
    k = 2048 * .90 / (box[2] - box[0])
    new = (round((box[2] - box[0]) * k), round((box[3] - box[1]) * k))
    parts = [Image.fromarray(np.ascontiguousarray(x).astype("float32")).crop(box).resize(new, Image.LANCZOS) for x in (*np.moveaxis(rgb, 2, 0), alpha)]
    x, y = (2048 - new[0]) // 2, (2048 - new[1]) // 2
    out, out_a = np.zeros((2048, 2048, 3)), np.zeros((2048, 2048))
    out_a[y:y + new[1], x:x + new[0]] = np.clip(np.asarray(parts[3]), 0, 1)
    out[y:y + new[1], x:x + new[0]] = np.dstack([np.asarray(p) for p in parts[:3]])
    Image.fromarray((out + 255 * (1 - out_a[..., None])).clip(0, 255).astype("uint8")).save(sys.argv[2])
    if len(sys.argv) > 3:
        straight = out / np.maximum(out_a, .01)[..., None]
        Image.fromarray(np.dstack([straight.clip(0, 255), out_a * 255]).astype("uint8"), "RGBA").save(sys.argv[3])
