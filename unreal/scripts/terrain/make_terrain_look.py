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
# closed woods besides the Forest zone and the rim of the map: centre, radius
WOODS = [((-37, 21), 10), ((-15, 40), 11), ((17, 42), 12), ((-38, -13), 8), ((-11, -30), 7), ((40, 20), 8),
         ((-82, 26), 15), ((82, 34), 14), ((84, -28), 14), ((-90, -28), 16), ((8, 78), 17), ((4, -86), 13),
         ((22, -62), 8), ((-20, -84), 11)]
# blossom beside the houses and the castle; more of it stands on the lake shore
CHERRIES = [(-14.5, 13), (15.5, 14), (-24.5, -3), (26.5, -8), (-14, 27), (16, 26)]
RIM = 102
# no wood here: the armies' field and the castle
OPEN_GROUND = [((0, 3), 23), ((1, 24), 20)]
# metres between trunks: closed woods let no unit through, open ones do
CLOSED, OPEN = 2.7, 6.5
LEAF, SPRUCE, SHRUBS = ("Leaf_A", "Leaf_B", "Leaf_C"), ("Spruce_A", "Spruce_B", "Spruce_C"), ("Shrub_A", "Shrub_B")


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

    # How deep in a wood: 1 and more is closed, 0 to 1 the open edge around it.
    wood = 1 + (np.hypot(R, U) - RIM) / 9 + 1.3 * big + 0.5 * mid
    for (r, u), rad in [ZONES["Forest"]] + WOODS:
        d = np.hypot(R - r, U - u) / rad + 0.55 * big + 0.28 * mid
        wood = np.maximum(wood, 1 + (0.95 - d) * rad / 7)
    clear = np.maximum.reduce([smoothstep(0.15, 0.6, w[k]) for k in ("Swamp", "Desert")] + [road] + [1 - smoothstep(rad - 7, rad, np.hypot(R - r, (U - u) * 1.1)) for (r, u), rad in OPEN_GROUND])
    wood = np.clip(wood, 0, 3) * (1 - clear) * (h > WATER + 0.25)
    w["Forest"] = np.maximum(w["Forest"], smoothstep(0.55, 1.0, wood) * (w["Snow"] < 0.4))

    # Each layer covers what comes before it, so the weights sum to one.
    w.update(Dead=dead, Road=road, Grass=np.ones((N, N)))
    for i, name in enumerate(LAYERS):
        for under in LAYERS[:i]:
            w[under] = w[under] * (1 - w[name])
    return R, U, h, w, wood, big


def guests(rng, cell, put, room, h, w, wood):
    """A few trees of the Quixel Megaplants (import_megaplants.py) between the
    others, by a dice of their own so the woods stay as they are. The pines keep
    off the dead ground and away from the houses."""
    for r, u in CHERRIES:
        put("Cherry_B", r, u, rng.uniform(0.8, 0.95), 8)
    left = {"Cherry": 14, "Pine": 26, "Beech": 160}
    (lake_r, lake_u), lake = ZONES["Lake"]
    for r, u in rng.uniform(-118, 118, (40000, 2)):
        at = cell(r, u)
        if not at or max(abs(at[0]), abs(at[1])) > HALF - 3:
            continue
        i, j = at[2], at[3]
        if w["Road"][i, j] > 0.1 or h[i, j] < WATER + 0.2 or w["Snow"][i, j] > 0.2 or any(
                math.hypot(r - a, u - b) < rad - 2 for (a, b), rad in OPEN_GROUND):
            continue
        deep, dry = wood[i, j], w["Desert"][i, j]
        if left["Cherry"] and math.hypot(r - lake_r, u - lake_u) < lake + 9 and w["Grass"][i, j] > 0.4 and deep < 0.5:
            if room(r, u, 6):
                put(str(rng.choice(("Cherry_B", "Cherry_C"))), r, u, rng.uniform(0.8, 1.0), 8)
                left["Cherry"] -= 1
        elif left["Pine"] and deep < 0.6 and w["Dead"][i, j] < 0.2 and math.hypot(r, u) > 38 and (0.1 < dry < 0.75 or rng.random() < 0.01):
            if room(r, u, 7):
                put(str(rng.choice(("Pine_C", "Pine_D"))), r, u, rng.uniform(0.75, 0.95), 8)
                left["Pine"] -= 1
        elif left["Beech"] and 0.45 < deep < 1 and room(r, u, 2):
            put(str(rng.choice(("Beech_A", "Beech_B"))), r, u, rng.uniform(0.9, 1.4), 8)
            left["Beech"] -= 1


def scatter(rng, R, U, h, w, wood, big):
    inst, blocked = {}, []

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
    young = ["fir_sapling_medium_a", "fir_sapling_medium_b"]
    twigs = ["dry_branches_medium_01_a", "dry_branches_medium_01_b"]
    dead_wood = ["dead_tree_trunk_02", "tree_stump_01"]
    # per ground: chance per try, meshes, scale range, sink in cm
    rules = {
        "Forest": [(0.10, dead_wood, (0.7, 1.1), 10),
                   (0.05, rocks, (0.4, 1.2), 10)],
        "Desert": [(0.035, ["namaqualand_boulder_03"], (0.25, 0.9), 15), (0.04, twigs, (0.9, 1.7), -8)],
        "Snow": [(0.07, young, (0.6, 1.0), 10), (0.05, rocks, (0.5, 1.6), 12)],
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
        for chance, meshes, (lo, hi), sink in rules.get(kind, []):
            if roll < chance:
                put(str(rng.choice(meshes)), r, u, rng.uniform(lo, hi), sink)
                break
            roll -= chance

    # Trees keep a distance of their own, or a wood would have knots and holes.
    grid = {}

    def room(r, u, gap):
        n = int(gap // CLOSED) + 1
        gi, gj = int(r // CLOSED), int(u // CLOSED)
        near = (t for i in range(gi - n, gi + n + 1) for j in range(gj - n, gj + n + 1) for t in grid.get((i, j), ()))
        if any((r - a) ** 2 + (u - b) ** 2 < gap * gap for a, b in near):
            return False
        grid.setdefault((gi, gj), []).append((r, u))
        return True

    for r, u in rng.uniform(-122, 122, (90000, 2)):
        at = cell(r, u)
        if not at or max(abs(at[0]), abs(at[1])) > HALF - 2:
            continue
        i, j = at[2], at[3]
        deep, snow = wood[i, j], w["Snow"][i, j] > 0.4
        if w["Road"][i, j] > 0.15 or h[i, j] < WATER + 0.1 or any(math.hypot(r - a, u - b) < rad - 4 for (a, b), rad in OPEN_GROUND):
            continue
        if deep >= 1:
            if not room(r, u, CLOSED * rng.uniform(0.85, 1.15)):
                continue
            # Kinds grow in groves; the wood rises from its edge inwards.
            spruce = snow or big[i, j] + 0.25 * rng.uniform(-1, 1) > 0.05
            size = rng.uniform(0.8, 1.05) * min(0.8 + 0.2 * deep, 1.1)
            put(str(rng.choice(SPRUCE if spruce else LEAF)), r, u, size * (0.38 if spruce else 0.62), 12)
            blocked.append([round(v * 100, 1) for v in world(r, u)] + [round(h[i, j] * 100, 1)])
        elif deep > 0.25:
            if deep > 0.7 and rng.random() < 0.5:
                if room(r, u, 1.8):
                    put(str(rng.choice(SHRUBS)), r, u, rng.uniform(0.5, 0.9), 5)
            elif room(r, u, OPEN * rng.uniform(0.7, 1.2)):
                spruce = snow or big[i, j] > 0.05
                put(str(rng.choice(SPRUCE if spruce else LEAF)), r, u, rng.uniform(0.75, 1.0) * (0.36 if spruce else 0.6), 12)
        elif (snow or w["Grass"][i, j] > 0.8) and rng.random() < (0.02 if snow else 0.006) and room(r, u, OPEN * 1.5):
            put(str(rng.choice(SPRUCE if snow else LEAF)), r, u, rng.uniform(0.8, 1.1) * (0.36 if snow else 0.62), 12)
    guests(np.random.default_rng(71), cell, put, room, h, w, wood)
    return inst, blocked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=5)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    R, U, h, w, wood, big = build(a.seed)
    Image.fromarray(np.clip(np.round(32768 + h * 100 / Z_STEP_CM), 0, 65535).astype(np.uint16)).save(
        os.path.join(a.out_dir, "heightmap.png"))
    w8 = {k: np.round(w[k] * 255).astype(int) for k in LAYERS[1:]}
    w8["Grass"] = 255 - sum(w8.values())
    assert w8["Grass"].min() >= -3  # rounding only
    for name, v in w8.items():
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    inst, blocked = scatter(np.random.default_rng(a.seed + 1), R, U, h, w, wood, big)
    json.dump({"step_cm": STEP * 100, "water_cm": WATER * 100, "layers": LAYERS, "zones": ZONES, "vertices": N, "instances": inst, "blocked": blocked}, open(os.path.join(a.out_dir, "scatter.json"), "w"))
    print(f"height {h.min():.1f}..{h.max():.1f} m; " + ", ".join(f"{k} {w[k].mean():.0%}" for k in LAYERS))
    print(", ".join(f"{k} {len(v)}" for k, v in inst.items()))


if __name__ == "__main__":
    main()
