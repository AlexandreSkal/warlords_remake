"""Right (inner) edge view of the wing, computed from its front view (T298).

Usage: wing-right.py WING_FRONT.png WING_LEFT.png OUT.png   (needs numpy, Pillow, scipy)
The image generator refused this view. The front becomes a relief: bones and root
are round, the skin is thin; the relief is then seen edge-on from the root side.
Colours come from the front, light from the slope of the relief, and the outline
is that of the drawn left view, mirrored, so that both edges match.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

K = 2                                   # work at twice the drawn size
im = Image.open(sys.argv[1]).convert("RGB")
im = im.resize((im.width * K, im.height * K), Image.LANCZOS)
a = np.asarray(im).astype(float)
H, W = a.shape[:2]
solid = nd.binary_fill_holes(nd.binary_opening((a.min(2) < 215), iterations=3))
label, n = nd.label(solid)
solid = label == 1 + np.argmax(nd.sum(solid, label, range(1, n + 1)))

r, g, b = nd.gaussian_filter(a, (4, 4, 0)).transpose(2, 0, 1)
bone = solid & (r - g < 50) & (b - r < 5)
bone = nd.binary_opening(nd.binary_closing(bone, iterations=8), iterations=8) & solid
yy, xx = np.mgrid[0:H, 0:W]
root = solid & (xx < 205 * K) & (yy > 690 * K)
round_part = bone | root

# Half thickness: a circle over every round part, thin skin elsewhere.
dist = nd.distance_transform_edt(round_part)
radius = nd.maximum_filter(dist, size=61 * K)
radius = np.where(round_part, np.minimum(nd.gaussian_filter(radius, 6 * K), 52 * K), 0)
half = np.sqrt(np.clip(radius ** 2 - np.clip(radius - dist, 0, None) ** 2, 0, None))
half = np.where(solid, np.maximum(nd.gaussian_filter(half, 2 * K), 5 * K), 0)

# Bow of the fan: its hollow side is the front, the middle of the fan lies back.
t = (xx - 120 * K) / (960 * K)
centre = -14 * K * np.sin(np.pi * np.clip(t, 0, 1))

out = np.full((H, W, 3), 255.0)
mid = W // 2
reach = 75 * K
z = np.arange(-reach, reach)            # + is the front of the wing: right in this view
colour = nd.gaussian_filter(a, (1, 1, 0))
near = np.full((H, 2 * reach), W, int)
for y in range(H):
    xs = np.flatnonzero(solid[y])
    if not len(xs):
        continue
    hit = np.abs(z[:, None] - centre[y, xs][None]) <= half[y, xs][None]
    any_hit = hit.any(1)
    near[y, any_hit] = xs[hit[any_hit].argmax(1)]
seen = near < W
# Colour from a little inside the shape, never from its dark outline.
inside = np.clip(near + 7 * K, 0, W - 1)
row = np.repeat(np.arange(H)[:, None], 2 * reach, 1)
inside = np.where(solid[row, inside], inside, np.clip(near, 0, W - 1))
tex = colour[row, inside]
depth = nd.gaussian_filter(np.where(seen, near, 0).astype(float), 1.5 * K) / np.maximum(nd.gaussian_filter(seen.astype(float), 1.5 * K), 1e-3)
gy, gx = np.gradient(depth)
light = 0.62 + 0.38 / np.sqrt(1 + 0.5 * gx ** 2 + 0.12 * gy ** 2)
picture = np.where(seen[..., None], tex * light[..., None], 255)

# Stretch every row to the mirrored outline of the left view.
left = Image.open(sys.argv[2]).convert("RGB").resize((W, H), Image.LANCZOS)
left = np.asarray(left).astype(float)[:, ::-1]
shape = nd.binary_opening(left.min(2) < 215, iterations=3)
for y in range(H):
    to, src = np.flatnonzero(shape[y]), np.flatnonzero(seen[y])
    if not len(to):
        continue
    if len(src) < 6:                    # tips: the drawn left view has them
        out[y, to] = left[y, to]
        continue
    want = np.linspace(src[0] + 2, src[-1] - 2, to[-1] - to[0] + 1)
    for c in range(3):
        out[y, to[0]:to[-1] + 1, c] = np.interp(want, src, picture[y, src, c])
# Below the root only rib ends are seen: they look the same from both edges.
low = np.clip((yy - 900 * K) / (18 * K), 0, 1)[..., None]
out = out * (1 - low) + left * low
cover = nd.gaussian_filter(shape.astype(float), 1.0)[..., None]
out = nd.gaussian_filter(out, (1.5, 1, 0)) * cover + 255 * (1 - cover)
Image.fromarray(out.clip(0, 255).astype("uint8")).resize((W // K, H // K), Image.LANCZOS).save(sys.argv[3])
