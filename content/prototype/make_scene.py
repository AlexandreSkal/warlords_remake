#!/usr/bin/env python3
"""Writes scene.json: the 216x216 prototype map (T093).

The map runs from x=-54 to x=162 and z=-108 to z=108, in world units. Blue
keeps its base near the origin; red mirrors it through the map centre
(54, 0), so every mine, tree and temple site has a twin at (108-x, -z).

Everything that blocks stands on the map grid (T106): cells of 2 world units
with edges on even coordinates. A tree fills one cell, so its center has odd
coordinates; a mine or a temple fills two by two, so its center is even.
Run it from anywhere: python3 content/prototype/make_scene.py
"""
import json
import math
import os

CENTER = 54  # x of the map centre; z is 0
HALF = 108
KINDS = ["gold", "stone", "metal", "crystal"]
STOCK = {1: 3000, 2: 8000, 3: 15000}


def mirror(x, z):
    return 2 * CENTER - x, -z


def even(v):
    """The even world unit at or below v: the center of a 2x2 footprint."""
    return 2 * math.floor(v / 2)


def tree_cell(x100, z100):
    """Center, in hundredths, of the cell that holds the point."""
    return [200 * math.floor(x100 / 200) + 100, 200 * math.floor(z100 / 200) + 100]


def covers(cx, cz, half, x100, z100, margin=0):
    """The square of half side half (world units) around cx, cz reaches the point."""
    return abs(x100 - cx * 100) < half * 100 + margin and abs(z100 - cz * 100) < half * 100 + margin


def scene():
    blue_units = [
        {"id": 1, "type": "unit", "x": -3, "z": 1, "name": "Peasant"},
        {"id": 2, "type": "unit", "x": 0, "z": 3, "name": "Hero"},
    ]
    entities = []
    for unit in blue_units:
        entities.append({"id": unit["id"], "type": "unit", "tick": 1, "x": unit["x"], "z": unit["z"],
                         "team": 1, "name": unit["name"]})
    for unit, red_id in zip(blue_units, [5, 4]):
        x, z = mirror(unit["x"], unit["z"])
        entities.append({"id": red_id, "type": "unit", "tick": 1, "x": x, "z": z, "team": 2,
                         "name": unit["name"]})
    entities.sort(key=lambda e: e["id"])
    # No Palace at the start (T102): the Hero and the Peasant found the base.

    # The four level-3 mines of each base, blue first, in the same kind order.
    # Each fills 4x4 units; the Hero at (0, 3) reaches all four within 7.3.
    base = [("gold", -6, 0), ("stone", 2, -4), ("metal", 0, 6), ("crystal", 6, 4)]
    deposits = [{"kind": k, "x": x, "z": z, "level": 3, "amount": STOCK[3]} for k, x, z in base]
    for k, x, z in base:
        mx, mz = mirror(x, z)
        deposits.append({"kind": k, "x": mx, "z": mz, "level": 3, "amount": STOCK[3]})

    # Trees: the old blue-side groves, a wall across the middle with three
    # gates (centre and both flanks), and their mirror images.
    old = json.load(open(os.path.join(os.path.dirname(__file__), "scene.json")))["trees100"]
    # A grove of whole cells would fence the base in; keep its trees apart, so
    # that units pass between them (T106). Players wall with them by building.
    trees = []
    for t in sorted({tuple(tree_cell(x, z)) for x, z in old if x <= 2400}):
        if all(max(abs(t[0] - k[0]), abs(t[1] - k[1])) > 200 for k in trees):
            trees.append(t)
    trees = [list(t) for t in trees]
    for z in range(-104, 105, 2):
        if abs(z) <= 10 or 52 <= abs(z) <= 64:
            continue  # Gates
        trees.append([CENTER * 100 + (37 if (z // 2) % 2 else -37), z * 100])
    for x, z in [(30, -40), (32, -42), (30, 40), (28, 42), (20, -78), (22, -80), (20, 78), (18, 80)]:
        trees.append([x * 100, z * 100])
    half = [t for t in trees if t[0] < CENTER * 100]
    middle = [t for t in trees if t[0] >= CENTER * 100]
    half = [tree_cell(x, z) for x, z in half]
    middle = [tree_cell(x, z) for x, z in middle]
    trees = half + [[2 * CENTER * 100 - x, -z] for x, z in half] + middle
    trees = sorted({tuple(t) for t in trees})

    # Mines found by exploring: a jittered grid over blue's half, mirrored.
    # Level 1 near the base, 2 farther, 3 in the contested middle and corners.
    temples = [(36, -50), (36, 50)]
    extra = []
    i = 0
    # Four level-1 mines a short walk from each base.
    for x, z in [(22, -18), (22, 18), (-21, -18), (-21, 18)]:
        extra.append({"kind": KINDS[i % 4], "x": even(x), "z": even(z), "level": 1, "amount": STOCK[1]})
        i += 1
    for gx in range(-44, 47, 18):
        for gz in range(-96, 97, 32):
            x = even(gx + (3 if (gz // 32) % 2 else -3))
            z = even(gz + (4 if (gx // 18) % 2 else -4))
            if math.hypot(x + 3, z) < 24 or any(math.hypot(x - m["x"], z - m["z"]) < 10 for m in extra):
                continue  # Blue's base keeps its own four mines
            if any(math.hypot(x - tx, z - tz) < 10 for tx, tz in temples):
                continue
            if any(math.hypot(x - t[0] / 100, z - t[1] / 100) < 4 for t in trees):
                continue
            far = math.hypot(x + 3, z)
            level = 1 if far < 40 else 2 if far < 70 else 3
            if x > 38:
                level = 3  # Next to the middle wall
            extra.append({"kind": KINDS[i % 4], "x": x, "z": z, "level": level, "amount": STOCK[level]})
            i += 1
    for mine in list(extra):
        x, z = mirror(mine["x"], mine["z"])
        deposits.append(dict(mine))
    for mine in extra:
        x, z = mirror(mine["x"], mine["z"])
        deposits.append({**mine, "x": x, "z": z})

    sites = [{"x": x, "z": z} for x, z in temples] + [dict(zip("xz", mirror(x, z))) for x, z in temples]
    # No tree in the cells of a mine or a temple, nor on a starting unit.
    blocks = [(d["x"], d["z"], 2) for d in deposits] + [(site["x"], site["z"], 2) for site in sites]
    trees = [t for t in trees if not any(covers(x, z, h, t[0] + 0, t[1], 100) for x, z, h in blocks)]
    trees = [t for t in trees if not any(covers(e["x"], e["z"], 0, t[0], t[1], 155) for e in entities)]
    for i, a in enumerate(blocks):
        for b in blocks[i + 1:]:
            assert not covers(a[0], a[1], 4, b[0] * 100, b[1] * 100), (a, b)
    # One neutral temple of each kind (T094). Four kinds cannot be mirrored, so
    # blue's side holds the Celestial and Dragon temples, red's the other two.
    kinds = ["celestial temple", "dragon temple", "elemental temple", "infernal temple"]
    for kind, site in zip(kinds, sites):
        site["kind"] = kind
    return {
        "version": 1,
        "enemy_attack_tick": 1200,
        "fog": True,
        "entities": entities,
        "resources": {"gold": 300, "stone": 300, "metal": 300, "crystal": 300},
        "enemy_resources": {"gold": 300, "stone": 300, "metal": 300, "crystal": 300},
        "deposits": deposits,
        "temple_sites": sites,
        "trees100": [list(t) for t in trees],
    }


def write(data, path):
    rows = lambda items: ",\n".join("    " + json.dumps(item) for item in items)
    text = "{\n"
    for key in ["version", "enemy_attack_tick", "fog"]:
        text += f'  "{key}": {json.dumps(data[key])},\n'
    text += '  "entities": [\n' + rows(data["entities"]) + "\n  ],\n"
    for key in ["resources", "enemy_resources"]:
        text += f'  "{key}": {json.dumps(data[key])},\n'
    text += '  "deposits": [\n' + rows(data["deposits"]) + "\n  ],\n"
    text += '  "temple_sites": [\n' + rows(data["temple_sites"]) + "\n  ],\n"
    text += '  "trees100": ' + json.dumps(data["trees100"]) + "\n}\n"
    open(path, "w").write(text)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    write(scene(), os.path.join(here, "scene.json"))
