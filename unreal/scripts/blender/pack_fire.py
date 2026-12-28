"""The fire of make_fire.py on sheets of pictures (T536, T586). Red is the light, green how hot it is, blue what covers
the things behind: soot, and for a billow the fire itself.

  python3 pack_fire.py jet ../../../content/effects/fire-jet.png <flat.npz>                 # 4 x 8, turns for ever, 8 m long
  python3 pack_fire.py billow ../../../content/effects/fire-billow.png <flat.npz> <flat.npz>  # 8 x 8, one life of each seed
  python3 pack_fire.py lick ../../../content/effects/fire-lick.png <flat.npz> <flat.npz>      # 8 x 8, turns for ever"""
import sys

import numpy as np
from PIL import Image

KIND, OUT, PATHS = sys.argv[1], sys.argv[2], sys.argv[3:5]
# Size of a picture, pictures in a row, rows for each film, how much of the volume is seen (x0, y0, x1, y1, parts of it).
W, H, ACROSS, ROWS, SEEN = {
    "jet": (1024, 128, 4, 8, (0.015, 0.03, 0.6, 0.97)),
    "billow": (384, 384, 8, 4, (0.04, 0.04, 0.96, 0.96)),
    "lick": (256, 512, 8, 4, (0, 0.02, 1, 1)),
}[KIND]
sheet = np.zeros((H * ROWS * len(PATHS), W * ACROSS, 3), np.float32)


def ramp(n, first, last):
    """0 to 1 and back at the two ends of n pixels, as parts of them."""
    x = (np.arange(n) + 0.5) / n
    up, down = np.clip(x / max(first, 1e-6), 0, 1), np.clip((1 - x) / max(last, 1e-6), 0, 1)
    f = up * down
    return f * f * (3 - 2 * f)


def blur(a, size):
    """A soft mean over size cells of the last two axes."""
    for axis in (1, 2):
        for _ in range(2):
            wide = [(size // 2 + 1, size // 2) if i == axis else (0, 0) for i in range(3)]
            total = np.cumsum(np.pad(a, wide, mode="edge"), axis)
            n = a.shape[axis]
            a = (np.take(total, range(size, size + n), axis) - np.take(total, range(0, n), axis)) / size
    return a


edge = {"jet": np.outer(ramp(H, 0.12, 0.12), np.ones(W)), "billow": np.outer(ramp(H, 0.06, 0.06), ramp(W, 0.06, 0.06)),
        "lick": np.outer(ramp(H, 0.12, 0.13), ramp(W, 0.12, 0.12))}[KIND]
for film, path in enumerate(PATHS):
    d = np.load(path)
    light, heat, cover = d["light"], d["heat"], d["cover"]
    n, wide, high = light.shape
    turns = KIND != "billow"
    at = np.linspace(3, 25, 32) if not turns else (n - 33 if KIND == "jet" else 44) + np.arange(32) * 1.0
    if KIND == "billow":
        # What lies deeper than its surroundings gets less light: that draws the creases between the balls.
        deep = d["depth"].astype(np.float32)
        dent = sum(np.clip(deep - blur(deep, size), 0, 1) for size in (5, 11, 23))
        light = light * np.exp(-16 * dent)
    lit = light[light > 0.02 * light.max()]
    # A billow burns out: each picture is measured against the brightest ones, not against itself.
    top = np.percentile(lit, 98 if KIND == "jet" else 99.5)
    x0, y0, x1, y1 = (v * s for v, s in zip(SEEN, (wide, high, wide, high)))

    def cut(a):
        return np.asarray(Image.fromarray(a.T[::-1].astype(np.float32)).transform(
            (W, H), Image.AFFINE, ((x1 - x0) / W, 0, x0, 0, (y1 - y0) / H, high - y1), Image.BICUBIC))

    def picture(i):
        a, t = int(i), i - int(i)
        return [cut((1 - t) * v[a] + t * v[min(a + 1, n - 1)]) for v in (light, heat, cover)]

    for k, i in enumerate(at):
        now = picture(i)
        if turns and k >= 24 and at[0] >= 9:  # the end turns into what was before the start
            t = (k - 23) / 9
            now = [(1 - t) * x + t * y for x, y in zip(now, picture(i - 32))]
        row, column = film * ROWS + k // ACROSS, k % ACROSS
        into = sheet[row * H:(row + 1) * H, column * W:(column + 1) * W]
        into[..., 0] = np.clip(now[0] / top, 0, 1) ** {"lick": 0.7, "jet": 0.85, "billow": 1.7}[KIND] * edge
        into[..., 1] = np.clip(now[1] / 2.4, 0, 1)
        into[..., 2] = np.clip(now[2] * (4 if KIND == "lick" else 1), 0, 1) * edge
    print(path, "pictures", at[0], at[-1], "of", n, "cover", cover.max(), "light", top)
Image.fromarray((sheet * 255 + 0.5).clip(0, 255).astype("uint8")).save(OUT, optimize=True)
