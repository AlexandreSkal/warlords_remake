# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Cut the plates of render.py into the tiles that the game loads (T716).

    uv run tiles.py <out folder> <plates of the whole world>:<ppu> [<plates of a stretch>:<ppu> ...] [--quality 88]

Out folder: level-<n>/<column>_<row>.jpg of 512 pixels and atlas.json. Level 0 is the finest, each next one half as fine. A stretch lies over
the world and fades into it at its edges. Above the fineness of the world only the tiles inside a stretch exist; the game shows a coarser one there.
"""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

EDGE = 24                    # as in render.py
TILE = 512
WIDE, HIGH = 200.0, 200 * math.sin(math.radians(48))
FADE = 2.5                   # units
Image.MAX_IMAGE_PIXELS = None


def assembled(folder):
    """The plates of a folder as one picture, and its corner on the picture of the whole world."""
    plates = [(*map(int, file.stem.split("_")), file) for file in sorted(folder.glob("*_*.png")) if ".part" not in file.name]
    assert plates, folder
    left, top = min(p[0] for p in plates), min(p[1] for p in plates)
    parts = []
    with ThreadPoolExecutor(8) as pool:
        for (x, y, _), image in zip(plates, pool.map(lambda p: np.asarray(Image.open(p[2]).convert("RGB"))[EDGE:-EDGE, EDGE:-EDGE], plates)):
            parts.append((x - left, y - top, image))
    whole = np.zeros((max(y + i.shape[0] for _, y, i in parts), max(x + i.shape[1] for x, _, i in parts), 3), np.uint8)
    for x, y, image in parts:
        whole[y:y + image.shape[0], x:x + image.shape[1]] = image
    return whole, left, top


def half(image):
    """Half as wide and high; an odd last line is doubled."""
    image = np.pad(image, ((0, image.shape[0] % 2), (0, image.shape[1] % 2), (0, 0)), mode="edge")
    small = np.empty((image.shape[0] // 2, image.shape[1] // 2, 3), np.uint8)
    for top in range(0, len(small), 1024):
        part = image[top * 2:top * 2 + 2048].astype(np.uint16)
        small[top:top + 1024] = (part[::2, ::2] + part[1::2, ::2] + part[::2, 1::2] + part[1::2, 1::2] + 2) // 4
    return small


def weight(shape, left, top, ppu):
    """How much of the stretch is seen: it fades towards the edges that are not those of the world."""
    def side(length, first, world):
        at = np.arange(length) + 0.5
        near = at if first > 0 else np.full(length, 1e9)
        far = length - at if first + length < world - 1 else np.full(length, 1e9)
        part = np.clip(np.minimum(near, far) / (FADE * ppu), 0, 1)
        return part * part * (3 - 2 * part)
    return (side(shape[0], top, HIGH * ppu)[:, None] * side(shape[1], left, WIDE * ppu)[None, :]).astype(np.float32)[..., None]


def faded(image, left, top, ppu, world, base):
    """The stretch goes over into the world at its edges, already at its own fineness, so that no line is seen where its tiles end."""
    image = image[:round(HIGH * ppu) - top, :round(WIDE * ppu) - left]
    high, wide = image.shape[:2]
    times = ppu / base
    under = Image.fromarray(world).resize((wide, high), Image.BICUBIC, box=(left / times, top / times, min((left + wide) / times, world.shape[1]), min((top + high) / times, world.shape[0])))
    under, part = np.asarray(under), weight((high, wide), left, top, ppu)
    made = np.empty_like(image)
    for row in range(0, high, 512):                             # in strips, for the memory
        cut_ = np.s_[row:row + 512]
        made[cut_] = (under[cut_] + (image[cut_].astype(np.float32) - under[cut_]) * part[cut_]).round().astype(np.uint8)
    return made


def cut(image, folder, left, top, quality, whole_only):
    """Tiles of the picture, whose corner lies at left, top of the world; whole_only leaves out those it covers in part."""
    folder.mkdir(parents=True, exist_ok=True)
    jobs = []
    for row in range(top // TILE, (top + image.shape[0] - 1) // TILE + 1):
        for column in range(left // TILE, (left + image.shape[1] - 1) // TILE + 1):
            y, x = row * TILE - top, column * TILE - left
            if whole_only and (y < 0 or x < 0 or (y + TILE > image.shape[0] and whole_only[1]) or (x + TILE > image.shape[1] and whole_only[0])):
                continue
            jobs.append((column, row, image[max(y, 0):y + TILE, max(x, 0):x + TILE]))

    def save(job):
        part = np.pad(job[2], ((0, TILE - job[2].shape[0]), (0, TILE - job[2].shape[1]), (0, 0)), mode="edge")     # the edge of the world
        file = folder / f"{job[0]}_{job[1]}.jpg"
        Image.fromarray(part).save(file, quality=quality, subsampling=0)
        return file.stat().st_size

    with ThreadPoolExecutor(12) as pool:
        sizes = list(pool.map(save, jobs))
    return len(sizes), sum(sizes)


def main():
    given = sys.argv[1:]
    quality = int(given.pop(given.index("--quality") + 1)) if "--quality" in given else 88
    given = [part for part in given if part != "--quality"]
    out = Path(given[0]).expanduser()
    layers = []
    for part in given[1:]:
        folder, ppu = part.rsplit(":", 1)
        layers.append((*assembled(Path(folder).expanduser()), int(ppu)))
    (world, left, top, base), stretches = layers[0], layers[1:]
    assert left == top == 0, "the first is the whole world"
    stretches = [(faded(image, x, y, own, world, base), x, y, own) for image, x, y, own in stretches]
    finest = max(layer[3] for layer in layers)
    levels, ppu, about = [], finest, []
    while True:
        level = len(levels)
        folder = out / f"level-{level}"
        for old in folder.glob("*.jpg"):
            old.unlink()
        count = size = 0
        if ppu > base:
            for index, (image, x, y, own) in enumerate(stretches):
                if own != ppu:
                    continue
                ends = (x + image.shape[1] < WIDE * ppu - 1, y + image.shape[0] < HIGH * ppu - 1)
                made = cut(image, folder, x, y, quality, ends if any(ends) or x or y else None)
                count, size = count + made[0], size + made[1]
                stretches[index] = (half(image), x // 2, y // 2, own // 2)
        else:
            if ppu == base:
                for image, x, y, own in stretches:
                    assert own == ppu
                    high, wide = min(image.shape[0], world.shape[0] - y), min(image.shape[1], world.shape[1] - x)
                    world[y:y + high, x:x + wide] = image[:high, :wide]
            count, size = cut(world, folder, 0, 0, quality, None)
            world = half(world)
        levels.append(ppu)
        about.append({"level": level, "ppu": ppu, "tiles": count, "megabytes": round(size / 1e6, 1)})
        print(about[-1], flush=True)
        if ppu <= 5:
            break
        ppu //= 2
    (out / "atlas.json").write_text(json.dumps({"format": "warlords-atlas", "version": 1, "tile": TILE, "points": 10, "levels": [each / 10 for each in levels], "about": about}, indent=1) + "\n")


if __name__ == "__main__":
    main()
