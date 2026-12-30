"""The sword of the Wolfrider lying as the one of the Orc does, for ../../orc/light/make_sword.py (T677).

    python3 -I sword_view.py <sheet.png of concept/character> <views/sword of the Orc> <out dir>

The blade is the one of the approved sheet (first figure), its grip axis laid level, cutting edge below; pommel, grip and
guard are those of the Orc's own sword. left.png (the thickness) is his too.
"""
import math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sheet, orc, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
A = Image.open(sheet).convert('RGB'); base = Image.open(os.path.join(orc, 'front.png')).convert('RGB'); N = base.size[0]
ink = np.array(base).min(2) < .92 * 255; cols = np.where(ink.any(0))[0]; X0, LONG = cols[0], cols[-1] - cols[0] + 1; AXIS = 1041
# in the sheet, pixels: middle of the blade at the guard, its direction there, the tip; read off the first figure
FOOT, WAY, TIP = np.array([112., 282.]), np.array([47., -108.]), np.array([336., 21.])
WAY /= np.hypot(*WAY); side = np.array([WAY[1], -WAY[0]])                      # to the convex, cutting side
scale = (1 - .205) * LONG / ((TIP - FOOT) @ WAY)                              # from the guard to the tip along the grip axis
im = A.crop((0, 0, 420, 420)); pic = np.array(im).astype(float)
from_guard = X0 + .200 * LONG; w = N - int(from_guard); yy, xx = np.mgrid[0:N, int(from_guard) - 60:N]
p = FOOT + ((xx - from_guard) / scale)[..., None] * WAY + ((yy - AXIS) / scale)[..., None] * side
u, v = np.clip(p[..., 0], 0, 418), np.clip(p[..., 1], 0, 418); i, j = u.astype(int), v.astype(int); a, b = (u - i)[..., None], (v - j)[..., None]
s = (pic[j, i] * (1 - a) + pic[j, i + 1] * a) * (1 - b) + (pic[j + 1, i] * (1 - a) + pic[j + 1, i + 1] * a) * b
s = np.array(Image.fromarray(s.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)).filter(ImageFilter.UnsharpMask(9, 40, 3)))
white = s.min(2) > 222; k = Image.fromarray((~white * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)); keep = np.array(k) > 127
from collections import deque                                                  # only the blade: what hangs together from its middle
seen = np.zeros(keep.shape, bool); start = (AXIS, 60 + int(.1 * LONG)); seen[start] = True; q = deque([start])
while q:
    y, x = q.popleft()
    for d, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        y2, x2 = y + d, x + e
        if 0 <= y2 < keep.shape[0] and 0 <= x2 < keep.shape[1] and keep[y2, x2] and not seen[y2, x2]: seen[y2, x2] = True; q.append((y2, x2))
canvas = np.full((N, N, 3), 255, np.uint8); part = canvas[:, int(from_guard) - 60:]; part[seen] = s[seen]
g = int(X0 + .206 * LONG); canvas[:, :g] = 255; o = np.array(base); canvas[:, :g][ink[:, :g]] = o[:, :g][ink[:, :g]]
Image.fromarray(canvas).save(os.path.join(out, 'front.png')); shutil.copy(os.path.join(orc, 'left.png'), os.path.join(out, 'left.png'))
print('scale', round(scale, 2), 'columns', X0, LONG)
