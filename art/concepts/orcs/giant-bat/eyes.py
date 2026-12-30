"""The dark red of the eyes, a little easier to see in the painted views (T671): python3 eyes.py <in> <out>. Only pixels clearly redder than the fur, outside the rear stub."""
import sys
import numpy as np
from PIL import Image
p = np.asarray(Image.open(sys.argv[1]).convert('RGB'), 'f4').copy(); r, g, b = np.moveaxis(p, -1, 0); red = (r > 26) & (r > 1.75 * g) & (r > 1.6 * b) & (r < 150); ys, xs = np.nonzero(red)
for x0, y0, x1, y1 in (tuple(map(int, a.split(','))) for a in sys.argv[3:]):
    q = np.zeros(red.shape, bool); q[y0:y1, x0:x1] = True; q &= red; k = min(2.0, 96 / max(np.percentile(r[q], 70), 1)) if q.any() else 0; print('EYES', int(q.sum()), 'x', round(k, 2)); p[q] *= k
Image.fromarray(p.clip(0, 255).astype('u1')).save(sys.argv[2])
