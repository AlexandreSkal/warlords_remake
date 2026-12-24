#!/usr/bin/env python3
"""Lay out the War for Westeros map, L_Westeros (T269).

A 252 m square as L_TerrainLook, in the same screen metres (right, up) of the
home camera, where the square stands on its corner. The north in the middle
and left (meadow, mud trails, closed conifer woods, dark crags), snow at the
top, the dry south at the lower right (straw, pale paths, sandstone ledges)
with sand in the right corner and the sea along the lower right side.

It is the field of a match (T284): side 1 begins in the north, side 2 in the
south, and three ways join them: over the snow, through the middle and past
the southern woods. Starts, ways and mines mirror each other left and right,
so that both have as far to go; ground and plants do not.

Writes heightmap.png, weight_<layer>.png, biome.png (red south, green snow,
blue how near the shore, for the shaders) and scatter.json.
Usage: make_westeros.py <out_dir> [--seed 9] [--preview file.png]
"""
import argparse
import json
import math
import os

import numpy as np
from PIL import Image

from make_dark_plains import fbm, smoothstep
from make_terrain_look import HALF, N, STEP, Z_STEP_CM, curve, line_distance, screen, world

LAYERS = ("Grass", "Forest", "Straw", "Sand", "Snow", "Rock", "Road")
WATER = -1.4
START, YARD, FIELD = (64, -4), 9.0, 34  # side 2; trodden and level, open ground around a start
# Ways from side 2 to side 1, by their right half (right, up) in metres; half width
WAYS = [([START, (47, -1), (32, 6), (15, 2), (0, -3)], 2.6),
        ([START, (63, 14), (55, 32), (40, 50), (30, 66), (15, 76), (0, 79)], 2.2),
        ([START, (56, -24), (38, -42), (20, -50), (0, -53)], 2.2)]
# Ways out of the battle, for the look: from the middle up into the snow and down
TRAILS = [([(0, -3), (2, 14), (-4, 30), (-2, 50), (0, 79), (6, 120)], 2.0), ([(0, -3), (-4, -20), (0, -53), (-10, -100)], 1.8),
          ([START, (84, -8), (118, -4)], 1.8), ([(-64, -4), (-84, 0), (-118, 4)], 1.8)]
# kind, level, place of side 2's mine; side 1 has its twin. The first four are within a hero's reach (20 m) of the start.
MINES = [("GOLD", 3, (82, 7)), ("METAL", 3, (82, -15)), ("STONE", 3, (68, 15)), ("CRYSTAL", 3, (69, -23)),
         ("STONE", 1, (32, 16)), ("METAL", 2, (45, 34)), ("GOLD", 2, (30, -40)), ("CRYSTAL", 3, (24, 78))]
MIDDLE_MINE = ("GOLD", 3, (0, 6))
OPEN_MINE = 8
# closed woods of the north and of the snow: centre, radius
WOODS = [((-34, 28), 8), ((-20, 34), 9), ((-17, 54), 10), ((-24, -14), 9), ((-40, -21), 9), ((-14, -30), 10), ((-28, -66), 13), ((-54, -56), 15),
         ((-96, 28), 16), ((-80, 44), 14), ((16, 26), 9), ((18, 52), 10), ((14, -32), 7), ((-58, 64), 13), ((58, 62), 13), ((-30, 96), 12),
         ((30, 98), 12), ((-20, -84), 14), ((20, -78), 9), ((-100, -30), 15)]
# crags: centre, radius, height
CRAGS = [((-27, 22), 5, 2.0), ((-33, -20), 5, 2.0), ((-13, 44), 5, 2.2), ((12, 40), 5, 2.0), ((8, -20), 5, 1.8), ((-10, 64), 5, 2.4),
         ((13, 64), 5, 2.4), ((-44, 62), 6, 2.8), ((46, 64), 6, 2.8), ((-12, 94), 7, 3.2), ((14, 94), 6, 3.0), ((-40, -62), 6, 2.4), ((-78, 34), 6, 2.4)]
CLOSED, OPEN = 2.9, 6.0


def mirror(p):
    return -p[0], p[1]


def starts():
    return [mirror(START), START]


def all_mines():
    return MINES + [(kind, level, mirror(p)) for kind, level, p in MINES] + [MIDDLE_MINE]


def ways():
    return [(points + [mirror(p) for p in points[-2::-1]], half) for points, half in WAYS]


def build(seed):
    rng = np.random.default_rng(seed)
    c = np.linspace(-HALF, HALF, N)
    X, Y = np.meshgrid(c, c)
    R, U = screen(X, Y)
    big, mid, fine, ledge = (fbm(rng, (N, N), k, o) for k, o in ((7, 4), (30, 4), (110, 3), (6, 3)))
    side = (R - U) * math.sqrt(0.5)  # metres towards the sea, 126 at the edge

    south = smoothstep(26, 46, side + 13 * big + 4 * mid)
    snow = smoothstep(43, 55, U + 11 * big + 5 * mid) * (1 - south)
    sand = smoothstep(72, 92, R + 14 * big + 5 * mid) * south
    shore = 99 + 13 * ledge + 3 * mid + 7 * np.sin((R + U) * 0.045)   # where the water starts
    to_sea = shore - side                                               # metres of land left

    road = np.zeros((N, N))
    mines = [p for _, _, p in all_mines()]
    for pts, half in ways() + TRAILS:
        d = line_distance(R, U, curve(pts)) + 1.3 * mid + 0.8 * fine
        road = np.maximum(road, 1 - smoothstep(half * 0.55, half * 1.5, d))
    base = np.minimum.reduce([np.hypot(R - r, U - u) for r, u in starts()])
    mine = np.minimum.reduce([np.hypot(R - r, U - u) for r, u in mines])
    road = np.maximum(road, 1 - smoothstep(YARD * 0.62, YARD * 1.05, base + 4 * mid + 1.5 * fine))
    road = np.maximum(road, 1 - smoothstep(3.0, 6.0, mine + 2.5 * mid + fine))  # dug and trodden
    road *= smoothstep(3, 9, to_sea)

    near_way = np.minimum.reduce([line_distance(R, U, curve(pts)) for pts, _ in ways()] + [mine])
    # A field for buildings hardly waves; it rises towards the rim and in the woods.
    away = smoothstep(70, 120, np.hypot(R, U))
    h = 0.35 * big + 0.05 * mid + away * (0.6 + 1.6 * big)
    # The dry south steps down to the sea in ledges a unit walks round.
    rise = 2.3 + 2.4 * ledge + 0.7 * mid
    steps = np.floor(rise / 1.7) + smoothstep(0.74, 0.98, (rise / 1.7) % 1)
    out = smoothstep(16, 34, base - FIELD + 16) * smoothstep(60, 74, side) * smoothstep(8, 18, near_way)
    h = h * (1 - south) + south * (0.5 + (steps * 1.75) * np.maximum(out, 0.0) + (1 - out) * 0.5 * rise * 0.5)
    dune = 0.55 * np.sin(R * 0.20 + 5 * big) * np.sin(U * 0.10 + 3 * mid)
    h += sand * dune
    # Snow drifts, and banks along the way up.
    h += snow * (0.5 * mid + 0.9 * smoothstep(6, 16, near_way))
    crag = np.zeros((N, N))
    for (r, u), rad, tall in CRAGS:
        d = np.hypot(R - r, U - u) / rad + 0.5 * mid + 0.25 * fine
        k = (1 - smoothstep(0.35, 1.0, d)) * smoothstep(3.5, 6.5, near_way) * smoothstep(FIELD, FIELD + 4, base)
        crag = np.maximum(crag, k)
        h += tall * k * (0.8 + 0.5 * fine)
    cliff = 1 - smoothstep(0.5, 5.5, to_sea + 1.5 * fine)               # down to the beach
    h = h * (1 - cliff) + (WATER - 0.25) * cliff
    h = np.where(to_sea < 2, np.minimum(h, WATER - 0.1 - 0.16 * (2 - to_sea)), h)
    level = np.maximum(1 - smoothstep(FIELD - 6, FIELD + 6, base), 1 - smoothstep(5, 9, mine)) * (1 - cliff)
    h = h * (1 - level) + (0.45 * south + 0.08 * mid) * level
    h -= 0.12 * road * (1 - snow) * (1 - level)
    h = np.maximum(h, -9)

    wood = np.zeros((N, N))
    for (r, u), rad in WOODS:
        d = np.hypot(R - r, U - u) / rad + 0.5 * big + 0.3 * mid
        wood = np.maximum(wood, 1 + (0.95 - d) * rad / 6)
    rim = 1 + (np.maximum(np.abs(X), np.abs(Y)) - 106) / 7 + 1.2 * big + 0.5 * mid
    wood = np.maximum(wood, rim)
    clear = np.maximum.reduce([smoothstep(0.1, 0.5, south), smoothstep(0.02, 0.5, road),
                               1 - smoothstep(FIELD - 4, FIELD + 4, base), 1 - smoothstep(OPEN_MINE - 3, OPEN_MINE, mine)])
    wood = np.clip(wood - 0.55 * snow, 0, 3) * (1 - clear)               # the snow lies more open

    gy, gx = np.gradient(h, STEP)
    slope = np.hypot(gx, gy)
    w = dict(Grass=np.ones((N, N)), Forest=smoothstep(0.45, 1.0, wood) * (1 - snow), Straw=south, Sand=np.maximum(sand, south * (1 - smoothstep(4, 9, to_sea))),
             Snow=snow * (1 - 0.0 * wood), Rock=np.clip(smoothstep(0.55, 1.0, slope) + 0.85 * smoothstep(0.35, 0.8, crag) * (1 - 0.7 * snow), 0, 1), Road=road)
    for i, name in enumerate(LAYERS):
        for under in LAYERS[:i]:
            w[under] = w[under] * (1 - w[name])
    return dict(R=R, U=U, h=h, w=w, wood=wood, big=big, mid=mid, south=south, snow=snow, sand=sand, to_sea=to_sea, crag=crag, slope=slope, base=base, mine=mine, near_way=near_way)


def scatter(rng, m):
    h, w, wood, south, snow, sand, to_sea = (m[k] for k in ("h", "w", "wood", "south", "snow", "sand", "to_sea"))
    inst, blocked, grid = {}, [], {}

    def cell(r, u):
        x, y = world(r, u)
        i, j = int(round((y + HALF) / STEP)), int(round((x + HALF) / STEP))
        return (x, y, i, j) if 2 <= i < N - 2 and 2 <= j < N - 2 else None

    def room(r, u, gap):
        n = int(gap // 3) + 1
        gi, gj = int(r // 3), int(u // 3)
        near = (t for i in range(gi - n, gi + n + 1) for j in range(gj - n, gj + n + 1) for t in grid.get((i, j), ()))
        if any((r - a) ** 2 + (u - b) ** 2 < gap * gap for a, b in near):
            return False
        grid.setdefault((gi, gj), []).append((r, u))
        return True

    def put(kind, r, u, scale, sink=0.05, post=0.0, tilt=0):
        """kind: mesh, or mesh:look. post: radius in metres units cannot enter."""
        at = cell(r, u)
        if not at:
            return
        x, y, i, j = at
        if post and (m["base"][i, j] < FIELD - 2 or m["mine"][i, j] < OPEN_MINE - 1 or m["near_way"][i, j] < 2.5 + post):
            return  # nothing in the way of the first buildings, the mines and the ways
        z = h[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2].min() if post else h[i, j]
        inst.setdefault(kind, []).append([round(x * 100, 1), round(y * 100, 1), round((z - sink) * 100, 1), round(rng.uniform(0, 360), 1), round(scale, 3)]
                                         + ([round(rng.uniform(-tilt, tilt), 1), round(rng.uniform(-tilt, tilt), 1)] if tilt else [0, 0]))
        if post:
            blocked.append([round(x * 100, 1), round(y * 100, 1), round(h[i, j] * 100, 1), post])

    def pick(table):
        names, odds = zip(*table)
        return str(rng.choice(names, p=np.array(odds) / sum(odds)))

    small = [f"rock_moss_set_02_rock{k}" for k in ("07", "08", "09", "10", "11", "12", "13")] + [f"rock_moss_set_01_rock0{k}" for k in range(1, 7)]
    round_ = ["namaqualand_boulder_04", "namaqualand_boulder_05", "namaqualand_boulder_03"]

    # Large rock first, everything else keeps off it.
    for (r, u), rad, tall in CRAGS:
        cold = ":snow" if u > 47 else ":dark"
        for k in range(3 + int(rad > 5)):
            a, d = rng.uniform(0, math.tau), rad * rng.uniform(0.05, 0.62)
            face = pick([("rock_face_01", 3), ("rock_face_02", 3), ("namaqualand_cliff_01", 2)])
            rr, uu = r + d * math.cos(a), u + d * math.sin(a)
            if room(rr, uu, 2.4):
                put(face + cold, rr, uu, rng.uniform(0.55, 0.95), 0.9, 2.2, 12)
        for _ in range(9 if u > 47 else 14):
            a, d = rng.uniform(0, math.tau), rad * rng.uniform(0.7, 1.7)
            rr, uu = r + d * math.cos(a), u + d * math.sin(a)
            if room(rr, uu, 1.1):
                put(str(rng.choice(small)) + cold, rr, uu, rng.uniform(0.5, 1.6), 0.12, 0, 15)
    # Sandstone where the south drops: along the ledges and the coast.
    i, j = np.nonzero((south > 0.6) & (m["slope"] > 0.62) & (h > WATER - 0.6))
    for k in rng.permutation(len(i))[:5000]:
        r, u = m["R"][i[k], j[k]] + rng.uniform(-0.4, 0.4), m["U"][i[k], j[k]] + rng.uniform(-0.4, 0.4)
        coast = to_sea[i[k], j[k]] < 10
        if room(r, u, 3.0 if coast else 2.5):
            what = pick([("rock_face_01", 2), ("rock_face_02", 2), ("namaqualand_cliff_01", 3 if coast else 1.5), ("namaqualand_boulder_04", 3)])
            put(what + ":sun", r, u, rng.uniform(0.35, 0.62) if what != "namaqualand_boulder_04" else rng.uniform(0.8, 1.7), 0.75, 1.6, 10)
    for r, u in rng.uniform(-178, 178, (60000, 2)):   # stones at the foot of it and in the surf
        at = cell(r, u)
        if not at:
            continue
        i, j = at[2:]
        t, near = to_sea[i, j], m["slope"][max(i - 4, 0):i + 5, max(j - 4, 0):j + 5].max()
        if south[i, j] > 0.5 and w["Road"][i, j] < 0.1 and ((-5 < t < 4 and rng.random() < 0.25) or (t >= 4 and near > 0.6 and rng.random() < 0.12)) and room(r, u, 1.0):
            put(str(rng.choice(round_ + small[:7])) + ":sun", r, u, rng.uniform(0.4, 1.5), 0.2, 0.9 if t < 2 else 0, 20)

    pines = [("Fir_A", 4), ("Fir_B", 4), ("Fir_D", 3)]
    size = {"Fir_A": (0.78, 1.12), "Fir_B": (0.78, 1.15), "Fir_D": (0.75, 1.2), "Fir_E": (0.55, 1.25)}
    for turn, (r, u) in enumerate(rng.uniform(-178, 178, (190000, 2))):
        at = cell(r, u)
        if not at:
            continue
        _, _, i, j = at
        s, cold, deep, t, road = south[i, j], snow[i, j] > 0.5, wood[i, j], to_sea[i, j], w["Road"][i, j]
        if road > 0.12 or t < 3 or m["mine"][i, j] < 4 or m["base"][i, j] < 14:
            continue
        field = m["base"][i, j] < FIELD - 4
        look = ":snow" if cold else ""
        roll = rng.random()
        if s < 0.35:
            if deep >= 1:
                if room(r, u, CLOSED * rng.uniform(0.82, 1.2)):
                    kind = pick(pines) if roll > 0.10 or cold else "Thorn_A"
                    if kind == "Thorn_A":
                        put("Thorn_A:north", r, u, rng.uniform(0.8, 1.1), 0.1, 1.6)
                    else:
                        put(kind + look, r, u, rng.uniform(*size[kind]) * min(0.86 + 0.14 * deep, 1.12), 0.1, 1.6)
            elif deep > 0.2:
                if roll < 0.22 and room(r, u, 1.9):
                    put("Fir_E" + look, r, u, rng.uniform(*size["Fir_E"]), 0.05)
                elif roll < 0.42 and room(r, u, 1.7):
                    kind = pick([("Bush_A", 3), ("Bush_B", 3), ("Thorn_C", 2)])
                    put(kind + (":snow" if cold else ":north"), r, u, rng.uniform(0.7, 1.15), 0.05)
                elif roll < 0.60 and not cold and room(r, u, 0.9):
                    put(pick([("Fern:north", 4), ("Heath_B:rust", 0.5)]), r, u, rng.uniform(0.8, 1.5), 0.02)
                elif roll < (0.615 if cold else 0.65) and room(r, u, 1.3):
                    put(str(rng.choice(small)) + (":snow" if cold else ":dark"), r, u, rng.uniform(0.4, 1.4), 0.12, 0, 15)
                elif roll < 0.72 and room(r, u, OPEN):
                    kind = pick(pines)
                    put(kind + look, r, u, rng.uniform(*size[kind]) * 0.9, 0.1, 0.6)
                elif roll < 0.725 and room(r, u, 3):
                    put(str(rng.choice(["dead_tree_trunk_02", "tree_stump_01"])) + (":snow" if cold else ":dark"), r, u, rng.uniform(0.7, 1.1), 0.1)
            elif not field and roll < (0.004 if cold else 0.007) and room(r, u, 2.2):
                put(str(rng.choice(small)) + (":snow" if cold else ":dark"), r, u, rng.uniform(0.3, 1.0), 0.1, 0, 15)
            elif cold and roll < 0.008 and room(r, u, 6):
                put("Fir_E:snow", r, u, rng.uniform(0.6, 1.2), 0.05)
        elif s > 0.6:
            # Growth keeps together in thickets, by the ledges and the shore.
            patch = m["mid"][i, j] + 0.6 * m["big"][i, j] + (0.35 if t < 14 else 0) + 0.5 * float(m["slope"][i, j] > 0.35)
            if sand[i, j] > 0.5:
                if roll < 0.010 and room(r, u, 8):
                    put(pick([("Quiver_A:sun", 1), ("Quiver_B:sun", 1)]), r, u, rng.uniform(0.7, 1.1), 0.1, 0.5)
                elif roll < 0.022 and room(r, u, 3):
                    put(pick([("Thorn_C:dry", 3), ("Agave:sun", 2), ("Heath_B:dry", 3)]), r, u, rng.uniform(0.6, 1.1), 0.03)
                elif roll < 0.030 and room(r, u, 3.5):
                    put(str(rng.choice(round_)) + ":sun", r, u, rng.uniform(0.3, 1.1), 0.25, 0, 15)
            elif turn < 60000:  # the few trees find their place before the bushes
                if (roll < 0.05 if patch > 0.25 else roll < 0.0015) and room(r, u, 5):
                    put(pick([("Cypress_A:south", 3), ("Cypress_B:south", 3), ("Cypress_C:south", 2), ("Crooked:autumn", 6), ("Crooked:south", 2), ("Thorn_B:south", 1.5)]),
                        r, u, rng.uniform(0.75, 1.15), 0.08, 0.6)
            elif patch > 0.32:
                rule = ("violet", "rust", "rose")[int(np.clip((m["big"][min(i + 90, N - 1), j] + 0.45) / 0.3, 0, 2))]
                if roll < 0.22 and room(r, u, 0.75):
                    look = rule if rng.random() < 0.8 else pick([("rose", 1), ("violet", 1), ("rust", 1), ("dry", 1)])
                    put(pick([("Heath_A", 2), ("Heath_B", 3)]) + ":" + look, r, u, rng.uniform(0.55, 1.25), 0.14)
                elif roll < 0.32 and room(r, u, 1.3):
                    put("Agave:sun", r, u, rng.uniform(0.7, 1.5), 0.02)
                elif roll < 0.52 and room(r, u, 1.0):
                    put(pick([("Fern:south", 2), ("Bush_B:south", 1), ("Heath_B:dry", 1)]), r, u, rng.uniform(0.5, 1.0), 0.05)
                elif roll < 0.62 and room(r, u, 1.9):
                    put(pick([("Bush_A:south", 2), ("Bush_B:south", 3), ("Thorn_C:south", 2)]), r, u, rng.uniform(0.7, 1.1), 0.05)
            elif roll < 0.012 and room(r, u, 3):
                put(pick([("Bush_B:south", 2), ("Heath_B:dry", 3), ("Agave:sun", 1)]), r, u, rng.uniform(0.6, 1.1), 0.03)
    # Nobody walks into the sea.
    for i in range(3, N - 3, 5):
        for j in range(3, N - 3, 5):
            if -9 < to_sea[i, j] < 1.2:
                blocked.append([round(-HALF * 100 + j * STEP * 100, 1), round(-HALF * 100 + i * STEP * 100, 1), WATER * 100, 1.9])
    return inst, blocked


def preview(m, inst, path):
    col = dict(Grass=(70, 84, 60), Forest=(52, 48, 38), Straw=(158, 138, 84), Sand=(196, 176, 130), Snow=(205, 218, 232), Rock=(110, 104, 98), Road=(98, 86, 82))
    img = sum(m["w"][k][..., None] * np.array(c) for k, c in col.items())
    gy, gx = np.gradient(m["h"], STEP)
    img = img * np.clip(1 + 0.5 * (gx - gy), 0.5, 1.4)[..., None]
    img[m["h"] < WATER] = (28, 84, 88)
    for kind, items in inst.items():
        c = (20, 34, 30) if "Fir" in kind else (80, 76, 72) if "rock" in kind or "cliff" in kind or "boulder" in kind else (180, 90, 60) if ":r" in kind or "autumn" in kind else (60, 80, 40)
        for x, y, *_ in items:
            i, j = int((y / 100 + HALF) / STEP), int((x / 100 + HALF) / STEP)
            img[max(i - 1, 0):i + 1, max(j - 1, 0):j + 1] = c
    for kind, level, p in all_mines():
        x, y = world(*p)
        i, j = int((y + HALF) / STEP), int((x + HALF) / STEP)
        img[i - 3 - level:i + 3 + level, j - 3 - level:j + 3 + level] = {"GOLD": (250, 210, 40), "METAL": (90, 100, 160), "STONE": (240, 240, 230), "CRYSTAL": (80, 200, 250)}[kind]
    for p in starts():
        x, y = world(*p)
        i, j = int((y + HALF) / STEP), int((x + HALF) / STEP)
        img[i - 5:i + 5, j - 5:j + 5] = (230, 30, 30)
    # row 0 is min y; on the home screen up is (-x, +y)
    Image.fromarray(img.clip(0, 255).astype("uint8")).transpose(Image.FLIP_LEFT_RIGHT).resize((1010, 1010)).rotate(135, expand=True).transpose(Image.FLIP_LEFT_RIGHT).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=9)
    ap.add_argument("--preview")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    m = build(a.seed)
    h, w = m["h"], m["w"]
    Image.fromarray(np.clip(np.round(32768 + h * 100 / Z_STEP_CM), 0, 65535).astype(np.uint16)).save(os.path.join(a.out_dir, "heightmap.png"))
    w8 = {k: np.round(w[k] * 255).astype(int) for k in LAYERS[1:]}
    w8["Grass"] = 255 - sum(w8.values())
    assert w8["Grass"].min() >= -4  # rounding only
    for name, v in w8.items():
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    near = np.clip(1 - np.abs(m["to_sea"] - 1.0) / 9, 0, 1)
    Image.fromarray((np.dstack((m["south"], m["snow"], near)) * 255).astype("uint8")).save(os.path.join(a.out_dir, "biome.png"))
    inst, blocked = scatter(np.random.default_rng(a.seed + 1), m)
    json.dump({"step_cm": STEP * 100, "water_cm": WATER * 100, "layers": LAYERS, "vertices": N, "starts": starts(), "mines": all_mines(), "instances": inst, "blocked": blocked},
              open(os.path.join(a.out_dir, "scatter.json"), "w"))
    print(f"height {h.min():.1f}..{h.max():.1f} m; " + ", ".join(f"{k} {w[k].mean():.0%}" for k in LAYERS))
    print(sum(map(len, inst.values())), "things,", len(blocked), "posts:", ", ".join(f"{k} {len(v)}" for k, v in sorted(inst.items())))
    if a.preview:
        preview(m, inst, a.preview)


if __name__ == "__main__":
    main()
