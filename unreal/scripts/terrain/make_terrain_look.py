#!/usr/bin/env python3
"""Generate the terrain look study data (T146).

A 252 m square at 0.5 m per quad (505 x 505 vertices), centred on the
origin, laid out for the RTS home camera (yaw 135). Positions are in
screen metres (right, up) from the middle of the view:
  living meadow on the left, dead black ground on the right, small dirt
  trails between them and the castle, a trampled yard at the gate.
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
LAYERS = ("Grass", "Road", "Dead")

# trail points (right, up) in metres, and half width
TRAILS = [
    ([(1, 17), (0, 10), (-2, 4), (1, -3), (6, -10), (9, -20), (4, -34), (-6, -55), (-4, -120)], 1.7),
    ([(-2, 4), (-10, 2), (-20, -1), (-32, 3), (-48, 0), (-75, 8), (-122, 2)], 1.2),
    ([(-10, 2), (-15, 7), (-20, 9)], 0.8),
    ([(1, -3), (10, -3), (17, 1), (30, 2), (48, 10), (80, 8), (122, 20)], 1.3),
    ([(17, 1), (21, 7), (23, 10)], 0.8),
    ([(6, -10), (-6, -13), (-14, -11)], 0.7),
]
# dead ground: centre (right, up), radius
DEAD = [((27, -11), 17), ((46, -2), 20), ((60, -30), 34), ((-30, -26), 5), ((-11, -5), 2.2),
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
    dead *= 1 - road
    grass = np.clip(1 - road - dead, 0, 1)

    away = smoothstep(28, 90, np.hypot(R, U))
    h = 0.35 * big + 7.0 * away * (0.5 + 0.9 * big) + 0.10 * mid
    h += -0.16 * road + dead * (-0.12 + 0.22 * fine)
    return R, U, h, {"Grass": grass, "Road": road, "Dead": dead}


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
    for _ in range(5200):
        r, u = rng.uniform(-115, 115), rng.uniform(-115, 115)
        at = cell(r, u)
        if not at:
            continue
        _, _, i, j = at
        dist = math.hypot(r, u)
        live, dead, road = w["Grass"][i, j], w["Dead"][i, j], w["Road"][i, j]
        roll = rng.random()
        clear = abs(r) < 14 and -13 < u < 16          # where armies stand
        behind = u > 34 + 5 * math.sin(r / 9) or abs(r) > 52 or u < -48
        if behind and road < 0.1 and roll < 0.5 and dead < 0.4:
            put(str(rng.choice(["fir_tree_01_a", "fir_tree_01_b", "fir_tree_01_c"])), r, u, rng.uniform(0.45, 0.75), 20)
        elif behind and road < 0.1 and roll < 0.6:
            put(str(rng.choice(["fir_sapling_medium_a", "fir_sapling_medium_b"])), r, u, rng.uniform(0.6, 1.0), 10)
        elif clear or road > 0.35:
            continue
        elif dead > 0.6 and roll < 0.10:
            put(str(rng.choice(rocks)), r, u, rng.uniform(0.25, 0.9), 6)
        elif dead > 0.6 and roll < 0.22:
            put(str(rng.choice(["dry_branches_medium_01_a", "dry_branches_medium_01_b"])), r, u, rng.uniform(0.9, 1.8), -8)
        elif dead > 0.6 and roll < 0.26:
            put(str(rng.choice(["dead_tree_trunk_02", "tree_stump_01"])), r, u, rng.uniform(0.6, 1.1), 10)
        elif live > 0.6 and roll < 0.018:
            put(str(rng.choice(rocks)), r, u, rng.uniform(0.3, 0.9), 10)
        elif live > 0.6 and dist > 24 and roll < 0.024:
            put("fir_sapling_medium_a", r, u, rng.uniform(0.4, 0.7), 10)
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
    g, road, dead = (np.round(w[k] * 255).astype(int) for k in LAYERS)
    g = 255 - road - dead
    assert g.min() >= -1
    for name, v in zip(LAYERS, (g, road, dead)):
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    inst = scatter(np.random.default_rng(a.seed + 1), R, U, h, w)
    json.dump({"step_cm": STEP * 100, "vertices": N, "instances": inst}, open(os.path.join(a.out_dir, "scatter.json"), "w"))
    print(f"height {h.min():.1f}..{h.max():.1f} m; " + ", ".join(f"{k} {w[k].mean():.0%}" for k in LAYERS))
    print(", ".join(f"{k} {len(v)}" for k, v in inst.items()))


if __name__ == "__main__":
    main()
