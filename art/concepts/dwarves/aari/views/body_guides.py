"""Guides that hold the proportions of VA02 while ImageGen redraws the body without wings (T499).

    python3 body_guides.py <first front.png> <first left.png> <out folder>

ImageGen drew the first front 13 % too wide, its hind paws above the ground line, the first side with too short
a torso and the head a little high. Writes front.png (finished, only moved), left-guide.png and back-guide.png.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

out = Path(sys.argv[3])


def cut(path):
    im = Image.open(path).convert("RGB")
    m = np.asarray(im).min(2) < 225
    r, c = np.flatnonzero(m.sum(1) > 4), np.flatnonzero(m.sum(0) > 4)
    return im.crop((c[0], r[0], c[-1] + 1, r[-1] + 1))


def sample(a, x, y):
    """Bilinear look-up; white outside."""
    h, w = a.shape[:2]
    inside = (x >= 0) & (x <= w - 1) & (y >= 0) & (y <= h - 1)
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = y.astype(int), x.astype(int)
    v, u = (y - i)[..., None], (x - j)[..., None]
    p = (a[i, j] * (1 - u) + a[i, j + 1] * u) * (1 - v) + (a[i + 1, j] * (1 - u) + a[i + 1, j + 1] * u) * v
    return np.where(inside[..., None], p, 255)


def page(a, size):
    """In the middle of a white page."""
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    p = Image.new("RGB", size, "white")
    p.paste(im, ((size[0] - im.width) // 2, (size[1] - im.height) // 2))
    return p


def step(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# Front: H = 1. Hind legs reach the ground: pulled down outside the outline of the front legs, then squeezed.
f = np.asarray(cut(sys.argv[1])).astype(float)
h, w = f.shape[:2]
y, x = np.mgrid[0:h, 0:w].astype(float)
drop = 0.030 * h
low = sample(f, x, y - drop * step(y / h, .62, .80))
near = Image.new("L", (w, h), 0)                       # the two front legs, which stay
k = h / 890                                            # measured on a picture 890 px high
for flip in (False, True):
    leg = [(28, 420), (40, 560), (62, 690), (85, 722), (85, 795), (92, 805), (68, 842), (62, 880), (70, 900), (300, 900), (300, 420)]
    ImageDraw.Draw(near).polygon([((w - 1 - a * k) if flip else a * k, b * k) for a, b in leg], fill=255)
mask = np.asarray(near)[..., None] / 255
f = f * mask + low * (1 - mask)
Image.fromarray(f.clip(0, 255).astype("uint8")).resize((round(w * .885), h), Image.LANCZOS).save(out / "front-body.png")

# Left: the torso longer, the head lower.
a = np.asarray(cut(sys.argv[2])).astype(float)
h, w = a.shape[:2]
t0, t1, more = .48 * h, .82 * h, .19 * h               # torso between the legs, and how much is added
W = round(w + more)
y, x = np.mgrid[0:h, 0:W].astype(float)
src = np.linspace(0, w, 4000)
to = src + more * step(src, t0, t1)
xs = np.interp(x, to, src)
down = .030 * h * (1 - step(xs, .24 * h, .40 * h)) * (1 - step(y, .30 * h, .52 * h))
page(sample(a, xs, y - down), (round(W * 1.12), round(h * 1.16))).save(out / "left-guide.png")

# Back: plain blocks at the sizes of front, side and sheet (H = 1000 px).
g = Image.new("RGB", (1254, 1254), "white")
d = ImageDraw.Draw(g)
X, Y = lambda v: 627 + v * 1000, lambda v: 1127 - v * 1000


def oval(x0, z0, x1, z1, c):
    d.ellipse((X(x0), Y(z1), X(x1), Y(z0)), fill=c)


SAND, BROWN, BLUE, DARK = (196, 156, 108), (150, 108, 68), (47, 95, 168), (60, 42, 32)
oval(-.18, .55, .18, 1.0, BLUE)
oval(-.238, .42, .238, .80, BROWN)
oval(-.17, .60, .17, .93, BLUE)
oval(-.205, .28, .205, .735, SAND)
for s in (-1, 1):
    d.polygon([(X(s * a), Y(b)) for a, b in ((.20, .52), (.215, .20), (.21, .05), (.12, .05), (.10, .25), (.03, .45))], fill=SAND)
    a, b = sorted((s * .235, s * .10))
    oval(a, 0, b, .11, SAND)
    a, b = sorted((s * .215, s * .115))
    d.rectangle((X(a), Y(.19), X(b), Y(.095)), fill=BLUE)
d.line([(X(0), Y(.68)), (X(0), Y(.48))], fill=BLUE, width=48)
d.line([(X(0), Y(.48)), (X(0), Y(.24))], fill=(92, 66, 48), width=36)
oval(-.028, .11, .028, .28, DARK)
g.save(out / "back-guide.png")
