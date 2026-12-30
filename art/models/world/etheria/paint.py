# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Colour the land of terrain.py and plant its trees: uv run paint.py <folder with terrain.npz> [--far]

Writes ground.png, water.png, foam.png, lava.png and trees.npz (kind is the place in LEAVES of climates.py).
With --far the land is as big as a continent (T631): no single tree, woods are a cover in the colour of their leaves (cover.npy is how
high it stands), climates melt into each other, rivers are threads and the coast has no white line.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from climates import LEAVES, TABLE
from terrain import N, SIDE, noise, resize, smoothstep


def mix(a, b, t):
    return a + (np.asarray(b, np.float32) - a) * t[..., None]


def save(path, colour):
    Image.fromarray(colour.clip(0, 255).astype(np.uint8)).save(path)


# Colour of a wood of each kind of LEAVES seen from so far that its trees cannot be told apart.
CANOPY = np.float32([(44, 60, 30), (34, 48, 32), (46, 74, 30), (92, 66, 104), (46, 42, 52), (112, 98, 54), (74, 66, 56), (150, 122, 44)])


def melt(climate, dry, width):
    """Climates shared over a wide belt, but never across the sea."""
    dry = nd.zoom(dry.astype(np.float32), 0.25, order=1)[..., None]
    size = (width, width, 0)
    return nd.gaussian_filter(climate * dry, size) / np.maximum(nd.gaussian_filter(dry, size), 1e-4)


def main(folder, far=False):
    land = dict(np.load(folder / "terrain.npz"))
    height, forest = land["height"], land["forest"]
    if far:
        land["climate"] = melt(land["climate"], land["sea"] < 0, 17)
    water = np.maximum(np.maximum(land["sea"], land["lakes"]), land["rivers"])
    gy, gx = np.gradient(nd.gaussian_filter(height, 0.7), SIDE / N)
    slope = np.hypot(gx, gy)
    hollow = nd.gaussian_filter(height, 4) - height                       # above 0 in valleys, below on ridges
    stream = smoothstep(0.5, 3, np.log10(land["flow"] / (SIDE / N) ** 2 + 1))
    patch, fine, grain = noise(N, 1 / 14, 31, 6, 0.6), noise(N, 1 / 90, 32, 5, 0.7), noise(N, 1 / 500, 33, 2)
    v = np.linspace(0, 1, N)[:, None]                                     # 0 is the north of the world, 1 its south
    slow, quick = smoothstep(-0.5, 1.0, patch), smoothstep(0.3, 1.4, patch * 0.4 + fine)
    valley = np.clip(stream * 0.7 + smoothstep(0.0, 0.10, hollow) * 0.4, 0, 1)
    ground, stone = np.zeros(height.shape + (3,), np.float32), np.zeros(height.shape + (3,), np.float32)
    total, line, pale, crowd = (np.zeros_like(height) for _ in range(4))
    shares, part = [], {}
    with ThreadPoolExecutor(8) as pool:                                   # numpy lets go of the lock: this is most of the time
        lands = list(pool.map(lambda number: resize(land["climate"][..., number], N), range(len(TABLE))))
    for number, (name, (main_, second, low, rock, snow_at, cover, trees, leaves)) in enumerate(TABLE.items()):
        here = lands[number]
        part[name] = here
        share = np.clip(here + (0.16 * patch * (-1) ** number + 0.08 * fine) * (here > 0.03) * (here < 0.97), 0, 1) ** 2 + 1e-6 * here
        total += share
        ground += mix(mix(np.broadcast_to(np.float32(main_), ground.shape), second, slow * 0.8 + quick * 0.2), low, valley) * share[..., None]
        stone += np.float32(rock) * share[..., None]
        line, pale, crowd = line + share * snow_at, pale + share * cover, crowd + share * trees
        shares.append(share[::4, ::4].copy())
    total = np.maximum(total, 1e-6)
    ground, stone = ground / total[..., None], stone / total[..., None]
    ground = ground.mean(-1, keepdims=True) * 0.24 + ground * 0.76          # as pale as land seen from far above
    line, pale, crowd = line / total, pale / total, crowd / total
    desert, burnt_land, swamp = part["desert"], part["burnt"], np.maximum(part["swamp"], 0)
    rocky = smoothstep(0.42, 0.95, slope + 0.12 * fine)
    beach = smoothstep(0.32, 0.10, -land["sea"] + 0.06 * fine) * smoothstep(0.16, 0.06, height) * (0.3 if far else 1)
    shade = (1 - 0.9 * np.clip(hollow, -0.12, 0.15))[..., None] * (1 + 0.05 * fine + 0.05 * grain)[..., None]

    if far:
        canopy = sum(share[..., None] * (sum(part_ * CANOPY[LEAVES.index(kind)] for kind, part_ in row[-1].items()) / sum(row[-1].values()))
                     for share, row in zip(shares, TABLE.values())) / np.maximum(sum(shares), 1e-6)[..., None]
        canopy = np.stack([resize(canopy[..., i].astype(np.float32), N) for i in range(3)], -1) * (1 + 0.16 * fine + 0.10 * grain + 0.10 * patch)[..., None]
        edge = forest / 2.2 + 0.42 * fine + 0.18 * patch                      # clearings inside, scattered woods outside
        thick = smoothstep(-0.25, 0.75, edge) * 0.95
        thin = np.clip(crowd, 0, 1) * smoothstep(0.1, 1.3, patch * 0.7 + fine * 0.6 + stream * 0.8 + 0.4 * crowd) * 0.8
        cover_of = np.maximum(thick, thin) * smoothstep(1.3, 0.7, slope) * smoothstep(2.0, 1.1, height) * smoothstep(0.02, 0.12, -water)
        ground = mix(ground, canopy, cover_of)
        np.save(folder / "cover.npy", (cover_of * (0.045 + 0.02 * grain + 0.02 * fine)).clip(0, None).astype(np.float32))
    else:
        ground = mix(ground, ground.mean(-1, keepdims=True) * [0.62, 0.72, 0.44], smoothstep(-0.05, 0.12, forest) * 0.75)
    ground = mix(ground, stone, smoothstep(0.7, 1.6, height + 0.25 * patch) * 0.55)
    layers = np.sin(height * 26 + patch * 2.5) * 0.08 + 0.10 * fine
    ground = mix(ground, stone * (1 + layers[..., None]), rocky)
    ground = mix(ground, [204, 184, 140], beach * (1 - smoothstep(0.2, 0.7, pale)) * (1 - 0.85 * np.clip(swamp + burnt_land + part["coal"], 0, 1)))
    lava = land["lava"]
    burnt = smoothstep(0.02, 0.5, lava + 0.12 * patch + 0.08 * fine) * smoothstep(0.0, 0.12, lava)
    ground = mix(ground, [44, 40, 40], burnt * 0.92)
    snow = smoothstep(-0.25, 0.25, height - line + 0.22 * patch + 0.12 * fine) * (line > 0.3)
    cover = smoothstep(0.95, 1.45, pale * 1.5 + 0.30 * patch + 0.22 * fine + 0.35 * smoothstep(0.2, 0.9, height)) * smoothstep(0.02, 0.2, pale)
    snow = np.maximum(snow, cover)
    snow = snow * (1 - 0.8 * smoothstep(0.9, 1.5, slope)) * (1 - 0.5 * beach) * (1 - burnt) * smoothstep(0.0, 0.15, -water)
    if far:                                                                # woods stand dark in the snow
        snow = snow * (1 - 0.75 * cover_of * (height < line + 0.4))
    save(folder / "ground.png", mix(ground * shade, [232, 238, 246], snow))
    glow = smoothstep(0.89, 0.94, lava + 0.01 * fine) + smoothstep(0.985, 1.0, np.cos(patch * 5)) * smoothstep(0.3, 0.6, lava) * smoothstep(0.1, 0.5, stream)
    cracks = smoothstep(0.035, 0.0, np.abs(noise(N, 1 / 26, 61, 5, 0.62))) * smoothstep(0.7, 1.4, patch + 0.6 * noise(N, 1 / 8, 62, 3))
    glow = np.maximum(glow, cracks * smoothstep(0.6, 0.95, burnt_land) * (forest < 0) * (water < -0.1) * 0.8)
    save(folder / "lava.png", glow.clip(0, 1) * 255)

    # Water by depth, and foam where it meets the land.
    deep = smoothstep(0, 1, np.clip(land["sea"], 0, None) / 11 + 0.10 * patch)
    near = smoothstep(1.3, 0.0, land["sea"] + 0.25 * fine) * (land["sea"] > -0.5)
    foam = smoothstep(0.17, 0.05, np.abs(land["sea"] - 0.09 + 0.07 * fine)) * smoothstep(-0.6, 0.5, patch + fine) * 0.8
    if far:                                                                # surf here and there; shallows wide in bays, narrow on open coasts
        foam = foam * 0.55 * smoothstep(0.5, 1.4, patch + 0.6 * fine)
        near = smoothstep(2.6, 0.0, land["sea"] - 1.3 * patch + 0.3 * fine) * (land["sea"] > -0.5)
    inland = (land["sea"] < -0.05) & (water > -0.3)
    sea = mix(np.broadcast_to(np.float32([40, 92, 112]), height.shape + (3,)), [24, 60, 84], deep)
    sea = mix(sea, [74, 146, 142], near * 0.6)
    cold = smoothstep(0.30, 0.02, v) * np.ones_like(height)
    sea = mix(sea, [40, 66, 84], cold * 0.6)
    sea = mix(sea, [62, 70, 52], nd.gaussian_filter(swamp, 25) * near * 0.8)
    sea = mix(sea, [38, 82, 98], inland.astype(np.float32))
    # Pack ice along the snow of the north; lakes and rivers there are frozen.
    chill = resize(nd.gaussian_filter(nd.gaussian_filter(land["climate"][..., 0], 22), 10), N) * smoothstep(0.20, 0.08, v)
    ice = smoothstep(0.50, 0.60, noise(N, 1 / 45, 51, 3) * 0.32 * smoothstep(0.02, 0.12, chill) + 1.5 * chill) * (land["sea"] > 0) * smoothstep(0.012, 0.03, v + 0.012 * patch)
    ice = np.maximum(ice, inland * smoothstep(0.5, 0.8, pale))
    frozen = np.abs(noise(N, 1 / 30, 63, 5, 0.6))                          # white cracks and wind-blown snow on blue ice
    crack = np.maximum(smoothstep(0.05, 0.0, frozen), 0.7 * smoothstep(0.2, 1.2, patch))
    sea = mix(sea, mix(np.broadcast_to(np.float32([134, 176, 200]), sea.shape), [222, 232, 238], crack), ice)
    at = np.linspace(0, 1, N)
    open_sea = smoothstep(0.03, 0.0, np.minimum.reduce(np.broadcast_arrays(at[:, None], 1 - at[:, None], at, 1 - at)))
    sea, foam, ice = mix(sea, [24, 60, 84], open_sea), foam * (1 - open_sea), ice * (1 - open_sea)     # what lies beyond is this blue
    save(folder / "water.png", sea)
    save(folder / "foam.png", np.maximum(foam * ~inland * (1 - ice), 0.35 * ice) * 255)

    if far:
        return
    # Trees: thick in the woods of the map, fewer on open land, as its climate allows.
    rng = np.random.default_rng(5)
    def plant(count, chance):
        spots = rng.random((count, 2)) * (N - 2)
        rows, columns = spots.astype(int).T
        return spots[rng.random(count) < chance[rows, columns]]
    dry_land = (1 - burnt) * smoothstep(0.06, 0.16, -water) * smoothstep(1.1, 0.7, slope)
    woods = plant(1_600_000, smoothstep(0.0, 0.25, forest) * dry_land * 0.95)
    bunch = smoothstep(0.75, 1.5, patch + 0.5 * stream + 0.3 * fine + 0.9 * crowd)
    loose = plant(1_100_000, crowd * (forest < 0) * (1 - beach) * smoothstep(2.4, 1.2, height) * dry_land * (0.04 + 0.8 * bunch))
    spots = np.concatenate([woods, loose])
    rows, columns = spots.astype(int).T
    # The climate where a tree stands says which kinds it may be; high up only conifers.
    odds = np.array([[leaves.get(kind, 0) for kind in LEAVES] for *_, leaves in TABLE.values()], np.float32)
    local = np.stack(shares, -1)[rows // 4, columns // 4] + 1e-9
    odds = (local @ odds) / local.sum(1, keepdims=True)
    high = smoothstep(0.8, 1.6, height[rows, columns]) * (1 - burnt_land[rows, columns])
    odds *= (1 - high)[:, None]
    odds[:, LEAVES.index("conifer")] += high
    odds = np.cumsum(odds, 1)
    kind = np.minimum((rng.random(len(spots))[:, None] * odds[:, -1:] > odds).sum(1), len(LEAVES) - 1)
    size = rng.uniform(0.75, 1.25, len(spots)) * np.r_[np.full(len(woods), 1.0), np.full(len(loose), 0.72)]
    frost = np.maximum(snow, pale * 0.6)[rows, columns]
    at = np.stack([(spots[:, 1] + 0.5) / N * SIDE - SIDE / 2, SIDE / 2 - (spots[:, 0] + 0.5) / N * SIDE, height[rows, columns] - 0.01], -1)
    np.savez(folder / "trees.npz", at=at.astype(np.float32), kind=kind.astype(np.int32), size=size.astype(np.float32), frost=frost.astype(np.float32))
    print("trees", len(woods), "in woods,", len(loose), "loose")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), "--far" in sys.argv)
