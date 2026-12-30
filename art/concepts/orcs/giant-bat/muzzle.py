"""Fur between the eyes in the front drawings of the Giant Bat (T671): python3 muzzle.py <in.png> <out.png> <x> <y> <scale>
x, y: middle between the nostrils; scale: pixels of this drawing for one of character-front.png. Bare tan stays round the nose and the mouth;
above it the fur of the brow, copied down from the same drawing, takes over with a soft, uneven edge (as in head.png)."""
import sys
import numpy as np
from PIL import Image, ImageFilter
im = Image.open(sys.argv[1]).convert('RGB'); X, Y, k = map(float, sys.argv[3:6]); p = np.asarray(im, 'f4').copy(); h, w = p.shape[:2]
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
yy, xx = np.mgrid[0:h, 0:w].astype('f4'); dx = (xx - X) / k; dy = (yy - Y) / k                                 # places as in character-front.png
r = np.random.default_rng(1); n = Image.fromarray((r.uniform(0, 1, (h, w)) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.6 * k)); n = np.asarray(n, 'f4'); n = (n - n.mean()) / n.std()
edge = dy - .016 * dx ** 2 + .9 * n                                                                            # the bare skin ends in a low arch over the nose
fur = 1 - smooth(edge, -22, -3); tan = smooth(p[..., 0] - p[..., 2], 38, 62) * smooth(p.max(-1), 85, 120); tan = np.asarray(Image.fromarray((tan * 255).astype('u1')).filter(ImageFilter.GaussianBlur(3 * k)), 'f4') / 255
m = np.clip(tan * 2.2, 0, 1) * fur * (abs(dx) < 34) * (dy > -46)
s = int(round(34 * k)); brow = np.roll(p, s, 0)                                                                  # the brow, one patch higher
p += (brow * 1.06 - p) * m[..., None]; print('MUZZLE', int((m > .5).sum()), 'pixels'); Image.fromarray(p.clip(0, 255).astype('u1')).save(sys.argv[2])
