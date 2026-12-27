"""Bring blue that came out too bright back to the worn blue of the race (straps of option B).

    python3 calm_blue.py <picture> [...]   (changes the files)
"""
import sys

import numpy as np
from PIL import Image

for path in sys.argv[1:]:
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(float)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # Worn blue #2F5FA8 keeps red and green at 0.28 and 0.57 of blue; brighter blue has far less.
    bright = np.clip((0.50 - g / np.maximum(b, 1)) / 0.15, 0, 1) * (b > 60) * (b > 1.6 * r)
    level = b * 0.80
    worn = np.stack([level * 0.36, level * 0.58, level], -1)
    out = rgb + (worn - rgb) * bright[..., None]
    print(path, int((bright > .5).sum()), "pixels")
    Image.fromarray(out.round().astype("uint8")).save(path, optimize=True)
