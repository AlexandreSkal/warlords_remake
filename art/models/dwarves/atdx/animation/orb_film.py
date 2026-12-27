"""Joins the two passes of orb.py: the light with its glow over the scene. python3 orb_film.py <renders dir>   Writes Burst_<view>/NNN.png for film.py."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image


def blur(a, r):
    """Gaussian on floats: 8 bits would leave bands in the wide glow."""
    n = int(r * 3) + 1; g = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * r * r)); size = a.shape[0] + 2 * n; way = np.fft.rfft(g / g.sum(), size).astype(np.complex64)
    for axis in (0, 1): shape = [1, 1, 1]; shape[axis] = -1; a = np.take(np.fft.irfft(np.fft.rfft(a, size, axis) * way.reshape(shape), size, axis), range(n, n + a.shape[axis]), axis)
    return a.astype(np.float32)


def join(job):
    a, b, to = job; scene = np.asarray(Image.open(a).convert('RGB'), np.float32) / 255; im = Image.open(b).convert('RGB'); light = np.asarray(im, np.float32) / 255; k = im.width / 720; soft = np.zeros_like(light)
    for r, g in ((2.5, .75), (8, .60), (24, .45), (70, .35)): soft += blur(light, r * k) * g * np.array((.45, .75, 1.15))
    glow = light * 1.15 + soft; out = 1 - (1 - scene) * np.exp(-glow * 1.1); Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(to)


if __name__ == '__main__':
    out = Path(sys.argv[1]); jobs = []
    for d in out.glob('Burst_*_scene'):
        to = Path(str(d)[:-6]); to.mkdir(exist_ok=True); jobs += [(p, Path(str(to) + '_light') / p.name, to / p.name) for p in sorted(d.glob('*.png'))]
    with ProcessPoolExecutor(8) as pool: list(pool.map(join, jobs))
    print(len(jobs), 'pictures')
