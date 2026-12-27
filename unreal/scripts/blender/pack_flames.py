"""The pictures of make_flames.py on one sheet of 8 x 8 (T525): 32 of each of two clouds, red what burns, green the soot.
Each picture is cut to the cloud, whose growth is given by the game."""
import sys

import numpy as np
from PIL import Image

SIZE, FIRST, LAST = 256, 5, 23  # later ones show the cells of the grid
yy, xx = np.mgrid[0:SIZE, 0:SIZE]
edge = np.clip((1 - np.hypot(xx - SIZE / 2 + 0.5, yy - SIZE / 2 + 0.5) / (SIZE / 2)) / 0.18, 0, 1)
edge = edge * edge * (3 - 2 * edge)
sheet = np.zeros((SIZE * 8, SIZE * 8, 3), np.float32)


def soft(a):
    for axis in (1, 2):
        a = sum(w * np.roll(a, s, axis) for w, s in zip((0.06, 0.24, 0.4, 0.24, 0.06), range(-2, 3)))
    return a


def cut(a, x, y, half):
    k = 2 * half / SIZE
    return np.asarray(Image.fromarray(a.T[::-1].astype(np.float32)).transform(
        (SIZE, SIZE), Image.AFFINE, (k, 0, x - half, 0, k, len(a) - y - half), Image.BICUBIC))


for cloud, path in enumerate(sys.argv[2:4]):
    data = np.load(path)
    burns, soot = soft(data["F"]), soft(data["D"])
    at, cells = np.linspace(FIRST, LAST, 32), np.arange(burns.shape[1]) + 0.5
    frames = []
    for i in at:
        w = burns[int(i)] + 1e-9
        w = w / w.sum()
        x, y = (w.sum(1) * cells).sum(), (w.sum(0) * cells).sum()
        far = np.hypot(cells[:, None] - x, cells[None] - y).ravel()
        order = np.argsort(far)
        frames.append((x, y, far[order][np.searchsorted(np.cumsum(w.ravel()[order]), 0.93)] * 1.22))
    frames = np.array(frames)
    for c in range(3):  # or the cut would tremble
        frames[:, c] = np.polyval(np.polyfit(at, frames[:, c], 3), at)
    peak = np.percentile(burns[4:20], 99.7)
    for n, i in enumerate(at):
        a, t = int(i), i - int(i)
        fire, dark = ((1 - t) * v[a] + t * v[a + 1] for v in (burns, soot))
        top = max(np.percentile(fire, 99.5), 0.25 * peak)  # the material cools the old ones, not the sheet
        row, col = (cloud * 4 + n // 8) * SIZE, n % 8 * SIZE
        into = sheet[row:row + SIZE, col:col + SIZE]
        into[..., 0] = np.clip(cut(fire, *frames[n]) / top, 0, 1) ** 0.8 * edge
        into[..., 1] = np.clip(cut(dark, *frames[n]) / soot.max(), 0, 1) * edge
Image.fromarray((sheet * 255 + 0.5).clip(0, 255).astype("uint8")).save(sys.argv[1], optimize=True)
