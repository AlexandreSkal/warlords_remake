#!/usr/bin/env python3
"""Patches that flash while the camera moves (T235): pieces of a tree's shadow,
or its shade, that come and go from one frame to the next. For the frames of
  LOOK_FPS=60 LOOK_CHECK=film_pan.py ./capture_look.sh <dir>
Each frame is compared with the one before, laid over it along the ground. A
patch of 16 pixels that turns brighter or darker as a whole counts; leaves and
grass that shimmer do not, zoom_flicker.py finds those.
  shadow_pops.py <dir> ...    also writes <dir>/pops.png, where they are"""
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

from zoom_flicker import laid_over, load, spread

PATCH, LIMIT = 16, 5  # pixels; of 255


def count(folder):
    imgs, cams = load(folder)
    if imgs[0].size[0] > 1920:  # the same patch of ground whatever the resolution
        imgs = [im.resize((1920, 1920 * im.size[1] // im.size[0]), Image.BOX) for im in imgs]
    # Only frames of steady motion: the camera's place is saved a little apart from the picture.
    at = np.array([c["at"] for c in cams])
    step = np.linalg.norm(np.diff(at, axis=0), axis=1)
    moving = [i for i in range(4, len(imgs) - 1) if step[i - 1] > 5 and np.ptp(step[i - 4:i + 1]) < 0.1 * step[i - 1]]
    width, height = (n // PATCH * PATCH for n in imgs[0].size)
    total, found = 0, []
    for i in moving:
        # A picture shows the camera saved one frame before it.
        before = laid_over(imgs[i - 1], cams[i - 2], cams[i - 1], cams[0]["ground"])
        low, high = spread(before)
        now = np.asarray(imgs[i], np.float32)
        change = np.where(before > 0, np.maximum(np.maximum(now - high, low - now), 0), 0)[:height, :width]
        patches = change.reshape(height // PATCH, PATCH, width // PATCH, PATCH).mean((1, 3))
        patches[-4:] = patches[:, :4] = patches[:, -4:] = 0  # the edge of the picture moves in
        found.append(int((patches > LIMIT).sum()))
        total = total + (patches > LIMIT)
    Image.fromarray(np.clip(total * 40, 0, 255).astype(np.uint8)).resize((width, height), 0).save(folder + "/pops.png")
    return f"{folder.rstrip('/').rsplit('/', 1)[-1]:24s} {np.mean(found):7.2f} patches a frame, worst {max(found)}, in {np.mean(np.array(found) > 0):.0%} of {len(found)} frames"


if __name__ == "__main__":
    with Pool(6) as pool:
        for line in pool.imap(count, sys.argv[1:]):
            print(line)
