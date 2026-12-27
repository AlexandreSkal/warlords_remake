"""The fire of make_fire.py on sheets of 8 x 8 pictures (T536), 32 of each of two seeds. Red is the light, green how hot it
is, blue the soot that covers what is behind.

  python3 pack_fire.py jet ../../../content/effects/fire-jet.png <seed 1>/flat.npz <seed 2>/flat.npz    # one breath, 2 x 1
  python3 pack_fire.py lick ../../../content/effects/fire-lick.png <seed 1>/flat.npz <seed 2>/flat.npz  # turns for ever, 1 x 2"""
import sys

import numpy as np
from PIL import Image

KIND, OUT, PATHS = sys.argv[1], sys.argv[2], sys.argv[3:5]
JET = KIND == "jet"
W, H = (512, 256) if JET else (256, 512)
sheet = np.zeros((H * 8, W * 8, 3), np.float32)


def ramp(n, first, last):
    """0 to 1 and back at the two ends of n pixels, as parts of them."""
    x = (np.arange(n) + 0.5) / n
    up, down = np.clip(x / max(first, 1e-6), 0, 1), np.clip((1 - x) / max(last, 1e-6), 0, 1)
    f = up * down
    return f * f * (3 - 2 * f)


edge = np.outer(ramp(H, 0.08, 0.08), ramp(W, 0.0, 0.06)) if JET else np.outer(ramp(H, 0.12, 0.13), ramp(W, 0.12, 0.12))
for seed, path in enumerate(PATHS):
    d = np.load(path)
    light, heat, cover = d["light"], d["heat"], d["cover"]
    n, wide, high = light.shape
    if JET:
        first, last = 1.0, min(n - 2.0, np.argwhere(light.max((1, 2)) > 0.02 * light.max()).max() + 1.0)
        # From the mouth to where it ends; the material puts the mouth on the left edge.
        lit = np.argwhere(light.max((0, 2)) > 0.12 * light.max())
        x0, length = lit.min(), lit.max() + 1.0 - lit.min()
        box = (x0, high / 2 - length / 4, x0 + length, high / 2 + length / 4)
        print("cells", x0, length, "of", wide)
        at = np.linspace(first, last, 32)
    else:
        box = (0, 0.02 * high, wide, high)
        at = 44 + np.arange(32) * 1.0
    top = np.percentile(light[light > 1e-3], 99.5)

    def cut(a):
        x, y, x2, y2 = box
        return np.asarray(Image.fromarray(a.T[::-1].astype(np.float32)).transform(
            (W, H), Image.AFFINE, ((x2 - x) / W, 0, x, 0, (y2 - y) / H, high - y2), Image.BICUBIC))

    def picture(i):
        a, t = int(i), i - int(i)
        return [cut((1 - t) * v[a] + t * v[min(a + 1, n - 1)]) for v in (light, heat, cover)]

    for k, i in enumerate(at):
        now = picture(i)
        if not JET and k >= 24:  # the end turns into what was before the start
            t = (k - 23) / 9
            now = [(1 - t) * x + t * y for x, y in zip(now, picture(i - 32))]
        into = sheet[(seed * 4 + k // 8) * H:(seed * 4 + k // 8 + 1) * H, k % 8 * W:(k % 8 + 1) * W]
        into[..., 0] = np.clip(now[0] / top, 0, 1) ** 0.7 * edge
        into[..., 1] = np.clip(now[1] / 2.4, 0, 1)
        into[..., 2] = np.clip(now[2] * 4, 0, 1) * edge
    print(path, "frames", at[0], at[-1], "of", n, "soot", cover.max())
Image.fromarray((sheet * 255 + 0.5).clip(0, 255).astype("uint8")).save(OUT, optimize=True)
