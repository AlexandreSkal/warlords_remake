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
from PIL import Image, ImageDraw
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parents[1]))
from climates import BOG, CLIMATES, LEAVES, PLANTS, TABLE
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


def lines(roads, west, north, cell, n):
    """How far each point is from the nearest road, in units."""
    drawn = Image.new("1", (n, n), 1)
    pen = ImageDraw.Draw(drawn)
    for road in roads:
        pen.line([((x - west) / cell, (north - y) / cell) for x, y in road], fill=0)
    drawn = np.asarray(drawn)
    return np.full((n, n), 99, np.float32) if drawn.all() else (nd.distance_transform_edt(drawn) * cell).astype(np.float32)


def bridges(roads, height, west, north, cell):
    """Where a road crosses water: from bank to bank, one bridge each."""
    made, n = [], height.shape[0]
    for road in roads:
        road = np.array(road)
        steps = np.r_[0, np.cumsum(np.hypot(*np.diff(road, axis=0).T))]
        at = np.arange(0, steps[-1], 0.04)
        x, y = np.interp(at, steps, road[:, 0]), np.interp(at, steps, road[:, 1])
        row, column = ((north - y) / cell).astype(int), ((x - west) / cell).astype(int)
        inside = (row >= 0) & (row < n) & (column >= 0) & (column < n)
        wet = inside & (height[row.clip(0, n - 1), column.clip(0, n - 1)] <= 0)
        pieces, count = nd.label(wet)
        for number in range(1, count + 1):
            span = np.flatnonzero(pieces == number)
            first, last = max(span[0] - 3, 0), min(span[-1] + 3, len(at) - 1)
            if first < last and at[last] - at[first] < 4:
                made.append([round(float(part), 3) for part in (x[first], y[first], x[last], y[last])])
    return made


def picture(path, *channels):
    Image.fromarray((np.stack(channels, -1) * 255).clip(0, 255).astype(np.uint8)).save(path, compress_level=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("world", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--at", default="0.5,0.5")
    parser.add_argument("--side", type=int, default=1024)
    parser.add_argument("--fine", type=int, default=4)
    parser.add_argument("--places", type=Path, help="castles get level, open ground")
    parser.add_argument("--details", type=Path, help="roads and craters, see details.py")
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
    west, north = box[1] * SIDE / N - SIDE / 2, SIDE / 2 - box[0] * SIDE / N
    details = json.loads(options.details.read_text()) if options.details else {"roads": [], "craters": []}
    to_road = lines(details["roads"], west, north, cell, n)
    rows, columns = np.mgrid[0:n, 0:n].astype(np.float32)
    rivers = rivers - 0.13 - 0.10 * noise(1 / 4, 4, 3)               # threads that widen and narrow, not ribbons
    water = np.maximum(np.maximum(sea, lakes), rivers) + ragged * 0.035
    chain = big("chain", 1)
    base = nd.gaussian_filter(big("height"), fine * 0.5)
    shares = {name: bigger(land["climate"][..., number], box, fine, 1) for number, name in enumerate(CLIMATES)}
    total = np.maximum(sum(shares.values()), 1e-6)
    shares = {name: share / total for name, share in shares.items()}
    # A swamp is half water: pools that run into each other, crooked channels, islands of mud between them.
    bog = smoothstep(0.25, 0.75, shares["swamp"] + 0.12 * noise(1 / 3, 63, 4)) * smoothstep(0.62, 0.25, base)
    pools = noise(1 / 2.6, 61, 6, 0.55) - 0.72 + 0.35 * noise(1 / 16, 64, 3)
    creeks = 0.15 - np.abs(noise(1 / 6.5, 62, 5, 0.5)) * 1.1
    mire = np.minimum(np.maximum(pools, creeks) * 0.8 + 0.10 * noise(1.4, 70, 5, 0.65), 0.9) - 1.6 * (1 - bog)
    mire = np.where(sea > -0.25, -1, mire)                           # a rim of mud keeps the sea out, but for the creeks
    mire = np.minimum(mire, (to_road - 0.17 + 0.03 * noise(3, 72, 3)) * 1.5)                  # the road is a dam
    water = np.where(bog > 0, np.maximum(water, mire), water)
    for crater in details["craters"]:                                # a small lake on its floor
        away = np.hypot(west + columns * cell - crater["x"], north - rows * cell - crater["y"]) / crater["radius"]
        water = np.maximum(water, (0.34 - away + 0.05 * ragged) * crater["radius"] * 0.8)
    pieces, _ = nd.label(water > 0)                                  # a thread that breaks leaves puddles in a row: only true lakes stay
    sizes = np.bincount(pieces.ravel()) * cell ** 2
    kept = np.zeros(len(sizes), bool)
    kept[np.unique(pieces[(sea > 0) | (lakes > 0.1)])] = True
    kept[np.unique(pieces[bog > 0.5])] = True
    for crater in details["craters"]:
        row, column = int((north - crater["y"]) / cell), int((crater["x"] - west) / cell)
        if 0 <= row < n and 0 <= column < n:
            kept[pieces[row, column]] = True
    kept[np.unique(np.concatenate([pieces[0], pieces[-1], pieces[:, 0], pieces[:, -1]]))] = True
    water = np.where((pieces > 0) & ~(kept | (sizes > 2.5))[pieces], -0.25, water)
    wet = water > 0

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
    height = base * (1 - 0.75 * bog) + rough + (rolling + mesa) * (1 - bog) + dunes
    scar = np.zeros((n, n), np.float32)
    for crater in details["craters"]:                                # a wall thrown up round a bowl, and what flew out of it
        x, y = west + columns * cell - crater["x"], north - rows * cell - crater["y"]
        away = np.hypot(x, y) / crater["radius"] + 0.07 * noise(1 / 1.3, 65, 4)
        rays = 0.5 + 0.5 * np.sin(np.arctan2(y, x) * 11 + 2.5 * noise(1 / 4, 66, 2))
        height = height * smoothstep(0.80, 1.25, away) + 0.05 * smoothstep(1.2, 0.8, away)
        wall = np.where(away < 1, smoothstep(0.52, 1.0, away) ** 1.4, np.exp(-((away - 1).clip(0) / 0.27) ** 1.2))
        height += crater["radius"] * 0.30 * wall * (1 + 0.28 * noise(1 / 1.1, 67, 4))
        scar = np.maximum(scar, np.maximum(smoothstep(1.15, 0.9, away), smoothstep(3.1, 1.0, away) * (0.25 + 0.6 * rays)))
    height = np.where(wet, 0.0, np.maximum(height, 0.012)).astype(np.float32)
    fixed = wet.copy()
    fixed[[0, -1]] = fixed[:, [0, -1]] = True
    flow = np.zeros((n, n), np.float32)
    erode = library(options.out)
    uplift = (high * np.clip(height, 0, 3) * 0.55).astype(np.float32)
    before = height.copy()
    if erode(n, 6, cell, 0.05, 1.5, 2.6, 0.012, 0.012, height, uplift, fixed.astype(np.uint8), flow, 11):
        raise SystemExit("erode: out of memory")
    dy, dx = np.gradient(nd.gaussian_filter(before, 0.25 / cell), cell)
    height += (before - height) * 0.8 * smoothstep(0.14, 0.05, np.hypot(dx, dy)) * ~wet      # water cuts no arrows into a plain
    height = np.where(height > 0, height * (1 + (RISE - 1) * smoothstep(0.05, 0.8, height)), height)
    height += high * 0.016 * noise(5, 45, 3, 0.6) * ~wet
    shore = np.maximum(-water, 0)
    height = np.where(wet, -0.02 - 0.22 * np.clip(water, 0, 4) ** 0.8, np.minimum(height, 0.02 + 1.9 * shore + 0.5 * shore ** 2)).astype(np.float32)

    # What lies on it.
    places = json.loads(options.places.read_text())["places"] if options.places else []
    clear = np.zeros((n, n), np.float32)
    for place in places:                                                # level, open ground for a castle
        if place["kind"] != "castle":
            continue
        column, row = (place["x"] - west) / cell, (north - place["y"]) / cell
        wide = place["wide"] * 0.62
        if not (-wide < column * cell < units + wide and -wide < row * cell < units + wide):
            continue
        away = np.hypot(columns - column, (rows - row)) * cell + 0.17 * wide * patch_of(noise) + 0.10 * wide * noise(0.4, 56, 3)
        level = place["z"]
        part = smoothstep(wide * 1.9, wide * 0.95, away) * ~wet
        height = height * (1 - part) + level * part
        clear = np.maximum(clear, smoothstep(wide * 1.45, wide * 0.95, away))
    trod = smoothstep(0.24, 0.10, to_road) * ~wet                        # a road lies level across the slope
    height = height + (np.where(wet, height, nd.gaussian_filter(np.maximum(height, 0.0), 0.16 / cell)) - height) * trod
    height = np.where(trod > 0.5, np.maximum(height, 0.02), height).astype(np.float32)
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
    inland = smoothstep(-0.05, -0.5, big("sea", 1))
    damp = inland * smoothstep(0.32, 0.02, shore + 0.05 * fine_) * ~wet  # dark, wet banks
    mud = np.float32([0.165, 0.142, 0.090]) * (1 + 0.25 * fine_[..., None])
    moss = np.float32([0.27, 0.31, 0.105]) * (1 + 0.25 * patch[..., None])
    marsh = mud + (moss - mud) * smoothstep(0.10, 0.55, shore + 0.16 * fine_ + 0.10 * patch)[..., None]
    tint = tint + (marsh - tint) * (0.88 * bog)[..., None]
    tint = tint * (1 - 0.38 * damp * (1 - bog))[..., None]
    tint = (tint + (np.float32([0.16, 0.115, 0.10]) - tint) * (0.62 * scar)[..., None]).clip(0.02, 1)
    picture(options.out / "tint.png", *np.moveaxis(tint, -1, 0))
    picture(options.out / "cover.png", rock, snow, np.clip(dry + 0.25 * patch * (dry > 0.05), 0, 1))
    picture(options.out / "cover2.png", smoothstep(-0.05, 0.25, forest) * (1 - clear), beach * (1 - bog), stream * (1 - bog))
    track = smoothstep(0.135, 0.045, to_road + 0.018 * fine_ + 0.022 * noise(4, 71, 3, 0.6)) * ~wet
    picture(options.out / "cover3.png", track, bog * smoothstep(0.75, -0.1, big("sea", 1) + 0.12 * fine_), inland)
    depth = smoothstep(-0.4, 6.5, water + 0.9 * noise(1 / 6, 57, 5, 0.55) * smoothstep(0.3, 2.5, water)) ** 0.8
    deep = nd.distance_transform_edt(wet) * cell                         # a river is dark in the middle and clear at its banks
    depth = depth + (0.75 * smoothstep(0.0, 0.55, deep) - depth) * inland
    foam = smoothstep(0.10, 0.02, np.abs(water - 0.05 + 0.05 * fine_)) * (sea > -0.1) * smoothstep(-0.6, 0.6, patch + fine_) * (1 - 0.7 * bog)
    picture(options.out / "water.png", depth, foam, smoothstep(0.6, 0.0, water))

    # Trees: closed crowns in the woods, a few in the open. Each unit of the world has its own dice, so that squares fit together.
    def plant(per_unit, chance, seed):
        found = []
        for row in range(int(np.floor(-north)), int(np.ceil(units - north))):
            for column in range(int(np.floor(west)), int(np.ceil(west + units))):
                made = np.random.default_rng((seed, row + 200, column + 200)).random((per_unit, 5))
                made[:, 0] = (made[:, 0] + row + north) / cell - 0.5
                made[:, 1] = (made[:, 1] + column - west) / cell - 0.5
                found.append(made)
        found = np.concatenate(found)
        found = found[((found[:, :2] >= 0) & (found[:, :2] < n - 1)).all(1)]
        rows, columns = found[:, :2].astype(int).T
        return found[found[:, 2] < chance[rows, columns]]

    ground = (1 - clear * (fine_ < 0.9)) * smoothstep(0.05, 0.14, shore) * smoothstep(1.55, 1.0, slope) * smoothstep(3.1, 2.2, height + 0.3 * patch)
    ground = ground * smoothstep(0.13, 0.24, to_road) * (1 - 0.95 * smoothstep(0.55, 0.8, scar))
    bank = bog * smoothstep(0.02, 0.05, shore) * smoothstep(0.13, 0.24, to_road) * ~wet
    copse = smoothstep(0.15, 0.75, noise(1 / 2.6, 68, 5, 0.6) + 0.25 * patch)
    woods = plant(95, np.maximum(smoothstep(0.0, 0.22, forest) * ground * (1 - 0.6 * bog), 0.55 * bank * copse), 5)
    loose = plant(26, np.maximum(np.clip(crowd, 0, 1) * smoothstep(0.35, 1.3, patch * 0.8 + 0.5 * fine_ + 0.8 * stream + 0.5 * crowd) * (forest < 0) * ground * (1 - bog), 0.16 * bank), 6)
    shallow = bog * smoothstep(0.30, 0.02, np.abs(water + 0.02)) * smoothstep(0.13, 0.24, to_road)
    reeds = plant(150, 0.75 * shallow * smoothstep(-0.2, 0.6, noise(1 / 1.7, 69, 4)), 7)
    spots = np.concatenate([woods, loose, reeds])
    rows, columns = spots[:, :2].astype(int).T
    odds = np.array([[(BOG if name == "swamp" else TABLE[name][-1]).get(kind, 0) for kind in PLANTS] for name in CLIMATES], np.float32)
    odds = np.stack([shares[name][rows, columns] for name in CLIMATES], -1) @ odds
    up = smoothstep(0.9, 1.7, height[rows, columns] + 0.3 * patch[rows, columns])
    odds *= (1 - up)[:, None]
    odds[:, LEAVES.index("conifer")] += up
    odds[len(woods) + len(loose):] = np.eye(len(PLANTS))[PLANTS.index("reed")]
    odds = np.cumsum(odds, 1)
    kind = np.minimum((spots[:, 3:4] * odds[:, -1:] > odds).sum(1), len(PLANTS) - 1)
    size = (0.7 + 0.6 * spots[:, 4]) * np.r_[np.ones(len(woods)), np.full(len(loose), 0.8), np.ones(len(reeds))]
    at = np.stack([west + (spots[:, 1] + 0.5) * cell, north - (spots[:, 0] + 0.5) * cell, np.maximum(height[rows, columns], 0) - 0.01], -1)
    np.savez(options.out / "region.npz", height=height, at=at.astype(np.float32), kind=kind.astype(np.int32), size=size.astype(np.float32), frost=snow[rows, columns])
    (options.out / "region.json").write_text(json.dumps({"west": west, "north": north, "units": units, "n": n, "bridges": bridges(details["roads"], height, west, north, cell)}))
    print("square", box, units, "units, highest", round(float(height.max()), 2), "trees", len(woods), len(loose), "reeds", len(reeds))
    lit = ((-gx * 0.6 + gy * -0.6 + 0.8) / np.sqrt(slope ** 2 + 1)).clip(0, 1.3)
    look = np.where(wet[..., None], [0.2, 0.35, 0.5], tint * (1 - snow[..., None]) + snow[..., None]) * lit[..., None]
    look = np.where((track > 0.5)[..., None], [0.9, 0.8, 0.5], look)
    look = np.where(((forest > 0) & (ground > 0.3))[..., None], look * [0.4, 0.55, 0.35], look)
    Image.fromarray((look[::2, ::2] * 255).clip(0, 255).astype(np.uint8)).save(options.out / "look.jpg")


if __name__ == "__main__":
    main()
