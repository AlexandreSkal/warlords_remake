#!/usr/bin/env python3
"""Generate the terrain look study data (T146).

A 252 m square at 0.5 m per quad (505 x 505 vertices), centred on the
origin, laid out for the RTS home camera (yaw 135). Positions are in
screen metres (right, up) from the middle of the view:
  meadow around the castle, dead black ground on the right, and further
  out swamp, lake, desert, snow and forest, joined by small dirt trails.
Writes heightmap.png, weight_<layer>.png (Grass, Road, Dead; they sum to
255) and scatter.json. Row 0 is the landscape's min Y edge.

Usage: make_terrain_look.py <out_dir> [--seed 5]
"""
import argparse
import json
import math
import os

import numpy as np
from PIL import Image

from make_dark_plains import fbm, smoothstep

N, STEP = 505, 0.5
HALF = (N - 1) * STEP / 2
Z_STEP_CM = 100 / 128
HOME = math.radians(135)
LAYERS = ("Grass", "Forest", "Desert", "Snow", "Swamp", "Dead", "Road")
WATER = -0.6  # metres; one level for lake and swamp pools
# kind of ground: centre (right, up), radius
ZONES = {"Swamp": ((-64, -4), 25), "Lake": ((-46, -62), 25), "Desert": ((54, -66), 36),
         "Snow": ((56, 62), 33), "Forest": ((-52, 62), 32)}

# trail points (right, up) in metres, and half width
TRAILS = [
    ([(1, 17), (0, 10), (-2, 4), (1, -3), (6, -10), (9, -20), (4, -34), (-6, -55), (-4, -120)], 1.7),
    ([(-2, 4), (-10, 2), (-20, -1), (-32, 3), (-48, 2), (-75, 10), (-122, 2)], 1.2),
    ([(-10, 2), (-15, 7), (-20, 9)], 0.8),
    ([(1, -3), (10, -3), (17, 1), (30, 2), (48, 10), (80, 8), (122, 20)], 1.3),
    ([(17, 1), (21, 7), (23, 10)], 0.8),
    ([(6, -10), (-6, -13), (-14, -11)], 0.7),
    ([(4, -34), (20, -44), (38, -58), (56, -66), (80, -90)], 1.2),       # to the desert
    ([(30, 2), (38, 22), (44, 42), (56, 62), (62, 100)], 1.2),          # to the snow
    ([(-20, 9), (-32, 24), (-42, 44), (-52, 62), (-50, 105)], 1.2),     # to the forest
    ([(4, -34), (-10, -46), (-22, -56)], 1.0),                          # to the lake
]
# dead ground: centre (right, up), radius
DEAD = [((27, -11), 17), ((46, -2), 20), ((62, -22), 15), ((-30, -26), 5), ((-11, -5), 2.2),
        ((5, 4), 2.0), ((-25, 14), 4), ((12, -24), 5)]
YARD = ((1, 13), 7.0)


def screen(X, Y):
    """World metres -> (right, up) on the home camera's screen."""
    return -X * math.sin(HOME) + Y * math.cos(HOME), X * math.cos(HOME) + Y * math.sin(HOME)


def world(right, up):
    return up * math.cos(HOME) - right * math.sin(HOME), up * math.sin(HOME) + right * math.cos(HOME)


def curve(points, per=12):
    """Catmull-Rom through the points."""
    p = np.array([points[0]] + list(points) + [points[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, per, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                              + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])


def line_distance(R, U, pts):
    d = np.full(R.shape, 1e9)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        vx, vy = bx - ax, by - ay
        t = np.clip(((R - ax) * vx + (U - ay) * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(R - ax - t * vx, U - ay - t * vy))
    return d


def build(seed):
    rng = np.random.default_rng(seed)
    c = np.linspace(-HALF, HALF, N)
    X, Y = np.meshgrid(c, c)
    R, U = screen(X, Y)
    big, mid, fine = (fbm(rng, (N, N), k, 4) for k in (9, 34, 110))

    road = np.zeros((N, N))
    for pts, half in TRAILS:
        d = line_distance(R, U, curve(pts)) + 0.9 * mid + 0.7 * fine
        road = np.maximum(road, 1 - smoothstep(half * 0.6, half * 1.45, d))
    (yr, yu), yrad = YARD
    d = np.hypot(R - yr, (U - yu) * 1.3) + 5 * mid + 1.5 * fine
    road = np.maximum(road, 0.95 * (1 - smoothstep(yrad * 0.6, yrad * 1.1, d)))

    dead = np.zeros((N, N))
    for (r, u), rad in DEAD:
        d = np.hypot(R - r, U - u) + rad * (0.9 * big + 0.6 * mid) + 1.2 * fine
        dead = np.maximum(dead, 1 - smoothstep(rad * 0.7, rad * 1.1, d))
    # islands of dry grass survive inside the dead ground
    dead *= 1 - 0.8 * smoothstep(0.28, 0.5, mid + 0.4 * fine)

    def zone(name, wobble=0.35, soft=0.14):
        (r, u), rad = ZONES[name]
        d = np.hypot(R - r, U - u) / rad + wobble * big + 0.10 * mid
        return d, 1 - smoothstep(1 - soft, 1 + soft, d)

    away = smoothstep(28, 90, np.hypot(R, U))
    h = 0.35 * big + 2.6 * away * (0.5 + 0.9 * big) + 0.10 * mid
    h += dead * (-0.12 + 0.22 * fine)
    h = np.maximum(h, WATER + 0.3)                          # water only where it is meant to be
    w = {}
    for name, level in (("Swamp", WATER + 0.02 + 0.75 * mid + 0.2 * fine),
                        ("Desert", 0.9 + 1.0 * np.sin(R * 0.23 + 4 * big) * np.sin(U * 0.11 + 3 * mid) + 0.5 * big),
                        ("Snow", 1.6 + 2.2 * big + 0.25 * mid), ("Forest", 0.8 + 1.6 * big + 0.2 * mid)):
        d, w[name] = zone(name)
        k = 1 - smoothstep(0.75, 1.3, d)
        h = h * (1 - k) + level * k
    d, _ = zone("Lake", 0.45)
    k = 1 - smoothstep(0.8, 1.45, d)
    h = h * (1 - k) + (WATER + 0.35 - 3.4 * (1 - smoothstep(0.35, 1.02, d))) * k
    w["Swamp"] = np.maximum(w["Swamp"], 1 - smoothstep(1.0, 1.22, d + 0.12 * fine))   # muddy shore
    h = np.where(road > 0.2, np.maximum(h, WATER + 0.22), h) - 0.12 * road            # trails stay dry

    # Each layer covers what comes before it, so the weights sum to one.
    w.update(Dead=dead, Road=road, Grass=np.ones((N, N)))
    for i, name in enumerate(LAYERS):
        for under in LAYERS[:i]:
            w[under] = w[under] * (1 - w[name])
    return R, U, h, w


def scatter(rng, R, U, h, w):
    inst = {}

    def cell(r, u):
        x, y = world(r, u)
        i, j = int(round((y + HALF) / STEP)), int(round((x + HALF) / STEP))
        return (x, y, i, j) if 0 <= i < N and 0 <= j < N else None

    def put(name, r, u, scale, sink):
        at = cell(r, u)
        if at:
            x, y, i, j = at
            inst.setdefault(name, []).append([round(x * 100, 1), round(y * 100, 1), round(h[i, j] * 100 - sink, 1),
                                              round(rng.uniform(0, 360), 1), round(scale, 3)])

    rocks = [f"rock_moss_set_01_rock0{k}" for k in range(1, 7)]
    firs = ["fir_tree_01_a", "fir_tree_01_b", "fir_tree_01_c"]
    young = ["fir_sapling_medium_a", "fir_sapling_medium_b"]
    twigs = ["dry_branches_medium_01_a", "dry_branches_medium_01_b"]
    dead_wood = ["dead_tree_trunk_02", "tree_stump_01"]
    # per ground: chance per try, meshes, scale range, sink in cm
    rules = {
        "Forest": [(0.55, firs, (0.45, 0.75), 20), (0.12, young, (0.6, 1.0), 10), (0.05, dead_wood, (0.7, 1.1), 10),
                   (0.05, rocks, (0.4, 1.2), 10)],
        "Desert": [(0.035, ["namaqualand_boulder_03"], (0.25, 0.9), 15), (0.04, twigs, (0.9, 1.7), -8)],
        "Snow": [(0.13, firs, (0.4, 0.7), 20), (0.07, young, (0.6, 1.0), 10), (0.05, rocks, (0.5, 1.6), 12)],
        "Swamp": [(0.06, dead_wood, (0.7, 1.3), 25), (0.08, twigs, (1.0, 2.0), -2), (0.03, rocks, (0.3, 0.8), 10)],
        "Dead": [(0.10, rocks, (0.25, 0.9), 6), (0.12, twigs, (0.9, 1.8), -8), (0.04, dead_wood, (0.6, 1.1), 10)],
        "Grass": [(0.018, rocks, (0.3, 0.9), 10), (0.006, young, (0.4, 0.7), 10)],
    }
    for _ in range(5200):
        r, u = rng.uniform(-115, 115), rng.uniform(-115, 115)
        at = cell(r, u)
        if not at:
            continue
        _, _, i, j = at
        roll = rng.random()
        if (abs(r) < 14 and -13 < u < 16) or w["Road"][i, j] > 0.25 or h[i, j] < WATER - 0.35:
            continue  # armies, trails and deep water stay clear
        kind = next((k for k in rules if w[k][i, j] > 0.6), None)
        rim = math.hypot(r, u) > 104
        for chance, meshes, (lo, hi), sink in (rules["Forest"] if rim and kind == "Grass" else rules.get(kind, [])):
            if roll < chance:
                put(str(rng.choice(meshes)), r, u, rng.uniform(lo, hi), sink)
                break
            roll -= chance
    return inst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=5)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    R, U, h, w = build(a.seed)
    Image.fromarray(np.clip(np.round(32768 + h * 100 / Z_STEP_CM), 0, 65535).astype(np.uint16)).save(
        os.path.join(a.out_dir, "heightmap.png"))
    w8 = {k: np.round(w[k] * 255).astype(int) for k in LAYERS[1:]}
    w8["Grass"] = 255 - sum(w8.values())
    assert w8["Grass"].min() >= -3  # rounding only
    for name, v in w8.items():
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    inst = scatter(np.random.default_rng(a.seed + 1), R, U, h, w)
    json.dump({"step_cm": STEP * 100, "water_cm": WATER * 100, "layers": LAYERS, "zones": ZONES, "vertices": N, "instances": inst}, open(os.path.join(a.out_dir, "scatter.json"), "w"))
    print(f"height {h.min():.1f}..{h.max():.1f} m; " + ", ".join(f"{k} {w[k].mean():.0%}" for k in LAYERS))
    print(", ".join(f"{k} {len(v)}" for k, v in inst.items()))


if __name__ == "__main__":
    main()
