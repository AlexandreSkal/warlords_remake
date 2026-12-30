#!/usr/bin/env python3
"""Lay out L_Terrains (T663): every ground the game will have, on one map.

A 378 m square (757 vertices at 0.5 m), in the screen metres (right, up) of
the home camera as L_TerrainLook. Normal forest in the middle and seven lands
around it: grass (side 1), snow, the golden forest of the High Elves, desert
(side 2), burning ground, swamp and the dead forest of the Dark Elves. Starts,
ways and mines mirror each other left and right; the lands do not.

Writes heightmap.png, weight_<layer>.png, zones.png (red desert, green snow,
blue burning up to a half and lava above it, for the shader), cracks.png (the
broken crust, tiles) and scatter.json.
Usage: make_terrains.py <out_dir> [--seed 7] [--preview file.png]
"""
import argparse
import json
import math
import os

import numpy as np
from PIL import Image

from make_dark_plains import fbm, smoothstep
from make_terrain_look import Z_STEP_CM, curve, line_distance, screen, world

N, STEP = 757, 0.5
HALF = (N - 1) * STEP / 2
LAYERS = ("Grass", "Forest", "Golden", "Gloom", "Desert", "Swamp", "Snow", "Burning", "Rock", "Road")
WATER = -0.6
LAVA = 0.35  # metres; the burning land lies higher, so that no swamp water shows in it
# land: middle (right, up)
LANDS = {"Forest": (0, 0), "Grass": (-102, 24), "Snow": (-46, 98), "Golden": (46, 98), "Desert": (102, 24),
         "Burning": (82, -72), "Swamp": (0, -106), "Gloom": (-82, -72)}
START, FIELD, YARD = (90, 20), 32, 8.0  # side 2; level, open ground and the trodden part of it
# Ways from side 2 to side 1, by their right half; half width
WAYS = [([START, (68, 13), (47, 8), (25, 3), (0, -8)], 2.5),
        ([START, (86, 46), (69, 70), (47, 86), (22, 93), (0, 90)], 2.3),
        ([START, (93, -8), (86, -38), (70, -64), (46, -80), (22, -92), (0, -94)], 2.3)]
SPOKES = [([(0, -8), (10, 14), (4, 40), (-5, 64), (0, 90)], 2.0), ([(0, -8), (-9, -30), (5, -62), (0, -94)], 2.0)]
# kind, level, place of side 2's mine; side 1 has its twin. The first four are within a hero's reach (20 m) of the start.
MINES = [("GOLD", 3, (108, 31)), ("METAL", 3, (108, 9)), ("STONE", 3, (94, 39)), ("CRYSTAL", 3, (95, 1)),
         ("STONE", 1, (48, 18)), ("METAL", 2, (54, 74)), ("GOLD", 2, (60, -62)), ("CRYSTAL", 3, (32, 104)), ("STONE", 2, (24, -104))]
MIDDLE_MINE = ("GOLD", 3, (0, 2))
OPEN_MINE = 8
# lava: middle, radius
POOLS = [((98, -84), 9), ((66, -92), 8), ((106, -52), 7), ((62, -44), 5), ((116, -72), 6), ((84, -112), 9)]
RIM = 146
# How closed each land grows: 1 lets nobody through.
GROWTH = {"Forest": 0.95, "Golden": 0.80, "Gloom": 0.95, "Snow": 0.50, "Grass": 0.0, "Swamp": 0.15, "Desert": -2.0, "Burning": 0.15}
SEE = 180  # nothing stands farther out


def mirror(p):
    return -p[0], p[1]


def starts():
    return [mirror(START), START]


def all_mines():
    return MINES + [(kind, level, mirror(p)) for kind, level, p in MINES] + [MIDDLE_MINE]


def ways():
    return [(points + [mirror(p) for p in points[-2::-1]], half) for points, half in WAYS] + SPOKES


def lands(R, U, big, mid):
    """How much each land has of a place; they sum to one."""
    r, u = R + 13 * big + 9 * mid, U + 13 * np.roll(big, 211, 0) - 9 * mid
    d = np.stack([np.hypot(r - a, u - b) for a, b in LANDS.values()])
    share = np.exp(-(d - d.min(0)) / 2.2)
    return dict(zip(LANDS, share / share.sum(0)))


def build(seed):
    rng = np.random.default_rng(seed)
    c = np.linspace(-HALF, HALF, N)
    X, Y = np.meshgrid(c, c)
    R, U = screen(X, Y)
    big, mid, fine = (fbm(rng, (N, N), k, 4) for k in (13, 50, 165))
    land = lands(R, U, big, mid)

    mines = [p for _, _, p in all_mines()]
    way = np.minimum.reduce([line_distance(R, U, curve(points)) - half for points, half in ways()])
    base = np.minimum.reduce([np.hypot(R - r, U - u) for r, u in starts()])
    mine = np.minimum.reduce([np.hypot(R - r, U - u) for r, u in mines])
    road = 1 - smoothstep(-0.9, 1.1, way + 1.1 * mid + 0.7 * fine)
    road = np.maximum(road, 1 - smoothstep(YARD * 0.62, YARD * 1.05, base + 4 * mid + 1.5 * fine))
    road = np.maximum(road, 1 - smoothstep(3, 6, mine + 2.5 * mid + fine))

    lava = np.zeros((N, N))
    for (r, u), rad in POOLS:
        d = np.hypot(R - r, (U - u) * 1.15) / rad + 0.55 * big + 0.42 * mid + 0.08 * fine
        lava = np.maximum(lava, 1 - smoothstep(0.80, 1.05, d))
    lava *= smoothstep(4, 8, way) * smoothstep(OPEN_MINE, OPEN_MINE + 4, mine) * smoothstep(0.7, 0.95, land["Burning"])

    dune = 0.7 * np.sin(R * 0.17 + 4 * big) * np.sin(U * 0.09 + 3 * mid)
    height = {"Forest": 0.45 + 0.5 * big, "Grass": 0.4 + 0.3 * big, "Golden": 0.7 + 0.7 * big, "Gloom": 0.35 + 0.6 * big + 0.25 * mid,
              "Snow": 1.5 + 1.2 * big + 0.3 * mid, "Desert": 0.8 + dune + 0.4 * big, "Swamp": WATER + 0.06 + 0.75 * mid + 0.2 * fine,
              "Burning": 1.45 + 0.7 * big + 0.35 * mid + 0.10 * fine}
    h = sum(land[k] * v for k, v in height.items())
    h += smoothstep(RIM - 12, RIM + 25, np.hypot(R, U)) * (1.2 + 1.5 * big) * (1 - land["Swamp"])
    level = np.maximum(1 - smoothstep(FIELD - 6, FIELD + 8, base), 1 - smoothstep(5, 9, mine))
    h = h * (1 - level) + sum(land[k] * v for k, v in dict(Forest=0.45, Grass=0.4, Golden=0.7, Gloom=0.35, Snow=1.5, Desert=0.8, Swamp=0.1, Burning=1.45).items()) * level
    dry = 1 - smoothstep(0.02, 0.3, land["Swamp"])
    h = np.where(dry > 0, np.maximum(h, (WATER + 0.3) * dry + h * (1 - dry)), h)
    h = np.where(road > 0.2, np.maximum(h, WATER + 0.25), h) - 0.10 * road * (1 - level)
    h = h * (1 - lava) + (LAVA - 0.25) * lava

    # How deep in a wood: 1 and more is closed, 0 to 1 the open edge around it.
    wood = sum(land[k] * v for k, v in GROWTH.items()) + 1.0 * big + 1.5 * mid
    wood = np.maximum(wood, (1.1 + (np.hypot(R, U) - RIM) / 9 + 1.0 * big + 0.5 * mid) * (land["Desert"] + land["Burning"] < 0.5))
    clear = np.maximum.reduce([1 - smoothstep(1.5, 5.5, way), 1 - smoothstep(FIELD - 3, FIELD + 4, base), 1 - smoothstep(OPEN_MINE - 2, OPEN_MINE + 1, mine)])
    wood = np.clip(wood, 0, 3) * (1 - clear) * (h > WATER + 0.2)

    steep = np.hypot(*np.gradient(h, STEP))
    w = dict(land)
    w["Forest"] = np.maximum(land["Forest"] * smoothstep(0.35, 0.9, wood), land["Grass"] * smoothstep(0.55, 1.0, wood))
    w["Rock"] = smoothstep(0.75, 1.2, steep) * (1 - land["Burning"]) * (1 - land["Swamp"])
    w["Road"] = road * (1 - lava)
    w["Grass"] = np.zeros((N, N))
    for top in ("Rock", "Road"):
        for under in LAYERS[:LAYERS.index(top)]:
            w[under] = w[under] * (1 - w[top])
    w["Grass"] = 1 - sum(w[k] for k in LAYERS[1:])
    return dict(R=R, U=U, h=h, w=w, land=land, lava=lava, wood=wood, big=big, mid=mid, way=way, base=base, mine=mine)


def scatter(rng, m):
    h, w, land, lava, wood = m["h"], m["w"], m["land"], m["lava"], m["wood"]
    names = list(LANDS)
    main = np.stack([land[k] for k in names]).argmax(0)
    inst, air, blocked, grid = {}, {}, [], {}

    def cell(r, u):
        x, y = world(r, u)
        i, j = int(round((y + HALF) / STEP)), int(round((x + HALF) / STEP))
        return (x, y, i, j) if 4 <= i < N - 4 and 4 <= j < N - 4 else None

    def room(r, u, gap):
        n = int(gap // 3) + 1
        gi, gj = int(r // 3), int(u // 3)
        if any((r - a) ** 2 + (u - b) ** 2 < gap * gap for i in range(gi - n, gi + n + 1) for j in range(gj - n, gj + n + 1) for a, b in grid.get((i, j), ())):
            return False
        grid.setdefault((gi, gj), []).append((r, u))
        return True

    def put(kind, r, u, scale, sink=0.08, post=0.0, tilt=0):
        """kind: mesh, or mesh:look. post: radius in metres units cannot enter."""
        x, y, i, j = cell(r, u)
        if post and (m["base"][i, j] < FIELD - 2 or m["mine"][i, j] < OPEN_MINE - 1 or m["way"][i, j] < 0.5 + post):
            return
        z = h[i - 1:i + 2, j - 1:j + 2].min() if post else h[i, j]
        a, b = (round(float(v), 1) for v in rng.uniform(-tilt, tilt, 2)) if tilt else (0, 0)
        inst.setdefault(kind, []).append([round(x * 100, 1), round(y * 100, 1), round((z - sink) * 100, 1), round(rng.uniform(0, 360), 1), round(scale, 3), a, b])
        if post:
            blocked.append([round(x * 100, 1), round(y * 100, 1), round(h[i, j] * 100, 1), post])

    def pick(table):
        kinds, odds = zip(*table)
        return str(rng.choice(kinds, p=np.array(odds) / sum(odds)))

    def breath(kind, r, u, size, up=0.0):
        """A card of fire, smoke, mist or sparks (terrains_air.ush); size in metres."""
        x, y, i, j = cell(r, u)
        air.setdefault(kind, []).append([round(x * 100, 1), round(y * 100, 1), round((max(h[i, j], LAVA if lava[i, j] > 0.5 else -9) + up) * 100, 1), round(size, 2)])

    small = [f"rock_moss_set_02_rock{k}" for k in ("07", "08", "09", "10", "11", "12", "13")] + [f"rock_moss_set_01_rock0{k}" for k in range(1, 7)]
    round_ = ["namaqualand_boulder_04", "namaqualand_boulder_05", "namaqualand_boulder_03"]
    crags = [("rock_face_01", 3), ("rock_face_02", 3), ("namaqualand_cliff_01", 2)]
    leaf, spruce = ("Leaf_A", "Leaf_B", "Leaf_C"), ("Spruce_A", "Spruce_B", "Spruce_C")
    stone = {"Snow": "snow", "Desert": "sun", "Burning": "burnt", "Gloom": "burnt"}
    dead = [("Dead_A", 3), ("Dead_B", 3), ("Dead_C", 2), ("Dead_D", 1.5)]

    # Crags close the rim of the lands without a wood, and stand here and there in the others.
    for r, u in rng.uniform(-SEE, SEE, (26000, 2)):
        at = cell(r, u)
        far = math.hypot(r, u)
        if not at or far > SEE:
            continue
        i, j = at[2:]
        name = names[main[i, j]]
        bare = name in ("Desert", "Burning")
        chance = (0.5 if far > RIM + 4 else 0.010) if bare else 0.0022 if name in ("Snow", "Gloom") else 0
        if rng.random() < chance and lava[i, j] < 0.02 and m["way"][i, j] > 6 and m["base"][i, j] > FIELD + 2 and m["mine"][i, j] > 12 and room(r, u, 5 if far > RIM + 4 else 9):
            put(pick(crags) + ":" + stone[name], r, u, rng.uniform(0.5, 0.9) * (1.25 if far > RIM + 4 else 0.8), 0.8, 2.4, 12)
            for _ in range(5):
                a, d = rng.uniform(0, math.tau), rng.uniform(2.6, 5)
                if cell(r + d * math.cos(a), u + d * math.sin(a)) and room(r + d * math.cos(a), u + d * math.sin(a), 1.2):
                    put(str(rng.choice(round_ if name == "Desert" else small)) + ":" + stone[name], r + d * math.cos(a), u + d * math.sin(a), rng.uniform(0.5, 1.3), 0.15, 0, 15)

    for r, u in rng.uniform(-SEE, SEE, (330000, 2)):
        at = cell(r, u)
        if not at or math.hypot(r, u) > SEE:
            continue
        i, j = at[2:]
        if w["Road"][i, j] > 0.12 or m["mine"][i, j] < 4 or m["base"][i, j] < 14 or lava[i, j] > 0.02:
            continue
        name, deep, roll = names[main[i, j]], wood[i, j], rng.random()
        field = m["base"][i, j] < FIELD - 2
        rocks = small if name != "Desert" else round_
        if name in ("Forest", "Grass"):
            grove = m["big"][i, j] + 0.25 * rng.uniform(-1, 1) > 0.05
            kind, size = (str(rng.choice(spruce)), 0.38) if grove else (str(rng.choice(leaf)), 0.62)
            if deep >= 1 and room(r, u, 2.7 * rng.uniform(0.85, 1.15)):
                put(kind, r, u, size * rng.uniform(0.8, 1.05) * min(0.8 + 0.2 * deep, 1.1), 0.12, 1.7)
            elif 0.25 < deep < 1:
                if roll < 0.10 and room(r, u, 1.8):
                    put(str(rng.choice(("Shrub_A", "Shrub_B"))), r, u, rng.uniform(0.5, 0.9), 0.05)
                elif roll < 0.22 and room(r, u, 1.1):
                    put("Fern:north", r, u, rng.uniform(0.8, 1.5), 0.02)
                elif roll < 0.30 and room(r, u, 6 * rng.uniform(0.7, 1.2)):
                    put(kind, r, u, size * rng.uniform(0.75, 1.0), 0.12, 0.6)
            elif not field and roll < 0.0015 and room(r, u, 9):
                put(str(rng.choice(leaf)), r, u, 0.62 * rng.uniform(0.8, 1.1), 0.12, 0.6)
            elif not field and 0.01 < roll < 0.016 and room(r, u, 3):
                put(str(rng.choice(rocks)) + ":dark", r, u, rng.uniform(0.3, 0.9), 0.1, 0, 15)
        elif name == "Golden":
            # Yellow crowns between the green ones, in loose groves (owner, 2026-12-30).
            gold = rng.random() < 0.60 + 0.5 * m["mid"][i, j]
            kind = str(rng.choice(leaf)) + (":gold" if gold else "")
            if deep >= 1 and room(r, u, 3.1 * rng.uniform(0.85, 1.2)):
                put(kind, r, u, 0.64 * rng.uniform(0.8, 1.1), 0.12, 1.9)
            elif 0.15 < deep < 1:
                if roll < 0.08 and room(r, u, 6 * rng.uniform(0.7, 1.2)):
                    put(kind, r, u, 0.62 * rng.uniform(0.75, 1.05), 0.12, 0.6)
                elif roll < 0.13 and room(r, u, 1.8):
                    put(pick([("Beech_A:gold", 3), ("Beech_B:gold", 3), ("Shrub_B", 2)]), r, u, rng.uniform(0.7, 1.3), 0.06)
                elif roll < 0.18 and room(r, u, 1.1):
                    put("Fern:south", r, u, rng.uniform(0.7, 1.2), 0.02)
            elif roll < 0.004 and room(r, u, 3):
                put(str(rng.choice(rocks)) + ":dark", r, u, rng.uniform(0.3, 0.8), 0.1, 0, 15)
        elif name == "Gloom":
            if deep >= 1 and room(r, u, 3.0 * rng.uniform(0.85, 1.25)):
                put(pick(dead) + ":grey", r, u, rng.uniform(0.85, 1.2), 0.15, 1.8, 4)
            elif deep > 0.1 and roll < 0.05 and room(r, u, 5 * rng.uniform(0.7, 1.2)):
                put(pick(dead) + ":grey", r, u, rng.uniform(0.75, 1.1), 0.15, 0.6, 6)
            elif 0.05 < roll < 0.075 and room(r, u, 1.6):
                put(pick([("Dead_E:grey", 5), ("dead_tree_trunk_02:burnt", 1.2), ("tree_stump_01:burnt", 1.2)]), r, u, rng.uniform(0.7, 1.2), 0.1, 0, 8)
            elif 0.08 < roll < 0.088 and room(r, u, 2.4):
                put(str(rng.choice(rocks)) + ":burnt", r, u, rng.uniform(0.4, 1.2), 0.1, 0, 15)
        elif name == "Snow":
            if deep >= 1 and room(r, u, 2.9 * rng.uniform(0.82, 1.2)):
                put(pick([("Fir_A", 4), ("Fir_B", 4), ("Fir_D", 3)]) + ":snow", r, u, rng.uniform(0.8, 1.12), 0.1, 1.6)
            elif deep > 0.15 and roll < 0.10 and room(r, u, 2.2):
                put(pick([("Fir_E", 3), ("Bush_A", 1), ("Fir_D", 1)]) + ":snow", r, u, rng.uniform(0.6, 1.2), 0.05)
            elif 0.10 < roll < 0.108 and room(r, u, 2.2):
                put(str(rng.choice(rocks)) + ":snow", r, u, rng.uniform(0.4, 1.4), 0.12, 0, 15)
        elif name == "Desert":
            if roll < 0.0012 and not field and room(r, u, 9):
                put(pick([("Quiver_A:sun", 1), ("Quiver_B:sun", 1)]), r, u, rng.uniform(0.7, 1.15), 0.1, 0.5)
            elif 0.002 < roll < 0.007 and not field and room(r, u, 3.2):
                put(pick([("Thorn_C:dry", 3), ("Agave:sun", 2), ("Heath_B:dry", 3), ("Heath_A:rust", 1)]), r, u, rng.uniform(0.6, 1.1), 0.03)
            elif 0.008 < roll < 0.012 and room(r, u, 3.5):
                put(str(rng.choice(rocks)) + ":sun", r, u, rng.uniform(0.25, 0.9), 0.25, 0, 15)
        elif name == "Swamp":
            wet = h[i, j] < WATER + 0.02
            if not wet and deep > 0.35 and roll < 0.12 and room(r, u, 3.8 * rng.uniform(0.8, 1.4)):
                put(pick([("Thorn_A:mire", 3), ("Thorn_B:mire", 2), ("Dead_C:grey", 1.6), ("Dead_B:grey", 1)]), r, u, rng.uniform(0.8, 1.25), 0.12, 1.2 if deep >= 1 else 0.6, 5)
            elif not wet and 0.12 < roll < 0.15 and room(r, u, 1.7):
                put(pick([("Fern:north", 4), ("Bush_B:mire", 2), ("Thorn_C:mire", 2)]), r, u, rng.uniform(0.7, 1.3), 0.04)
            elif 0.15 < roll < 0.157 and room(r, u, 3):
                put(pick([("dead_tree_trunk_02:dark", 3), ("tree_stump_01:dark", 2), ("Dead_E:grey", 3)]), r, u, rng.uniform(0.8, 1.3), 0.2, 0, 8)
        elif name == "Burning":
            hot = lava[max(i - 6, 0):i + 7, max(j - 6, 0):j + 7].max() > 0.5
            if roll < (0.05 if hot else 0.012) and room(r, u, 1.6 if hot else 3):
                put(str(rng.choice(rocks)) + ":burnt", r, u, rng.uniform(0.4, 1.5), 0.15, 0, 18)
            elif 0.05 < roll < 0.062 and deep > 0.05 and not hot and room(r, u, 5 * rng.uniform(0.7, 1.2)):
                put(pick(dead) + ":charred", r, u, rng.uniform(0.7, 1.05), 0.15, 0.6, 7)
            elif 0.062 < roll < 0.068 and room(r, u, 3):
                put(pick([("Dead_E:charred", 3), ("tree_stump_01:burnt", 2), ("dead_tree_trunk_02:burnt", 2)]), r, u, rng.uniform(0.7, 1.1), 0.1, 0, 8)

    # What hangs in the air: fire and smoke over the burning land, mist over swamp and dead forest.
    trees = [t for k, v in inst.items() if k.endswith(":charred") for t in v]
    for x, y, z, _, s, _, _ in trees:
        if rng.random() < 0.35:
            i, j = int(round((y / 100 + HALF) / STEP)), int(round((x / 100 + HALF) / STEP))
            breath("fire", m["R"][i, j] + rng.uniform(-0.8, 0.8), m["U"][i, j] + rng.uniform(-0.8, 0.8), rng.uniform(1.6, 2.8))
    kept = {}
    for r, u in rng.uniform(-RIM - 8, RIM + 8, (60000, 2)):
        at = cell(r, u)
        if not at:
            continue
        i, j = at[2:]
        if m["base"][i, j] < FIELD or m["mine"][i, j] < 6:
            continue
        name, near = names[main[i, j]], lava[max(i - 5, 0):i + 6, max(j - 5, 0):j + 6].max() > 0.5
        for kind, where, gap, size, up in (
                ("fire", name == "Burning" and near and lava[i, j] < 0.2 and m["way"][i, j] > 2, 4.5, (1.3, 3.0), 0),
                ("fire", name == "Burning" and not near and m["way"][i, j] > 2 and m["mid"][i, j] > 0.1, 11, (1.0, 2.2), 0),
                ("sparks", name == "Burning", 11, (5, 8), 0.4),
                ("smoke", name == "Burning" and (near or m["mid"][i, j] > 0.1), 13, (8, 14), 0.5),
                ("mist", name in ("Swamp", "Gloom") and land[name][i, j] > 0.9, 13, (10, 17), 0.5)):
            if where and all((r - a) ** 2 + (u - b) ** 2 > gap * gap for a, b in kept.setdefault(kind, [])):
                kept[kind].append((r, u))
                breath(kind, r, u, rng.uniform(*size), up)
    # Nobody walks into the lava.
    for i in range(3, N - 3, 5):
        for j in range(3, N - 3, 5):
            if lava[i, j] > 0.3:
                blocked.append([round((j * STEP - HALF) * 100, 1), round((i * STEP - HALF) * 100, 1), LAVA * 100, 1.7])
    return inst, air, blocked


def cracks(rng, size=1024):
    """The broken crust of the burning land, tiling: red and green the distance
    to the nearest crack of wide and of small plates, blue clouds."""
    c = (np.arange(size) + 0.5) / size
    X, Y = np.meshgrid(c, c)

    def cloud(cells):
        out, total = 0, 0
        for o in range(4):
            n = cells * 2 ** o
            g = rng.random((n, n))
            x, y = X * n, Y * n
            i, j = np.floor(x).astype(int), np.floor(y).astype(int)
            a, b = x - i, y - j
            a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
            v = (g[j % n, i % n] * (1 - a) + g[j % n, (i + 1) % n] * a) * (1 - b) + (g[(j + 1) % n, i % n] * (1 - a) + g[(j + 1) % n, (i + 1) % n] * a) * b
            out, total = out + v / 2 ** o, total + 1 / 2 ** o
        return out / total

    def plates(n, bend):
        x, y = X + bend * (cloud(6) - 0.5), Y + bend * (cloud(6) - 0.5)
        spots = np.array([((i + rng.uniform(0.1, 0.9)) / n, (j + rng.uniform(0.1, 0.9)) / n) for i in range(n) for j in range(n)])
        one, two = np.full(X.shape, 9.0), np.full(X.shape, 9.0)
        for a, b in spots:
            dx, dy = np.abs(x - a) % 1, np.abs(y - b) % 1
            d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy))
            two = np.where(d < one, one, np.minimum(two, d))
            one = np.minimum(one, d)
        return np.clip((two - one) * n * 1.3, 0, 1)

    return (np.dstack((plates(6, 0.10), plates(17, 0.06), cloud(4))) * 255).astype(np.uint8)


def preview(m, inst, path):
    colour = dict(Grass=(84, 100, 52), Forest=(44, 56, 34), Golden=(168, 134, 46), Gloom=(58, 54, 66), Desert=(204, 178, 122), Swamp=(62, 70, 46),
                  Snow=(212, 222, 234), Burning=(52, 38, 34), Rock=(110, 104, 98), Road=(120, 98, 78))
    img = sum(m["w"][k][..., None] * np.array(c) for k, c in colour.items())
    img[m["lava"] > 0.5] = (240, 96, 20)
    img[(m["h"] < WATER) & (m["land"]["Swamp"] > 0.5)] = (40, 70, 66)
    dots = {"gold": (220, 170, 30), "grey": (30, 26, 34), "charred": (10, 8, 8), "snow": (120, 140, 150), "sun": (150, 110, 70)}
    for kind, items in inst.items():
        for x, y, *_ in items:
            i, j = int((y / 100 + HALF) / STEP), int((x / 100 + HALF) / STEP)
            img[i - 1:i + 2, j - 1:j + 2] = dots.get(kind.partition(":")[2], (24, 44, 22))
    marks = [(p, 6, (230, 30, 30)) for p in starts()] + [(p, 3 + level, {"GOLD": (250, 210, 40), "METAL": (90, 100, 160), "STONE": (240, 240, 230), "CRYSTAL": (80, 200, 250)}[kind]) for kind, level, p in all_mines()]
    for p, half, c in marks:
        x, y = world(*p)
        i, j = int((y + HALF) / STEP), int((x + HALF) / STEP)
        img[i - half:i + half, j - half:j + half] = c
    r, u = np.meshgrid(np.arange(-185, 185, 0.35), np.arange(185, -185, -0.35))
    x, y = world(r, u)
    i, j = (np.clip(((v + HALF) / STEP).round().astype(int), 0, N - 1) for v in (y, x))
    Image.fromarray(img[i, j].clip(0, 255).astype(np.uint8)).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--preview")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    m = build(a.seed)
    h, w = m["h"], m["w"]
    Image.fromarray(np.clip(np.round(32768 + h * 100 / Z_STEP_CM), 0, 65535).astype(np.uint16)).save(os.path.join(a.out_dir, "heightmap.png"))
    w8 = {k: np.round(w[k] * 255).astype(int) for k in LAYERS[1:]}
    w8["Grass"] = 255 - sum(w8.values())
    assert w8["Grass"].min() >= -5  # rounding only
    for name, v in w8.items():
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    land = m["land"]
    zones = np.dstack((land["Desert"], land["Snow"], 0.5 * land["Burning"] + 0.5 * m["lava"]))
    Image.fromarray((zones * 255).astype(np.uint8)).save(os.path.join(a.out_dir, "zones.png"))
    Image.fromarray(cracks(np.random.default_rng(3))).save(os.path.join(a.out_dir, "cracks.png"))
    inst, air, blocked = scatter(np.random.default_rng(a.seed + 1), m)
    json.dump({"step_cm": STEP * 100, "water_cm": WATER * 100, "layers": LAYERS, "lands": LANDS, "vertices": N, "starts": starts(), "mines": all_mines(),
               "instances": inst, "air": air, "blocked": blocked, "open": (-76, 12)}, open(os.path.join(a.out_dir, "scatter.json"), "w"))
    print(f"height {h.min():.1f}..{h.max():.1f} m; " + ", ".join(f"{k} {w[k].mean():.0%}" for k in LAYERS))
    print(sum(map(len, inst.values())), "things,", len(blocked), "posts:", ", ".join(f"{k} {len(v)}" for k, v in sorted(inst.items())))
    print("air:", ", ".join(f"{k} {len(v)}" for k, v in air.items()))
    if a.preview:
        preview(m, inst, a.preview)


if __name__ == "__main__":
    main()
