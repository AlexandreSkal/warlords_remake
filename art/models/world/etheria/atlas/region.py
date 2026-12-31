# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Cut a square out of the world of Etheria and make it fine enough to be seen from near (T716).

    uv run region.py <folder of terrain.py and paint.py> <out folder> --at 0.83,0.49 --side 1024 [--fine 4]

--at is the middle of the square on the world (0 to 1, east and south), --side its pixels of the 3072 of the world.
Writes region.npz (height, trees) and the pictures that render.py lays over it. One unit is 1/200 of the world, as in build.py.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parents[1]))
from climates import CLIMATES, LEAVES, TABLE
from terrain import N, SIDE, library, smoothstep

RISE = 1.55         # mountains higher than their castles (owner, 2026-12-31)
DRY = ("horn", "savanna", "desert", "badland")


def bigger(a, box, fine, order=3):
    """The square of a map of the whole world, with `fine` points for each of its pixels."""
    scale = a.shape[0] / N
    top, left, side = (value * scale for value in box)
    at = (np.arange(int(box[2] * fine)) + 0.5) / fine * scale - 0.5
    rows, columns = np.meshgrid(top + at, left + at, indexing="ij")
    return nd.map_coordinates(a.astype(np.float32), [rows, columns], order=order, mode="nearest").astype(np.float32)


class Noise:
    """Smooth noise of about -1 to 1 that belongs to the world, not to the square: squares taken one by one fit together."""

    def __init__(self, box, fine):
        self.top, self.left, side = (value * SIDE / N for value in box)
        self.n, self.fine = box[2] * fine, fine
        self.at = (np.arange(self.n) + 0.5) * side / self.n

    def __call__(self, per_unit, seed, octaves=5, gain=0.5):
        total, weight = np.zeros((self.n, self.n), np.float32), 0.0
        for octave in range(octaves):
            count = max(2, round(SIDE * per_unit * 2 ** octave))
            if count * 2 > N * self.fine:
                break
            rows, first = self.spline(self.top, count)
            columns, second = self.spline(self.left, count)
            rng = np.random.default_rng((seed, octave))
            grid = rng.standard_normal((count + 5, count + 5), np.float32)[first:first + rows.shape[1], second:second + columns.shape[1]]
            total += rows @ grid @ columns.T * gain ** octave
            weight += gain ** (2 * octave)
        return total / np.sqrt(max(weight, 1e-6)) * 1.5

    def spline(self, start, count):
        at = (start + self.at) / SIDE * count + 1.5
        first = np.floor(at).astype(int)
        t, low = (at - first).astype(np.float32), int(first[0]) - 1
        made = np.zeros((self.n, int(first[-1]) - low + 3), np.float32)
        for offset, part in enumerate(((1 - t) ** 3, 3 * t ** 3 - 6 * t ** 2 + 4, -3 * t ** 3 + 3 * t ** 2 + 3 * t + 1, t ** 3)):
            made[np.arange(self.n), first - 1 - low + offset] += part / 6
        return made, max(low, 0)


def patch_of(noise):
    return noise(1.1, 47, 3)


def picture(path, *channels):
    Image.fromarray((np.stack(channels, -1) * 255).clip(0, 255).astype(np.uint8)).save(path, compress_level=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("world", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--at", default="0.5,0.5")
    parser.add_argument("--side", type=int, default=1024)
    parser.add_argument("--fine", type=int, default=4)
    parser.add_argument("--places", type=Path)
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    x, y = (float(part) * N for part in options.at.split(","))
    side, fine = options.side, options.fine
    box = (round(y - side / 2), round(x - side / 2), side)
    n, cell = side * fine, SIDE / N / fine
    units = side * SIDE / N
    land, noise = np.load(options.world / "terrain.npz"), Noise(box, fine)

    def big(name, order=3):
        return bigger(land[name], box, fine, order)

    sea, lakes, rivers = big("sea"), big("lakes"), big("rivers")
    ragged = noise(2.2, 3, 5, 0.6)
    rivers = rivers - 0.13 - 0.10 * noise(1 / 4, 4, 3)               # threads that widen and narrow, not ribbons
    water = np.maximum(np.maximum(sea, lakes), rivers) + ragged * 0.035
    pieces, _ = nd.label(water > 0)                                  # a thread that breaks leaves puddles in a row: only true lakes stay
    sizes = np.bincount(pieces.ravel()) * cell ** 2
    kept = np.zeros(len(sizes), bool)
    kept[np.unique(pieces[(sea > 0) | (lakes > 0.1)])] = True
    kept[np.unique(np.concatenate([pieces[0], pieces[-1], pieces[:, 0], pieces[:, -1]]))] = True
    water = np.where((pieces > 0) & ~(kept | (sizes > 2.5))[pieces], -0.25, water)
    wet = water > 0
    chain = big("chain", 1)
    base = nd.gaussian_filter(big("height"), fine * 0.5)
    shares = {name: bigger(land["climate"][..., number], box, fine, 1) for number, name in enumerate(CLIMATES)}
    total = np.maximum(sum(shares.values()), 1e-6)
    shares = {name: share / total for name, share in shares.items()}

    # Ridges and gullies that the world map is too coarse for: broken rock first, then water finds its way down it.
    high = smoothstep(0.10, 1.3, base)
    ridge = 1 - np.abs(noise(1 / 2.4, 41, 6, 0.52))
    crag = 1 - np.abs(noise(1 / 0.7, 42, 5, 0.55))
    rough = high * (0.55 * (ridge - 0.55) + 0.17 * (crag - 0.5))
    rolling = (1 - high) * smoothstep(0.05, 0.6, -water) * (0.10 * (noise(1 / 5, 43, 5, 0.45) + 0.4) + 0.012 * noise(1.2, 44, 3))
    # Dry lands are tables of rock with steps, not a plain.
    arid = sum(shares[name] for name in DRY)
    table = noise(1 / 7, 46, 6, 0.5)
    mesa = arid * (1 - high) * (0.30 * smoothstep(0.55, 0.70, table) + 0.24 * smoothstep(1.0, 1.12, table)) * smoothstep(0.25, 1.1, -water)
    sand = (shares["desert"] + 0.6 * shares["horn"] + 0.35 * shares["savanna"] + 0.6 * shares["badland"]) * (1 - high) * smoothstep(0.35, 1.2, -water)
    dunes = (1 - np.abs(noise(1 / 1.5, 48, 2, 0.35))).clip(0) ** 2 * 0.085 * smoothstep(-0.3, 0.5, noise(1 / 11, 49, 3)) * sand
    height = np.where(wet, 0.0, np.maximum(base + rough + rolling + mesa + dunes, 0.012)).astype(np.float32)
    fixed = wet.copy()
    fixed[[0, -1]] = fixed[:, [0, -1]] = True
    flow = np.zeros((n, n), np.float32)
    erode = library(options.out)
    uplift = (high * np.clip(height, 0, 3) * 0.55).astype(np.float32)
    if erode(n, 6, cell, 0.05, 1.5, 2.6, 0.012, 0.012, height, uplift, fixed.astype(np.uint8), flow, 11):
        raise SystemExit("erode: out of memory")
    height = np.where(height > 0, height * (1 + (RISE - 1) * smoothstep(0.05, 0.8, height)), height)
    height += high * 0.016 * noise(5, 45, 3, 0.6) * ~wet
    shore = np.maximum(-water, 0)
    height = np.where(wet, -0.02 - 0.22 * np.clip(water, 0, 4) ** 0.8, np.minimum(height, 0.02 + 1.9 * shore + 0.5 * shore ** 2)).astype(np.float32)

    # What lies on it.
    west, north = box[1] * SIDE / N - SIDE / 2, SIDE / 2 - box[0] * SIDE / N
    places = json.loads(options.places.read_text())["places"] if options.places else []
    rows, columns = np.mgrid[0:n, 0:n].astype(np.float32)
    clear = np.zeros((n, n), np.float32)
    for place in places:                                                # level, open ground for a castle or a landmark
        column, row = (place["x"] - west) / cell, (north - place["y"]) / cell
        wide = place["wide"] * 0.62
        if not (-wide < column * cell < units + wide and -wide < row * cell < units + wide):
            continue
        away = np.hypot(columns - column, (rows - row)) * cell + 0.17 * wide * patch_of(noise) + 0.10 * wide * noise(0.4, 56, 3)
        level = place["z"]
        part = smoothstep(wide * 1.9, wide * 0.95, away) * ~wet
        height = height * (1 - part) + level * part
        clear = np.maximum(clear, smoothstep(wide * 1.45, wide * 0.95, away))
    height = height.astype(np.float32)
    gy, gx = np.gradient(height, cell)
    slope = np.hypot(gx, gy)
    fine_, patch = noise(2, 51, 4, 0.6), noise(1 / 6, 52, 6, 0.55)
    hollow = nd.gaussian_filter(height, 0.16 / cell) - height
    snow_line = sum(share * TABLE[name][4] for name, share in shares.items()) * RISE
    pale = sum(share * TABLE[name][5] for name, share in shares.items())
    crowd = sum(share * TABLE[name][6] for name, share in shares.items())
    dry = sum(shares[name] for name in DRY)
    rock = smoothstep(0.62, 1.15, slope + 0.18 * fine_ + 0.25 * smoothstep(0.8, 2.5, height))
    snow = smoothstep(-0.30, 0.30, height - snow_line + 0.30 * patch + 0.10 * fine_ + 0.35 + 2.0 * hollow.clip(-0.15, 0.15)) * (snow_line > 0.3)
    snow = np.maximum(snow, smoothstep(0.95, 1.4, pale * 1.5 + 0.3 * patch + 0.2 * fine_)) * (1 - 0.85 * smoothstep(1.7, 2.6, slope + 0.35 * fine_)) * smoothstep(0.0, 0.1, shore)
    forest = big("forest", 1) + 0.55 * noise(1 / 1.6, 53, 5, 0.6) + 0.35 * patch
    beach = smoothstep(0.26, 0.05, shore + 0.05 * fine_) * smoothstep(0.02, 0.4, big("sea", 1) + 0.5)
    stream = smoothstep(0.02, 0.6, flow) * (1 - rock)
    tint = np.stack([bigger(np.asarray(Image.open(options.world / "ground.png"))[..., i], box, fine, 1) for i in range(3)], -1) / 255
    grey = tint.mean(-1, keepdims=True)
    tint = grey + (tint - grey) * 1.45
    broad = noise(1 / 13, 54, 5, 0.6)                                  # no plain is of one colour
    tint = (tint * (1 + 0.13 * broad[..., None]) + np.stack([0.03, 0.0, -0.025], -1) * noise(1 / 5, 55, 4)[..., None]).clip(0.02, 1)
    picture(options.out / "tint.png", *np.moveaxis(tint, -1, 0))
    picture(options.out / "cover.png", rock, snow, np.clip(dry + 0.25 * patch * (dry > 0.05), 0, 1))
    picture(options.out / "cover2.png", smoothstep(-0.05, 0.25, forest) * (1 - clear), beach, stream)
    depth = smoothstep(-0.4, 6.5, water + 0.9 * noise(1 / 6, 57, 5, 0.55) * smoothstep(0.3, 2.5, water)) ** 0.8
    foam = smoothstep(0.10, 0.02, np.abs(water - 0.05 + 0.05 * fine_)) * (sea > -0.1) * smoothstep(-0.6, 0.6, patch + fine_)
    picture(options.out / "water.png", depth, foam, smoothstep(0.6, 0.0, water))

    # Trees: closed crowns in the woods, a few in the open.
    rng = np.random.default_rng(5)

    def plant(per_unit, chance):
        spots = rng.random((int(per_unit * units ** 2), 2)) * (n - 1)
        rows, columns = spots.astype(int).T
        return spots[rng.random(len(spots)) < chance[rows, columns]]

    ground = (1 - clear * (fine_ < 0.9)) * smoothstep(0.05, 0.14, shore) * smoothstep(1.55, 1.0, slope) * smoothstep(3.1, 2.2, height + 0.3 * patch)
    woods = plant(95, smoothstep(0.0, 0.22, forest) * ground)
    loose = plant(26, np.clip(crowd, 0, 1) * smoothstep(0.35, 1.3, patch * 0.8 + 0.5 * fine_ + 0.8 * stream + 0.5 * crowd) * (forest < 0) * ground)
    spots = np.concatenate([woods, loose])
    rows, columns = spots.astype(int).T
    odds = np.array([[TABLE[name][-1].get(kind, 0) for kind in LEAVES] for name in CLIMATES], np.float32)
    odds = np.stack([shares[name][rows, columns] for name in CLIMATES], -1) @ odds
    up = smoothstep(0.9, 1.7, height[rows, columns] + 0.3 * patch[rows, columns])
    odds *= (1 - up)[:, None]
    odds[:, LEAVES.index("conifer")] += up
    odds = np.cumsum(odds, 1)
    kind = np.minimum((rng.random(len(spots))[:, None] * odds[:, -1:] > odds).sum(1), len(LEAVES) - 1)
    size = rng.uniform(0.7, 1.3, len(spots)) * np.r_[np.ones(len(woods)), np.full(len(loose), 0.8)]
    at = np.stack([west + (spots[:, 1] + 0.5) * cell, north - (spots[:, 0] + 0.5) * cell, height[rows, columns] - 0.01], -1)
    np.savez(options.out / "region.npz", height=height, at=at.astype(np.float32), kind=kind.astype(np.int32), size=size.astype(np.float32), frost=snow[rows, columns])
    (options.out / "region.json").write_text(json.dumps({"west": west, "north": north, "units": units, "n": n}))
    print("square", box, units, "units, highest", round(float(height.max()), 2), "trees", len(woods), len(loose))
    lit = ((-gx * 0.6 + gy * -0.6 + 0.8) / np.sqrt(slope ** 2 + 1)).clip(0, 1.3)
    look = np.where(wet[..., None], [0.2, 0.35, 0.5], tint * (1 - snow[..., None]) + snow[..., None]) * lit[..., None]
    look = np.where(((forest > 0) & (ground > 0.3))[..., None], look * [0.4, 0.55, 0.35], look)
    Image.fromarray((look[::2, ::2] * 255).clip(0, 255).astype(np.uint8)).save(options.out / "look.jpg")


if __name__ == "__main__":
    main()
