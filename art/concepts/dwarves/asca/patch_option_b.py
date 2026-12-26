"""Give the counterweight in the front view of option B the rectangular stone frame of its middle view (T484).

    python3 patch_option_b.py <sheet.png of make_option.sh b> <out.png>

The image tool refused to edit the sheet, so the face is taken from the same sheet and straightened.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

im = Image.open(sys.argv[1]).convert("RGB")
SRC = [(893, 304.5), (1006.3, 350), (966.3, 421.3), (850, 371.3)]  # corners of the face in the middle view
X0, X1, Y0, Y1 = 260, 425, 206, 281  # its place in the front view
K = 4  # drawn larger, then reduced
w, h = (X1 - X0) * K, (Y1 - Y0) * K
rows, right = [], []
for (x, y), (u, v) in zip([(0, 0), (w, 0), (w, h), (0, h)], SRC):
    rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    right += [u, v]
face = im.transform((w, h), Image.PERSPECTIVE, np.linalg.solve(np.array(rows, float), np.array(right)), Image.BICUBIC)
mask = Image.new("L", (w, h), 0)
ImageDraw.Draw(mask).rounded_rectangle((K, K, w - K, h), 3 * K, fill=255)
size = (X1 - X0, Y1 - Y0)
im.paste(face.resize(size, Image.LANCZOS), (X0, Y0), mask.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5)))
im.save(sys.argv[2])
