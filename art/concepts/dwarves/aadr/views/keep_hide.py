"""Put only the corrected legs into the first drawings, so the hide stays as it was approved (T500).

    python3 keep_hide.py <first.png> <corrected.png> <out.png> <x0> <y0> <x1> <y1>

The box is in parts of the picture; its rim is blended. Prints how much the two differ outside it.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

a, b = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
b = b.resize(a.size)
w, h = a.size
x0, y0, x1, y1 = (float(v) for v in sys.argv[4:8])
mask = Image.new("L", a.size, 0)
ImageDraw.Draw(mask).rounded_rectangle((x0 * w, y0 * h, x1 * w, y1 * h), 12, fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(5))
Image.composite(b, a, mask).save(sys.argv[3])
fa, fb, out = (np.asarray(a).min(2) < 200, np.asarray(b).min(2) < 200, np.asarray(mask) < 10)
print("same outline outside the box: %.3f" % ((fa & fb & out).sum() / ((fa | fb) & out).sum()))
