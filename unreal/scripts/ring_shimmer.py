"""How much selection rings shimmer (T156), from the pictures of
LOOK_STILL=1 LOOK_CHECK=check_selection.py ./capture_look.sh <dir>.
Usage: ring_shimmer.py <dir>. Fails when over 2 % of the ring's pixels jump."""
import glob
import sys

import numpy as np
from PIL import Image


def load(name):
    files = sorted(glob.glob(f"{sys.argv[1]}/{name}*.png"))
    return np.stack([np.asarray(Image.open(f).convert("L"), float) for f in files])


rings, bare = load("rings"), load("bare")
on = rings.mean(0) - bare.mean(0) > 25
print("ring pixels", on.sum())
for name, frames in (("rings", rings), ("bare", bare)):
    step = np.abs(np.diff(frames, axis=0))[:, on]
    jumps = (step > 25).mean()
    print(f"{name}: mean step {step.mean():.2f}, jumps {jumps:.2%}")
    if on.sum() < 1000 or jumps > 0.02:
        sys.exit("FAILED")
