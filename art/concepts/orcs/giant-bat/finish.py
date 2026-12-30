"""One blue in the drawings of the Giant Bat (T671): python3 finish.py <in.png> <out.png> [size: white square of that size] [--box x0,y0,x1,y1 ...]
Every bluish pixel (inside the boxes, if any) keeps its light and dark and gets the hue of #2F5FA8, never brighter than it."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]; boxes = []
while '--box' in a: i = a.index('--box'); boxes.append(tuple(map(int, a[i + 1].split(',')))); del a[i:i + 2]
im = Image.open(a[0]).convert('RGB'); size = int(a[2]) if len(a) > 2 else 0
p = np.asarray(im, 'f4') / 255; blue = p[..., 2] - p[..., 0]; t = np.clip((blue - .03) / .06, 0, 1) * (p.min(-1) < .75)
if boxes:
    keep = np.zeros(t.shape)
    for x0, y0, x1, y1 in boxes: keep[y0:y1, x0:x1] = 1
    t = t * keep
if t.any():
    lum = p @ np.array((.3, .59, .11), 'f4'); mid = np.median(lum[t > .5]); goal = np.array((0x2f, 0x5f, 0xa8), 'f4') / 255 * np.clip(lum / mid * .86, .35, 1)[..., None]; p = p + (goal - p) * .5 * t[..., None]; print('BLUE', int((t > .5).sum()), 'pixels')
if size: p = np.where((p.min(-1) > .965)[..., None], 1, p)
im = Image.fromarray((p * 255 + .5).astype('u1')); im = im.resize((size, size), Image.LANCZOS) if size else im; im.save(a[1])
