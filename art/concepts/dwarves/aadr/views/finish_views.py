"""Finish the drawn views of the Dragon's body and wing (T500): 2048 px, pure white, one scale per item.

    python3 finish_views.py <drawn folder> <out folder>

The wing is the one at the right of the picture from above, the right wing of the dragon (the prompts say
"left"); the other is its mirror. front = upper side, back = underside, left = from the tip, right = from the root.
Drawn: body-{left,top,bottom,front,back}.png, wing-{front,back,left,right,leading}.png. The length of the body (snout to
tail) gives the scale of left, top and bottom; front and back get the height of the left view, and the
right side is the left one mirrored. Prints how far each drawing was from the others before that.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL = 2048, .90
src, dst = map(Path, sys.argv[1:3])


def cut(name):
    """The figure alone; the nearly white grain is flooded from the rim."""
    im = Image.open(src / name).convert("RGB")
    px = np.asarray(im).astype(int)
    pale = (px.min(2) > 236) & (np.ptp(px, 2) < 12)
    fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    w, h = im.size
    for seed in [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 8) for x in (0, w - 1)]:
        if fill.getpixel(seed) == 255:
            ImageDraw.floodfill(fill, seed, 128)
    fig = np.asarray(fill) != 128
    near = sum(np.roll(fig, s, a).astype(int) for a in (0, 1) for s in (-1, 1, -2, 2))
    fig &= near >= 3                                     # stray grains
    rows, cols = np.flatnonzero(fig.sum(1) > 1), np.flatnonzero(fig.sum(0) > 1)
    out = Image.fromarray(np.where(fig[..., None], px, 255).astype("uint8"))
    return out.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1))


def put(im, w, h, name):
    w, h = round(w), round(h)
    page = Image.new("RGB", (SIZE, SIZE), "white")
    page.paste(im.resize((w, h), Image.LANCZOS), ((SIZE - w) // 2, (SIZE - h) // 2))
    (dst / name).parent.mkdir(parents=True, exist_ok=True)
    page.save(dst / name, optimize=True)
    print(f"{name}: {w} x {h}, stretched {w / im.width / (h / im.height):.3f}")
    return page


L = SIZE * FILL
left, top, bottom, front, back = (cut(f"body-{n}.png") for n in ("left", "top", "bottom", "front", "back"))
tall = left.height * L / left.width
wide = top.width * L / top.height
print(f"length {L:.0f}, height from the side {tall:.0f}, width from above {wide:.0f}")
for n, im in (("front", front), ("back", back), ("bottom", bottom)):
    print(f"  {n}: drawn width/height {im.width / im.height:.3f}, wanted {(wide / L if n == 'bottom' else wide / tall):.3f}")
put(left, L, tall, "body/left.png").transpose(Image.FLIP_LEFT_RIGHT).save(dst / "body/right.png", optimize=True)
put(top, wide, L, "body/top.png")
put(bottom, wide, L, "body/bottom.png")
big = SIZE * .88
for n, im in (("front", front), ("back", back)):
    put(im, wide, tall, f"body/{n}.png")
    put(im, wide * big / tall, big, f"body/{n}-large.png")

wing, under = cut("wing-front.png"), cut("wing-back.png")
k = L / wing.width
put(wing, L, wing.height * k, "wing/front.png")
print(f"  wing back: drawn width/height {under.width / under.height:.3f}, wanted {wing.width / wing.height:.3f}")
put(under, L, wing.height * k, "wing/back.png")
a, b = (np.asarray(Image.open(dst / f"wing/{n}.png")).min(2) < 235 for n in ("front", "back"))
b = b[:, ::-1]
print(f"  wing front and back share {(a & b).sum() / (a | b).sum():.3f} of their outline")

# The edges: the two sides as high as the wing, leading edge as wide as it.
tall_wing = wing.height * k
for n in ("left", "right"):
    im = cut(f"wing-{n}.png")
    put(im, im.width * tall_wing / im.height, tall_wing, f"wing/{n}.png")
lead = cut("wing-leading.png")
put(lead, L, lead.height * L / lead.width, "wing/leading.png")

# The parts together, only to see size and place, measured on the approved sheet (VA02):
# the wing is 0.73 (0.75 to reach into the shoulder) of the body's length, its tip 0.7875 from the axis, the hook 0.19 behind the snout.
Lp = SIZE * .92 / (2 * .7875)


def pair(body_im, bw, bh, wing_im, below, name, over):
    """A right wing at the right place, its mirror on the other side; below: from the body's top."""
    page = np.full((SIZE, SIZE, 3), 255, np.uint8)
    ww = round(.75 * Lp)
    w = wing_im.resize((ww, round(wing_im.height * ww / wing_im.width)), Image.LANCZOS)
    b = body_im.resize((round(bw), round(bh)), Image.LANCZOS)
    y = (SIZE - b.height) // 2

    def paste(im, x, yy):
        a = np.asarray(im)
        spot = page[yy:yy + a.shape[0], x:x + a.shape[1]]
        spot[:] = np.where(a.min(2, keepdims=True) < 215, np.minimum(a, 255), spot)

    wings = [(w, round(SIZE / 2 + .7875 * Lp) - ww, round(y + below)),
             (w.transpose(Image.FLIP_LEFT_RIGHT), round(SIZE / 2 - .7875 * Lp), round(y + below))]
    todo = [(b, (SIZE - b.width) // 2, y)]
    for part in (wings + todo if over else todo + wings):
        paste(*part)
    Image.fromarray(page).save(dst / name, optimize=True)


pair(top, wide * Lp / L, Lp, wing, .19 * Lp, "with-wings-top.png", True)
pair(front, wide * Lp / L, tall * Lp / L, lead.transpose(Image.FLIP_LEFT_RIGHT), .17 * tall * Lp / L, "with-wings-front.png", True)
