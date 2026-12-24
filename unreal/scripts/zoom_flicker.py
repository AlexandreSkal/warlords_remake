#!/usr/bin/env python3
"""Where the picture blinks while the camera zooms (T163), from the frames of
  LOOK_CHECK=film_zoom.py ./capture_look.sh <dir>
Both neighbours of each frame are laid over it along the ground, so the zoom
itself cancels out. A pixel blinks when it is brighter, or darker, than both, and jumps when it
differs a lot from the frame before (things that pop in or out).
  zoom_flicker.py <dir>    also writes <dir>/blink.png, the sum of all frames"""
import glob
import json
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

LIMIT = 16  # of 255; smaller changes are hard to see
SLACK = 2  # pixels each way; the ground is not flat, so the frames never lie exactly on each other


def to_picture(cam, ground, w, h):
    """Matrix from a point on the ground to a pixel."""
    p, y = np.radians(cam["pitch"]), np.radians(cam["yaw"])
    ahead = np.array([np.cos(p) * np.cos(y), np.cos(p) * np.sin(y), np.sin(p)])
    right = np.array([-np.sin(y), np.cos(y), 0.0])
    down = -np.cross(ahead, right)
    f = w / 2 / np.tan(np.radians(cam["fov"]) / 2)
    m = np.stack([f * right + w / 2 * ahead, f * down + h / 2 * ahead, ahead])
    return np.column_stack([m[:, 0], m[:, 1], m @ (np.array([0, 0, ground]) - np.array(cam["at"]))])


def laid_over(img, cam, target, ground):
    """img, seen by cam, as the target camera would see that ground."""
    m = to_picture(cam, ground, *img.size) @ np.linalg.inv(to_picture(target, ground, *img.size))
    m /= m[2, 2]
    out = img.transform(img.size, Image.Transform.PERSPECTIVE, m.flatten()[:8], Image.Resampling.BICUBIC, fillcolor=0)
    return np.asarray(out, np.float32)


def spread(a):
    """The darkest and the brightest value near each pixel."""
    out = []
    for pick in (np.minimum, np.maximum):
        m = a
        for axis in (0, 1):
            m = pick.reduce([np.roll(m, k, axis) for k in range(-SLACK, SLACK + 1)])
        out.append(m)
    return out


def load(folder):
    cams = json.load(open(folder + "/camera.json"))
    imgs = [Image.open(f).convert("L") for f in sorted(glob.glob(folder + "/zoom_*.png"))]
    return imgs, cams


def lag(imgs, cams):
    """Frames between a saved camera and its picture: the best fit."""
    def error(d):
        i = 8
        a = laid_over(imgs[i], cams[i + d], cams[i + 1 + d], cams[0]["ground"])
        return np.abs(a - np.asarray(imgs[i + 1], np.float32))[100:-100, 100:-100].mean()
    return min(range(-2, 3), key=error)


def look_at(job):
    """Blinking picture, blinking % and jumping % of the frame in the middle."""
    imgs, cams, ground = job
    a, b = (laid_over(imgs[j], cams[j], cams[1], ground) for j in (0, 2))
    now = np.asarray(imgs[1], np.float32)
    (a_low, a_high), (b_low, b_high) = spread(a), spread(b)
    blink = np.maximum(np.maximum(now - np.maximum(a_high, b_high), np.minimum(a_low, b_low) - now), 0)
    blink = blink * ((a_low > 0) & (b_low > 0))
    jump = (np.maximum(now - a_high, a_low - now) > 2 * LIMIT) & (a_low > 0)
    return blink, (blink > LIMIT).mean() * 100, jump.mean() * 100


def main():
    imgs, cams = load(sys.argv[1])
    d, ground = lag(imgs, cams), cams[0]["ground"]
    jobs = ((imgs[i - 1:i + 2], cams[i + d - 1:i + d + 2], ground) for i in range(3, len(imgs) - 3))
    total, shares, jumps = 0, [], []
    with Pool(6) as pool:
        for blink, share, jump in pool.imap(look_at, jobs):
            total = total + blink
            shares.append(share)
            jumps.append(jump)
    print("blinking % per frame:", " ".join(f"{x:.2f}" for x in shares))
    print("jumping %  per frame:", " ".join(f"{x:.2f}" for x in jumps))
    print(f"jumps mean {np.mean(jumps):.3f} %, worst {max(jumps):.3f} % at frame {3 + int(np.argmax(jumps))}")
    print(f"mean {np.mean(shares):.3f} %, worst {max(shares):.3f} %  (camera lag {d})")
    Image.fromarray(np.clip(total * 2, 0, 255).astype(np.uint8)).save(sys.argv[1] + "/blink.png")


if __name__ == "__main__":
    main()
