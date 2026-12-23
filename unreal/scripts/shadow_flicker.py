#!/usr/bin/env python3
"""How much the shadows blink in frames taken in a row by check_smooth.py
(third argument of capture_look.sh = 1): share of very dark pixels per frame.
A steady scene changes by a few percent from one frame to the next.
  shadow_flicker.py <folder>"""
import glob
import sys

from PIL import Image

dark = []
for path in sorted(glob.glob(sys.argv[1] + "/walk_*.png")):
    h = Image.open(path).convert("L").crop((400, 480, 1700, 860)).histogram()
    dark.append(100 * sum(h[:14]) / sum(h))
steps = [abs(b - a) for a, b in zip(dark, dark[1:])]
print("dark % per frame:", " ".join(f"{d:.1f}" for d in dark))
print(f"largest jump {max(steps):.2f} points")
