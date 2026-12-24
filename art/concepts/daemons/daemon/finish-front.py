"""Finish the Daemon front (T246): head without ears, white background, 2048 px.

Usage: finish-front.py FIRST.png WINGS.png OUT.png
FIRST: result of character-front-prompt.txt (the right head, wings too small).
WINGS: result of character-front-wings-prompt.txt (the right wings, but ears).
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE = 2048
FILL = 0.90             # wing span as a share of the frame
SPAN = (25, 1228)       # wing tips in WINGS
MIDDLE_Y = 623          # middle of the figure in WINGS
NOSE_FIRST, NOSE_WINGS = (626.7, 368), (626.7, 504.4)
HEAD_SCALE = 0.68       # FIRST head -> WINGS head

first, wings = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
k = SIZE * FILL / (SPAN[1] - SPAN[0])
ox = SIZE / 2 - k * sum(SPAN) / 2
oy = SIZE / 2 - k * MIDDLE_Y


def place(im, scale, dx, dy):
    """Output pixel = scale * source pixel + (dx, dy)."""
    return im.transform((SIZE, SIZE), Image.AFFINE,
                        (1 / scale, 0, -dx / scale, 0, 1 / scale, -dy / scale),
                        Image.BICUBIC, fillcolor=(255, 255, 255))


base = place(wings, k, ox, oy)
nx, ny = k * NOSE_WINGS[0] + ox, k * NOSE_WINGS[1] + oy
hk = k * HEAD_SCALE
head = place(first, hk, nx - hk * NOSE_FIRST[0], ny - hk * NOSE_FIRST[1])

# Everything round the skull (also the ears), then only the face below the nose.
mask = Image.new("L", (SIZE, SIZE), 0)
d = ImageDraw.Draw(mask)
d.rectangle((nx - 34 * k, ny - 42 * k, nx + 34 * k, ny - 1 * k), fill=255)
d.ellipse((nx - 30 * k, ny - 30 * k, nx + 30 * k, ny + 34 * k), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(2.5 * k))

# Match the colour of the face to the body it goes on.
box = tuple(int(v) for v in (nx - 20 * k, ny - 25 * k, nx + 20 * k, ny + 20 * k))
gain = np.asarray(base.crop(box)).mean((0, 1)) / np.asarray(head.crop(box)).mean((0, 1))
h = np.asarray(head).astype(float)
colour = (h.max(2) - h.min(2) > 25)[..., None]
head = Image.fromarray(np.where(colour, h * gain, h).clip(0, 255).astype("uint8"))
out = np.asarray(Image.composite(head, base, mask)).astype(int).copy()

# Pure white background, also under the soles.
pale = (out.min(2) > 225) & (out.max(2) - out.min(2) < 12)
fill = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()  # floodfill needs a writable image
for seed in ((0, 0), (SIZE // 2, int(oy + k * 1000))):
    ImageDraw.floodfill(fill, seed, 128)
out[np.asarray(fill) == 128] = 255
Image.fromarray(out.astype("uint8")).save(sys.argv[3], optimize=True)
