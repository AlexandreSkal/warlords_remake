"""Bring the colours Tripo changed back to the pictures it was given (T345)."""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../daemons/daemon/light')]
from reduce import _pixels, image, store

spread = lambda q: q.max(-1) - q.min(-1)
warm = lambda q: q[..., 0] / np.maximum(q[..., 2], .02)
step = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
LIGHT = lambda q: step(q.mean(-1), .46, .58) * step(-warm(q), -2.4, -1.9)                    # white feathers
BRIGHT = lambda q: step(warm(q), 3.4, 4.4) * step(q[..., 0], .25, .40)                      # orange feathers, yellow legs and beak
PLAIN = lambda q: step(-q.mean(-1), -.58, -.46) * step(-warm(q), -4.4, -3.4)                # brown feathers with their pale rims: a narrower range washes the feathers out


def match(pictures, parts):
    """Each part of the baked colour goes to the median of the same part in the pictures."""
    f = []
    for path in pictures:
        pic = bpy.data.images.load(path); q = _pixels(pic)[::2, ::2, :3].reshape(-1, 3); f.append(q[q.min(1) < .9]); bpy.data.images.remove(pic)
    f = np.vstack(f); img = image('_color'); a = _pixels(img); before = a[..., :3].copy()
    for name, part in parts.items():
        flat = before[::4, ::4].reshape(-1, 3); want, have = (np.median(q[part(q) > .8], 0) for q in (f, flat)); print('COLOUR', name, (have * 255).round(), 'to', (want * 255).round())
        a[..., :3] *= 1 + (want / have - 1) * part(before)[..., None]
    a[..., :3] = np.clip(a[..., :3], 0, 1); store(img, a)
