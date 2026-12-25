"""Turn the purple crystals of a picture to the violet-blue of WBC2 (T336, option A).

    python3 recolour.py <in.png> <out.png>

Only pixels whose hue lies between violet and purple change; the paint (hue 217) stays.
"""
import sys

import numpy as np
from PIL import Image

LOW, HIGH, TO = 236, 290, 241  # degrees; the crystals of BRC0 have a hue of 235 to 240

im = np.asarray(Image.open(sys.argv[1]).convert("HSV")).astype(float)
hue = im[..., 0] * 360 / 255
mask = np.clip((hue - LOW) / 6, 0, 1) * (hue < HIGH) * np.clip((im[..., 1] - 40) / 30, 0, 1)
im[..., 0] = (hue + (TO + (hue - 250) * .25 - hue) * mask) * 255 / 360
rgb = Image.fromarray(im.round().astype("uint8"), "HSV").convert("RGB")
old = Image.open(sys.argv[1]).convert("RGB")
Image.composite(rgb, old, Image.fromarray((mask > 0).astype("uint8") * 255)).save(sys.argv[2])
