#!/usr/bin/env python3
"""Writes scene.json: the 216x216 prototype map (T093).

The map runs from x=-54 to x=162 and z=-108 to z=108, in world units. Blue
keeps its base near the origin; red mirrors it through the map centre
(54, 0), so every mine, tree and temple site has a twin at (108-x, -z).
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
    x, z = mirror(-6, -3)
    entities += [{"id": 6, "type": "palace", "tick": 1, "x": -6, "z": -3, "team": 1},
                 {"id": 7, "type": "palace", "tick": 1, "x": x, "z": z, "team": 2}]

    # The four level-2 mines of each base, blue first, in the same kind order.
    base = [("gold", -5, 0), ("stone", -3, -4), ("metal", 0, 5), ("crystal", 5, 3)]
    deposits = [{"kind": k, "x": x, "z": z, "level": 2, "amount": STOCK[2]} for k, x, z in base]
    for k, x, z in base:
        mx, mz = mirror(x, z)
        deposits.append({"kind": k, "x": mx, "z": mz, "level": 2, "amount": STOCK[2]})

    # Trees: the old blue-side groves, a wall across the middle with three
    # gates (centre and both flanks), and their mirror images.
    old = json.load(open(os.path.join(os.path.dirname(__file__), "scene.json")))["trees100"]
    trees = [t for t in old if t[0] <= 2400]
    for z in range(-104, 105, 2):
        if abs(z) <= 10 or 52 <= abs(z) <= 64:
            continue  # Gates
        trees.append([CENTER * 100 + (37 if (z // 2) % 2 else -37), z * 100])
    for x, z in [(30, -40), (32, -42), (30, 40), (28, 42), (20, -78), (22, -80), (20, 78), (18, 80)]:
        trees.append([x * 100, z * 100])
    half = [t for t in trees if t[0] < CENTER * 100]
    middle = [t for t in trees if t[0] >= CENTER * 100]
    trees = half + [[2 * CENTER * 100 - x, -z] for x, z in half] + middle
    trees = sorted({tuple(t) for t in trees})

    # Mines found by exploring: a jittered grid over blue's half, mirrored.
    # Level 1 near the base, 2 farther, 3 in the contested middle and corners.
    temples = [(36, -50), (36, 50)]
    extra = []
    i = 0
    # Four level-1 mines a short walk from each base.
    for x, z in [(22, -18), (22, 18), (-21, -18), (-21, 18)]:
        extra.append({"kind": KINDS[i % 4], "x": x, "z": z, "level": 1, "amount": STOCK[1]})
        i += 1
    for gx in range(-44, 47, 18):
        for gz in range(-96, 97, 32):
            x = gx + (3 if (gz // 32) % 2 else -3)
            z = gz + (4 if (gx // 18) % 2 else -4)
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
    # One neutral temple of each kind (T094). Four kinds cannot be mirrored, so
    # blue's side holds the Celestial and Dragon temples, red's the other two.
    kinds = ["celestial temple", "dragon temple", "elemental temple", "infernal temple"]
    for index, (kind, site) in enumerate(zip(kinds, sites)):
        entities.append({"id": 8 + index, "type": kind, "tick": 1, **site, "team": 0})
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
