#!/usr/bin/env python3
"""Blinks while the camera rests (T235), in the frames of
  LOOK_FPS=60 LOOK_CHECK=film_rest.py ./capture_look.sh <dir>
Patches of 16 pixels (of a picture 1920 wide) whose mean jumps between two
frames, for every place filmed.
  rest_blinks.py <dir> ...    also writes <dir>/blinks_p<place>.png, where"""
import glob
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

PATCH, LIMIT, SETTLE = 16, 2.5, 12  # pixels; of 255; frames after the stop


def means(file):
    im = Image.open(file).convert("L")
    if im.size[0] > 1920:
        im = im.resize((1920, 1920 * im.size[1] // im.size[0]), Image.BOX)
    a = np.asarray(im, np.float32)
    h, w = (n // PATCH for n in a.shape)
    return a[:h * PATCH, :w * PATCH].reshape(h, PATCH, w, PATCH).mean((1, 3))


if __name__ == "__main__":
    with Pool(8) as pool:
        for folder in sys.argv[1:]:
            for at in range(9):
                files = sorted(glob.glob(f"{folder}/p{at}_*.png"))
                if not files:
                    break
                jump = np.abs(np.diff(np.stack(pool.map(means, files)), axis=0)) > LIMIT
                n = jump.sum((1, 2))
                Image.fromarray(np.clip(jump[SETTLE:].sum(0) * 40, 0, 255).astype(np.uint8)).resize(
                    (jump.shape[2] * PATCH, jump.shape[1] * PATCH), 0).save(f"{folder}/blinks_p{at}.png")
                print(f"{folder.rstrip('/').rsplit('/', 1)[-1]:16s} place {at}: stopping {n[:SETTLE].mean():6.1f}   resting {n[SETTLE:].mean():6.2f}"
                      f" patches a frame, worst {n[SETTLE:].max():4d}, in {np.mean(n[SETTLE:] > 0):.0%} of {len(n) - SETTLE} frames")
