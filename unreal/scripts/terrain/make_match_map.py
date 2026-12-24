#!/usr/bin/env python3
"""Generate the ground of the first match map, L_Match (T257).

The same 252 m square, grounds and trees as make_terrain_look.py, laid out for
two sides. Positions are screen metres (right, up) seen by the RTS home camera.
Turning the map half a turn gives the same map, so that neither side has the
better one; only single trunks and stones differ. Three heights (T248, 8 to
10): the hill in the middle, the hollows of the two outer ways, and the rest.
Ramps join them and cliffs are too steep to walk.

Writes heightmap.png, weight_<layer>.png, scatter.json and preview.png.
Usage: make_match_map.py <out_dir> [--seed 11]
"""
import argparse
import json
import os

import numpy as np
from PIL import Image

import make_terrain_look as look
from make_dark_plains import fbm, smoothstep

LEVEL = 3.0                  # metres between two heights
START = (-70, -16)           # side 1; every place here has its twin on the other side
BASE = 34                    # metres of level, open ground around a start
HOLLOW = (-4, 57)
# kind, level, place. The first four are within a hero's reach (20 m) of the start.
MINES = [("GOLD", 3, (-88, -5)), ("METAL", 3, (-88, -27)), ("STONE", 3, (-75, 4)), ("CRYSTAL", 3, (-75, -36)),
         ("STONE", 1, (-35, 7)), ("METAL", 2, (-62, 30)), ("GOLD", 2, (-31, -43)), ("CRYSTAL", 3, HOLLOW)]
MIDDLE_MINE = ("GOLD", 3, (0, 0))
WAYS = [([START, (-44, -9), (-28, -5), (0, 0), (28, 5), (44, 9), (70, 16)], 2.4),
        ([START, (-62, 14), (-46, 40), (-24, 55), HOLLOW, (16, 58), (40, 49), (58, 35), (70, 16)], 2.0)]
# closed woods: centre, radius
WOODS = [((-33, 24), 9), ((2, 34), 10), ((30, 27), 9), ((-50, 62), 13), ((-4, 86), 14), ((30, 76), 11), ((-88, 28), 14)]
OPEN_MINE = 9
RIM = 104


def twins(items):
    """Each (x, ...) with a place, and the same turned half a turn."""
    return [(turn(p), r) for p, r in items] + list(items)


def turn(p):
    return -p[0], -p[1]


# the hill and the two hollows: middle, radius, the way of their ramps in degrees
RAISED = [((0, 0), 15, 10), (HOLLOW, 13, 2), (turn(HOLLOW), 13, 2)]


def even(rng, shape, cells, octaves):
    """Noise that is the same after half a turn."""
    n = fbm(rng, shape, cells, octaves)
    return (n + n[::-1, ::-1]) / 2 ** 0.5


def raised(R, U, at, radius, way, wobble):
    """0 to 1: a flat top with cliffs around it and a ramp to each side along `way` (degrees)."""
    a = np.radians(way)
    along = (R - at[0]) * np.cos(a) + (U - at[1]) * np.sin(a)
    across = -(R - at[0]) * np.sin(a) + (U - at[1]) * np.cos(a)
    top = 1 - smoothstep(radius - 0.8, radius + 0.8, np.hypot(along, across) + wobble)
    ramp = np.clip((radius + 11 - np.abs(along)) / 13, 0, 1) * (1 - smoothstep(6.2, 7.6, np.abs(across) + 0.4 * wobble))
    return np.maximum(top, ramp)


def build(seed):
    rng = np.random.default_rng(seed)
    c = np.linspace(-look.HALF, look.HALF, look.N)
    X, Y = np.meshgrid(c, c)
    R, U = look.screen(X, Y)
    shape = (look.N, look.N)
    big, mid, fine = (even(rng, shape, k, 4) for k in (9, 34, 110))

    road = np.zeros(shape)
    for points, half in twins_of_ways():
        d = look.line_distance(R, U, look.curve(points)) + 0.9 * mid + 0.7 * fine
        road = np.maximum(road, 1 - smoothstep(half * 0.6, half * 1.45, d))

    bases = [START, turn(START)]
    mines = [p for _, _, p in all_mines()]
    base = np.maximum.reduce([1 - smoothstep(BASE, BASE + 8, np.hypot(R - r, U - u)) for r, u in bases])
    wobble = 1.2 * mid + 0.5 * fine
    hill, low, low_twin = (raised(R, U, *form, wobble) for form in RAISED)
    low = np.maximum(low, low_twin)

    # How deep in a wood: 1 and more is closed, 0 to 1 the open edge around it.
    wood = 1 + (np.hypot(R, U * 1.2) - RIM) / 9 + 1.2 * big + 0.5 * mid
    for (r, u), rad in twins(WOODS):
        d = np.hypot(R - r, U - u) / rad + 0.5 * big + 0.28 * mid
        wood = np.maximum(wood, 1 + (0.95 - d) * rad / 7)
    clear = np.maximum.reduce([road, base, smoothstep(0.02, 0.3, hill), smoothstep(0.02, 0.3, low)]
                              + [1 - smoothstep(OPEN_MINE - 3, OPEN_MINE, np.hypot(R - r, U - u)) for r, u in mines])
    wood = np.clip(wood, 0, 3) * (1 - clear)

    # Building ground is level: the open field hardly waves, only the woods rise.
    h = 0.10 * big + 0.03 * mid + 0.5 * smoothstep(0.8, 3, wood) * (1 + big)
    for r, u in mines:
        h = h * smoothstep(4, 8, np.hypot(R - r, U - u))
    h = h * (1 - base) - 0.10 * road * (1 - base) + LEVEL * (hill - low)

    steep = np.hypot(*np.gradient(h, look.STEP))
    cliff = smoothstep(0.45, 0.9, steep)
    dead = np.zeros(shape)
    for r, u in mines:  # dug and trodden ground
        dead = np.maximum(dead, 0.9 * (1 - smoothstep(3.5, 7, np.hypot(R - r, U - u) + 2.5 * mid + fine)))
    dead = np.maximum(dead, cliff)
    road = road * (1 - cliff)
    w = dict(Forest=smoothstep(0.55, 1.0, wood), Dead=dead, Road=road, Grass=np.ones(shape))
    w.update({k: np.zeros(shape) for k in ("Desert", "Snow", "Swamp")})
    for i, name in enumerate(look.LAYERS):
        for under in look.LAYERS[:i]:
            w[under] = w[under] * (1 - w[name])
    return R, U, h, w, wood, big, cliff


def twins_of_ways():
    return WAYS + [([turn(p) for p in points], half) for points, half in WAYS[1:]]


def all_mines():
    return MINES + [(kind, level, turn(p)) for kind, level, p in MINES] + [MIDDLE_MINE]


def cliff_stones(rng, R, U, h, cliff, inst):
    """Boulders on the cliffs, so that they read as rock and not as a crease in the ground."""
    spots = np.argwhere(cliff > 0.8)
    kept = []
    for i, j in rng.permutation(spots):
        if all((i - a) ** 2 + (j - b) ** 2 > 3.2 ** 2 for a, b in kept):
            kept.append((i, j))
            x, y = j * look.STEP - look.HALF, i * look.STEP - look.HALF
            name = f"rock_moss_set_01_rock0{rng.integers(1, 7)}"
            inst.setdefault(name, []).append([round(x * 100, 1), round(y * 100, 1), round(h[i, j] * 100 - 35, 1),
                                              round(rng.uniform(0, 360), 1), round(rng.uniform(1.3, 2.4), 3)])
    return len(kept)


def over_cliffs():
    """Places 4 m inside and 4 m outside the cliffs of the hill and the hollows, for check_match.py."""
    out = []
    for (at, radius, way), inside in zip(RAISED, (LEVEL, -LEVEL, -LEVEL)):
        for angle in (55, 90, 125, 235, 270, 305):
            a = np.radians(way + angle)
            out.append([[round(at[0] + d * np.cos(a), 1), round(at[1] + d * np.sin(a), 1), z * 100]
                        for d, z in ((radius - 4, inside), (radius + 4, 0))])
    return out


def preview(path, w, wood, h):
    """The map from above, turned as the player sees it."""
    colours = {"Grass": (96, 110, 60), "Forest": (40, 60, 34), "Dead": (92, 80, 70), "Road": (150, 124, 90)}
    img = sum(w[k][..., None] * np.array(v, float) for k, v in colours.items())
    img = np.clip(img * (1 + 0.12 * h[..., None]), 0, 255)
    img[wood >= 1] = (24, 40, 22)
    for kind, level, p in all_mines():
        x, y = look.world(*p)
        i, j = int((y + look.HALF) / look.STEP), int((x + look.HALF) / look.STEP)
        img[i - 3 - level:i + 3 + level, j - 3 - level:j + 3 + level] = {
            "GOLD": (250, 210, 40), "METAL": (120, 130, 150), "STONE": (210, 210, 200), "CRYSTAL": (80, 200, 250)}[kind]
    r, u = np.meshgrid(np.arange(-126, 126, 0.35), np.arange(100, -100, -0.35))
    x, y = look.world(r, u)
    i, j = (np.clip(((v + look.HALF) / look.STEP).round().astype(int), 0, look.N - 1) for v in (y, x))
    Image.fromarray(img[i, j].astype(np.uint8)).save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    look.WATER = -100.0  # no water here
    look.OPEN_GROUND = [(p, BASE) for p in (START, turn(START))] + [(p, OPEN_MINE) for _, _, p in all_mines()]
    R, U, h, w, wood, big, cliff = build(a.seed)
    Image.fromarray(np.clip(np.round(32768 + h * 100 / look.Z_STEP_CM), 0, 65535).astype(np.uint16)).save(
        os.path.join(a.out_dir, "heightmap.png"))
    w8 = {k: np.round(w[k] * 255).astype(int) for k in look.LAYERS[1:]}
    w8["Grass"] = 255 - sum(w8.values())
    assert w8["Grass"].min() >= -3  # rounding only
    for name, v in w8.items():
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    rng = np.random.default_rng(a.seed + 1)
    inst, blocked = look.scatter(rng, R, U, h, w, wood, big)
    # Nothing in the way where the first buildings go.
    for name, items in inst.items():
        inst[name] = [t for t in items if not in_base(t[0] / 100, t[1] / 100)]
    stones = cliff_stones(rng, R, U, h, cliff, inst)
    json.dump({"step_cm": look.STEP * 100, "layers": look.LAYERS, "vertices": look.N, "instances": inst, "blocked": blocked,
               "starts": [START, turn(START)], "mines": all_mines(), "cliffs": over_cliffs()}, open(os.path.join(a.out_dir, "scatter.json"), "w"))
    preview(os.path.join(a.out_dir, "preview.png"), w, wood, h)
    print(f"height {h.min():.1f}..{h.max():.1f} m, {len(blocked)} trunks, {stones} cliff stones, {len(all_mines())} mines, "
          f"starts {2 * np.hypot(*START):.0f} m apart")


def in_base(x, y):
    r, u = look.screen(x, y)
    return any(np.hypot(r - a, u - b) < BASE - 2 for a, b in (START, turn(START)))


if __name__ == "__main__":
    main()
