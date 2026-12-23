#!/usr/bin/env python3
"""Generate the Dark Plains RTS test map data (T126 spike).

Writes, for a 505 x 505 vertex landscape at 1 m per quad (504 m square,
centred on the origin):
  heightmap.png        16-bit, 32768 = 0 cm, 0.78125 cm per step (Z scale 100)
  weight_Land.png      8-bit landscape layer weights (sum to 255 per vertex)
  weight_Shore.png
  weight_Mountain.png
  weight_Forest.png    fir canopy coverage (needle floor under the trees)
  scatter.json         water level, start points and instance transforms
Row 0 of each image is the landscape's min Y edge.

Layout: two bases (south and north) on flat clearings, a muddy road
between them, five lakes, low hills, fir groves across the plain and
dense dark forest at the edges; meshes are the Poly Haven scans
imported by ue/import_nature.py.
Deterministic for a given --seed.
"""
import argparse
import json
import math
import os

import numpy as np
from PIL import Image

N = 505                 # vertices per axis
STEP_M = 1.0            # metres per quad
HALF = (N - 1) * STEP_M / 2.0
Z_STEP_CM = 100.0 / 128.0
WATER_M = -1.0

BASES = {"south": (0.0, -170.0), "north": (0.0, 170.0)}
LAKES = [  # centre x, y (m), radius (m), depth (m)
    (120.0, -55.0, 55.0, 5.0),
    (-135.0, 95.0, 45.0, 4.5),
    (65.0, 120.0, 26.0, 3.0),
    (-150.0, -85.0, 30.0, 3.5),
    (175.0, 95.0, 22.0, 3.0),
]
HILLS = [  # centre x, y, radius, height (m)
    (-200.0, -190.0, 70.0, 14.0), (200.0, 200.0, 80.0, 16.0),
    (-210.0, 40.0, 55.0, 10.0), (210.0, -170.0, 50.0, 9.0),
    (-60.0, 10.0, 30.0, 4.0), (150.0, 40.0, 35.0, 6.0),
]


def value_noise(rng, shape, cells):
    grid = rng.random((cells + 3, cells + 3))
    ys = np.linspace(0, cells, shape[0])
    xs = np.linspace(0, cells, shape[1])
    x0 = np.floor(xs).astype(int); y0 = np.floor(ys).astype(int)
    tx = xs - x0; ty = ys - y0
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
    a = grid[np.ix_(y0, x0)]; b = grid[np.ix_(y0, x0 + 1)]
    c = grid[np.ix_(y0 + 1, x0)]; d = grid[np.ix_(y0 + 1, x0 + 1)]
    top = a + (b - a) * tx[None, :]
    bot = c + (d - c) * tx[None, :]
    return top + (bot - top) * ty[:, None]


def fbm(rng, shape, base_cells, octaves):
    out = np.zeros(shape); amp = 1.0; total = 0.0
    for o in range(octaves):
        out += amp * value_noise(rng, shape, base_cells * 2 ** o)
        total += amp; amp *= 0.5
    return out / total * 2.0 - 1.0  # about -1..1


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def build(seed):
    rng = np.random.default_rng(seed)
    coords = np.linspace(-HALF, HALF, N)
    X, Y = np.meshgrid(coords, coords)  # Y rows, X columns

    h = 1.2 + 1.6 * fbm(rng, (N, N), 3, 5)            # rolling plain
    for cx, cy, r, hh in HILLS:
        d = np.hypot(X - cx, Y - cy)
        h += hh * np.exp(-(d / r) ** 2)
    edge = np.maximum(np.abs(X), np.abs(Y))
    h += 6.0 * smoothstep(200.0, 252.0, edge)          # raised map rim

    for bx, by in BASES.values():                       # flat base clearings
        d = np.hypot(X - bx, Y - by)
        level = float(h[d < 60.0].mean())
        w = 1.0 - smoothstep(30.0, 70.0, d)
        h = h * (1 - w) + level * w

    shore = np.zeros((N, N))
    lake_mask = np.zeros((N, N), dtype=bool)
    wobble = fbm(rng, (N, N), 10, 3)
    for cx, cy, r, depth in LAKES:
        ang = np.arctan2(Y - cy, X - cx)
        ph = rng.uniform(0, 2 * np.pi, 3)
        lobes = (1.0 + 0.28 * np.sin(2 * ang + ph[0]) + 0.16 * np.sin(3 * ang + ph[1])
                 + 0.08 * np.sin(5 * ang + ph[2]) + 0.12 * wobble)
        d = np.hypot(X - cx, Y - cy) / (r * lobes)
        basin = 1.0 - smoothstep(0.55, 1.0, d)          # 1 in the middle
        target = WATER_M - depth * basin + 0.6 * (1 - basin)
        # Blend into the plain over a wide band: a hard cut leaves a step
        # that the slope test paints as a rock wall around the lake.
        k = 1.0 - smoothstep(0.85, 1.6, d)
        h = np.minimum(h, h * (1 - k) + target * k)
        lake_mask |= d < 0.92
        shore = np.maximum(shore, 1.0 - smoothstep(0.85, 1.35, d))

    gy, gx = np.gradient(h, STEP_M)
    slope = np.hypot(gx, gy)
    mountain = smoothstep(0.12, 0.30, slope) * (1 - shore)
    road = 1.0 - smoothstep(2.5, 6.0, road_distance(X, Y))
    mud = np.maximum(shore, 0.85 * road)
    shore_w = mud * (1 - mountain)
    land = np.clip(1.0 - mountain - shore_w, 0.0, 1.0)
    return X, Y, h, {"Land": land, "Shore": shore_w, "Mountain": mountain}, lake_mask, shore


def road_distance(X, Y):
    """Distance (m) to a winding road between the two bases."""
    ys = np.linspace(BASES["south"][1], BASES["north"][1], 200)
    xs = 28.0 * np.sin(ys / 55.0)
    pts = np.stack([xs, ys], axis=1)
    d = np.full(X.shape, 1e9)
    for px, py in pts[::2]:
        d = np.minimum(d, np.hypot(X - px, Y - py))
    return d


def scatter(rng, X, Y, h, lake_mask, shore):
    road = road_distance(X, Y)
    forest = fbm(rng, (N, N), 5, 4)
    edge = np.maximum(np.abs(X), np.abs(Y))
    groves = fbm(rng, (N, N), 9, 3)
    density = 1.3 * forest + 0.7 * groves + 0.9 * smoothstep(150.0, 240.0, edge)

    def sample(x, y):
        i = int(round((y + HALF) / STEP_M)); j = int(round((x + HALF) / STEP_M))
        i = min(max(i, 0), N - 1); j = min(max(j, 0), N - 1)
        return i, j

    def free(i, j, x, y, margin):
        if lake_mask[i, j] or shore[i, j] > 0.25 or h[i, j] < WATER_M + 0.4:
            return False
        if road[i, j] < 9.0:
            return False
        for bx, by in BASES.values():
            if math.hypot(x - bx, y - by) < margin:
                return False
        return True

    firs = ["fir_tree_01_a", "fir_tree_01_b", "fir_tree_01_c"]
    saplings = ["fir_sapling_medium_a", "fir_sapling_medium_b", "fir_sapling_medium_c"]
    rocks = [f"rock_moss_set_01_rock0{k}" for k in range(1, 7)]
    inst = {k: [] for k in firs + saplings + rocks + ["dead_tree_trunk_02", "tree_stump_01"]}
    spacing = 4.5
    for gy in np.arange(-HALF + 4, HALF - 4, spacing):
        for gx in np.arange(-HALF + 4, HALF - 4, spacing):
            x = gx + rng.uniform(-spacing / 2, spacing / 2)
            y = gy + rng.uniform(-spacing / 2, spacing / 2)
            i, j = sample(x, y)
            if not free(i, j, x, y, 62.0):
                continue
            dval = density[i, j]
            roll = rng.random()
            sink = 20.0
            if dval > 0.12 and roll < 0.84:      # scanned firs are 14-19 m tall
                kind = rng.choice(firs, p=[0.3, 0.35, 0.35]); scale = rng.uniform(0.5, 0.75)
            elif dval > 0.12 and roll < 0.9:     # dead wood on the forest floor
                kind = rng.choice(["dead_tree_trunk_02", "tree_stump_01"]); scale = rng.uniform(0.8, 1.2)
                sink = 10.0
            elif dval > -0.1 and roll < 0.3:     # young firs at the forest edge
                kind = rng.choice(saplings); scale = rng.uniform(0.5, 0.8)
            elif roll < 0.025:
                kind = rng.choice(rocks); scale = rng.uniform(0.5, 1.2); sink = 0.0
            elif roll < 0.03:
                kind = "tree_stump_01"; scale = rng.uniform(0.8, 1.2); sink = 10.0
            else:
                continue
            z_cm = h[i, j] * 100.0 - sink
            inst[str(kind)].append([round(x * 100, 1), round(y * 100, 1), round(z_cm, 1),
                                    round(float(rng.uniform(0, 360)), 1), round(float(scale), 3)])
    return inst


def canopy(inst):
    """0..1 coverage of fir canopies per vertex, for the Forest layer."""
    count = np.zeros((N, N))
    for kind, items in inst.items():
        if kind.startswith("fir_"):
            for x, y, *_ in items:
                i = int(round((y / 100 + HALF) / STEP_M)); j = int(round((x / 100 + HALF) / STEP_M))
                if 0 <= i < N and 0 <= j < N:
                    count[i, j] += 1
    for _ in range(3):  # three 5x5 box blurs ~ gaussian, about 4 m
        for axis in (0, 1):
            c = np.cumsum(np.pad(count, [(3, 2) if a == axis else (0, 0) for a in (0, 1)]), axis=axis)
            count = (np.take(c, range(5, N + 5), axis=axis) - np.take(c, range(0, N), axis=axis)) / 5.0
    return np.clip(count * 40.0, 0.0, 1.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    rng = np.random.default_rng(a.seed + 1)
    X, Y, h, weights, lake_mask, shore = build(a.seed)

    inst = scatter(rng, X, Y, h, lake_mask, shore)
    forest = canopy(inst) * weights["Land"]
    weights["Land"] = weights["Land"] - forest
    weights["Forest"] = forest

    hm = np.clip(np.round(32768 + h * 100.0 / Z_STEP_CM), 0, 65535).astype(np.uint16)
    Image.fromarray(hm).save(os.path.join(a.out_dir, "heightmap.png"))
    total = sum(weights.values())
    for name, w in weights.items():
        w8 = np.clip(np.round(w / np.maximum(total, 1e-6) * 255), 0, 255).astype(np.uint8)
        Image.fromarray(w8, mode="L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    data = {
        "size_m": (N - 1) * STEP_M, "vertices": N, "water_level_cm": WATER_M * 100,
        "bases_cm": {k: [v[0] * 100, v[1] * 100, 100.0] for k, v in BASES.items()},
        "lakes_m": LAKES, "instances": inst,
        "height_range_m": [float(h.min()), float(h.max())],
    }
    json.dump(data, open(os.path.join(a.out_dir, "scatter.json"), "w"))
    print(f"height {h.min():.1f}..{h.max():.1f} m; lake cells {int(lake_mask.sum())}; "
          + ", ".join(f"{k} {len(v)}" for k, v in inst.items()))


if __name__ == "__main__":
    main()
