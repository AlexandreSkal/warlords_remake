"""Turns the stone of a stage picture on white to the grey of the finished sides (T293).

    python3 stone_colour.py <picture.png> <out.png>

The stages came out redder and lighter than views/body. One small fixed change for all
of them, so the sides keep matching each other. Set by eye: the full difference
measured on the mossy foot turned the wall tops lilac.
"""
import sys
import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
ink = np.clip((250 - a.min(2)) / 25, 0, 1)[..., None]  # 0 on the white background
b = np.clip(a * [0.86, 0.90, 0.88], 0, 255)
Image.fromarray((a * (1 - ink) + b * ink).round().astype("uint8")).save(sys.argv[2])
