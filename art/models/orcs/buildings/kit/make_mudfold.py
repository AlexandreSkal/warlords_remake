"""The wall of the Hovel, folds of red mud with pale lime at the foot, out of its approved sides (T689).

    python3 make_mudfold.py <content/art/orcs/hovel/views/body/v001> <pictures of the kit>/mudfold.png

Four pieces of wall between the posts, their shadows taken out, grown into one strip whose two ends meet. Its height is that of the wall."""
import sys

import numpy as np
from PIL import Image

HIGH, OVER = 620, 56
PIECES = (("back", 838, 1250, 1.0), ("left", 1362, 1606, 1.3), ("left", 826, 1232, 1.0), ("back", 1370, 1616, 1.3))   # picture, from, to, how much the round takes from it


def smooth(v, r):
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2)
    return np.convolve(np.pad(v, 3 * r, "edge"), k / k.sum(), "valid")


def piece(folder, name, x0, x1, stretch):
    im = Image.open(f"{folder}/{name}.png").convert("RGB").crop((x0, 1200, x1, 1200 + HIGH))
    a = np.asarray(im.resize((round((x1 - x0) * stretch), HIGH), Image.LANCZOS), np.float32) / 255
    light = a @ np.array((.3, .59, .11), np.float32)
    across = smooth(np.median(light[60:420], 0), 26)          # darker beside the posts
    down = smooth(np.median(light, 1), 34)                      # and under the straw
    want = np.median(light[200:420])
    gain = np.clip(want / across, .7, 2.2)[None, :] * np.where(np.arange(HIGH) < 330, np.clip(want / down, .8, 2.0), 1)[:, None]
    a = a * gain[..., None]
    return a * (np.array((.44, .215, .165), np.float32) / np.median(a[80:400], (0, 1))) ** .8


def main():
    folder, out = sys.argv[1:3]
    t = np.linspace(0, 1, OVER, dtype=np.float32)[None, :, None]
    t = t * t * (3 - 2 * t)
    parts = [piece(folder, *p) for p in PIECES]
    strip = []
    for a, b in zip(parts, parts[1:] + parts[:1]):
        strip += [a[:, OVER:-OVER], a[:, -OVER:] * (1 - t) + b[:, :OVER] * t]
    a = np.concatenate(strip, 1)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out)
    print("MUDFOLD", a.shape[1], "x", a.shape[0])


main()
