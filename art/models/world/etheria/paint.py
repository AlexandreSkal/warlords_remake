# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Colour the land of terrain.py and plant its trees: uv run paint.py <folder with terrain.npz>

Writes ground.png, water.png, foam.png, lava.png and trees.npz (kind 0 is round, 1 a conifer, 2 a palm).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from terrain import N, SIDE, noise, smoothstep


def mix(a, b, t):
    return a + (np.asarray(b, np.float32) - a) * t[..., None]


def save(path, colour):
    Image.fromarray(colour.clip(0, 255).astype(np.uint8)).save(path)


def main(folder):
    land = np.load(folder / "terrain.npz")
    height, forest = land["height"], land["forest"]
    water = np.maximum(np.maximum(land["sea"], land["lakes"]), land["rivers"])
    gy, gx = np.gradient(nd.gaussian_filter(height, 0.7), SIDE / N)
    slope = np.hypot(gx, gy)
    hollow = nd.gaussian_filter(height, 4) - height                       # above 0 in valleys, below on ridges
    stream = smoothstep(0.5, 3, np.log10(land["flow"] / (SIDE / N) ** 2 + 1))
    patch, fine, grain = noise(N, 1 / 14, 31, 6, 0.6), noise(N, 1 / 90, 32, 5, 0.7), noise(N, 1 / 500, 33, 2)
    desert, gold, frost, ash, jungle, swamp = np.moveaxis(land["biome"], -1, 0)
    desert = smoothstep(0.25, 0.75, desert + 0.10 * patch * (desert > 0.05))
    pale = smoothstep(0.36, 0.72, frost + (0.16 * patch + 0.10 * fine) * (frost > 0.05))
    # Rows of the old map: 0 is its north, 1 its south, the new lands go on beyond both.
    v = np.linspace(-640 / 1536, 2432 / 1536, N)[:, None]
    rocky = smoothstep(0.42, 0.95, slope + 0.12 * fine)
    beach = smoothstep(0.32, 0.10, -land["sea"] + 0.06 * fine) * smoothstep(0.16, 0.06, height)
    shade = (1 - 0.9 * np.clip(hollow, -0.12, 0.15))[..., None] * (1 + 0.05 * fine + 0.05 * grain)[..., None]

    def flat(*colour):
        return np.broadcast_to(np.float32(colour), height.shape + (3,))

    def rock(warm):
        layers = np.sin(height * 26 + patch * 2.5) * 0.08 + 0.10 * fine
        return (np.array([118, 112, 104]) * (1 - warm[..., None]) + np.array([150, 104, 74]) * warm[..., None]) * (1 + layers[..., None])

    grass = mix(flat(88, 104, 50), [124, 124, 66], smoothstep(-0.3, 1.1, patch))
    grass = mix(grass, [62, 86, 40], np.clip(stream * 0.6 + smoothstep(0.5, -0.9, patch) * 0.4, 0, 1))
    sand = mix(flat(196, 160, 108), [172, 126, 82], smoothstep(-0.8, 1.6, patch) * 0.8)
    sand = mix(sand, [210, 182, 130], smoothstep(0.4, 1.6, fine) * 0.5)
    steppe = mix(flat(168, 146, 78), [134, 126, 62], smoothstep(-0.6, 0.9, patch + 0.6 * stream))
    wet = mix(flat(50, 74, 34), [92, 104, 46], smoothstep(-0.4, 1.0, patch))
    mire = mix(flat(74, 80, 48), [52, 58, 40], smoothstep(-0.2, 0.7, patch + 0.7 * fine))
    ground = grass
    for climate, colour in ((gold, steppe), (jungle, wet), (swamp, mire), (desert, sand)):
        t = np.clip(climate, 0, 1)[..., None]
        ground = ground * (1 - t) + colour * t
    ground = mix(ground, [92, 86, 78], np.clip(ash, 0, 1) * 0.85)
    ground = mix(ground, [58, 70, 36], smoothstep(-0.05, 0.12, forest))
    ground = mix(ground, [104, 100, 72], smoothstep(0.7, 1.5, height + 0.25 * patch) * (1 - desert) * (1 - 0.7 * jungle.clip(0, 1)) * 0.7)
    ground = ground * (1 - rocky[..., None]) + rock(np.clip(desert + 0.25 * gold, 0, 1)) * rocky[..., None]
    ground = mix(ground, [204, 184, 140], beach * (1 - pale) * (1 - 0.7 * swamp.clip(0, 1)))
    ground = mix(ground, [118, 114, 106], smoothstep(0.6, 0.95, frost) * 0.9)              # bare stone, not grass, under the ice
    lava = land["lava"]
    burnt = smoothstep(0.02, 0.5, lava + 0.12 * patch + 0.08 * fine) * smoothstep(0.0, 0.12, lava)
    ground = mix(ground, [44, 40, 40], burnt * 0.92)
    # Snow lies low in the frozen north and only on the summits in the south; not on the steepest rock.
    line = 0.35 + 3.2 * smoothstep(0.02, 0.42, v) + 1.2 * smoothstep(0.45, 0.9, v) + 0.9 * desert + 2 * jungle.clip(0, 1)
    snow = smoothstep(-0.25, 0.25, height - line + 0.22 * patch + 0.12 * fine)
    snow = np.maximum(snow, pale * smoothstep(-1.5, 0.3, patch + 0.6 * fine + 1.4 * pale))
    snow = snow * (1 - 0.8 * smoothstep(0.9, 1.5, slope)) * (1 - 0.5 * beach) * (1 - burnt) * smoothstep(0.0, 0.15, -water)
    save(folder / "ground.png", mix(ground * shade, [232, 238, 246], snow))
    glow = smoothstep(0.89, 0.94, lava + 0.01 * fine) + smoothstep(0.985, 1.0, np.cos(patch * 5)) * smoothstep(0.3, 0.6, lava) * smoothstep(0.1, 0.5, stream)
    save(folder / "lava.png", glow.clip(0, 1) * 255)

    # Water by depth, and foam where it meets the land.
    deep = smoothstep(0, 1, np.clip(land["sea"], 0, None) / 11 + 0.10 * patch)
    near = smoothstep(1.3, 0.0, land["sea"] + 0.25 * fine) * (land["sea"] > -0.5)
    foam = smoothstep(0.17, 0.05, np.abs(land["sea"] - 0.09 + 0.07 * fine)) * smoothstep(-0.6, 0.5, patch + fine) * 0.8
    inland = (land["sea"] < -0.05) & (water > -0.3)
    sea = mix(flat(40, 92, 112), [24, 60, 84], deep)
    sea = mix(sea, [74, 146, 142], near * 0.6)
    cold = smoothstep(0.02, -0.16, v) * np.ones_like(height)
    sea = mix(sea, [40, 66, 84], cold * 0.6)
    sea = mix(sea, [62, 70, 52], nd.gaussian_filter(swamp, 25) * near * 0.8)
    sea = mix(sea, [38, 82, 98], inland.astype(np.float32))
    # Pack ice in the far north; lakes there are frozen.
    ice = smoothstep(0.62, 0.72, 0.5 + (noise(N, 1 / 45, 51, 3) * 0.35 - 0.1 + 0.9 * smoothstep(-0.10, -0.24, v) * smoothstep(7, 0.5, land["sea"])) * smoothstep(-0.08, -0.14, v))
    ice = np.maximum(ice * (land["sea"] > 0), inland * smoothstep(0.5, 0.8, pale))
    sea = mix(sea, [214, 226, 234], ice)
    at = np.linspace(0, 1, N)
    open_sea = smoothstep(0.03, 0.0, np.minimum.reduce(np.broadcast_arrays(at[:, None], 1 - at[:, None], at, 1 - at)))
    sea, foam, ice = mix(sea, [24, 60, 84], open_sea), foam * (1 - open_sea), ice * (1 - open_sea)     # what lies beyond is this blue
    save(folder / "water.png", sea)
    save(folder / "foam.png", np.maximum(foam * ~inland, ice) * 255)

    # Trees: thick in the woods of the map, few on green land. kind 0 is round, 1 a conifer.
    rng = np.random.default_rng(5)
    def plant(count, chance):
        spots = rng.random((count, 2)) * (N - 2)
        rows, columns = spots.astype(int).T
        return spots[rng.random(count) < chance[rows, columns]]
    dry_land = (1 - burnt) * smoothstep(0.06, 0.16, -water) * smoothstep(1.1, 0.7, slope)
    woods = plant(1_600_000, smoothstep(0.0, 0.25, forest) * dry_land * 0.95)
    green = (1 - desert) * (1 - ash.clip(0, 1) * 0.8) * (1 - gold.clip(0, 1) * 0.6) * (1 - 0.85 * pale) * (1 - burnt) * (1 - beach) * smoothstep(2.4, 1.2, height) * dry_land
    loose = plant(900_000, green * (forest < 0) * (0.02 + 0.55 * smoothstep(0.75, 1.5, patch + 0.5 * stream + 0.3 * fine + 0.9 * jungle + 0.35 * swamp)))
    spots = np.concatenate([woods, loose])
    rows, columns = spots.astype(int).T
    north = smoothstep(0.36, 0.26, np.linspace(v[0, 0], v[-1, 0], N)[rows])
    kind = (rng.random(len(spots)) < np.clip(0.12 + 0.88 * north + 0.5 * smoothstep(0.6, 1.4, height[rows, columns]), 0, 1)).astype(np.int32)
    kind[(jungle[rows, columns] > 0.3) & (rng.random(len(spots)) < 0.35)] = 2
    size = rng.uniform(0.75, 1.25, len(spots)) * np.r_[np.full(len(woods), 1.0), np.full(len(loose), 0.72)]
    frost = np.maximum(snow, pale * 0.6)[rows, columns]
    at = np.stack([(spots[:, 1] + 0.5) / N * SIDE - SIDE / 2, SIDE / 2 - (spots[:, 0] + 0.5) / N * SIDE, height[rows, columns] - 0.01], -1)
    np.savez(folder / "trees.npz", at=at.astype(np.float32), kind=kind.astype(np.int32), size=size.astype(np.float32), frost=frost.astype(np.float32))
    print("trees", len(woods), "in woods,", len(loose), "loose")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
