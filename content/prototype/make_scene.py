#!/usr/bin/env python3
"""Writes scene.json: the 216x216 prototype map (T093).

The map runs from x=-54 to x=162 and z=-108 to z=108, in world units. Blue
keeps its base near the origin; red mirrors it through the map centre
(54, 0), so every mine, tree and temple site has a twin at (108-x, -z).

Everything that blocks stands on the map grid (T106): cells of 2 world units
with edges on even coordinates. A tree fills one cell, so its center has odd
coordinates; a mine or a temple fills two by two, so its center is even.
Hills (T107): rectangles of cells raised to middle (1) or high (2) ground,
joined to the ground below by ramps. A ramp rises one level toward "up"; any
other change of height is a cliff. Hills stay away from the start areas, and
no mine, temple or tree stands on a ramp, at its ends or across a cliff.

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


# Blue's hills; red's are their mirror images. Boxes are x0, z0, x1, z1.
HILLS = [
    # A: a middle plateau over the centre gate with a high top.
    ((28, 8, 42, 22), 1), ((34, 14, 40, 20), 2),
    # B: a long middle ridge on the south flank.
    ((-4, -54, 16, -44), 1),
    # C: a middle hill with a high top on the north flank.
    ((-10, 42, 10, 56), 1), ((-4, 46, 4, 52), 2),
]
# Box, level at the low end, the way it rises.
RAMPS = [
    ((30, 22, 34, 26), 0, "-z"), ((34, 10, 38, 14), 1, "+z"),
    ((4, -44, 8, -40), 0, "-z"), ((4, -58, 8, -54), 0, "+z"),
    ((-2, 38, 2, 42), 0, "+z"), ((-8, 48, -4, 52), 1, "+x"),
]
FLIP = {"+x": "-x", "-x": "+x", "+z": "-z", "-z": "+z"}


def mirror_box(box):
    x0, z0, x1, z1 = box
    return (2 * CENTER - x1, -z1, 2 * CENTER - x0, -z0)


def ground():
    """The raised boxes and ramps of both sides, as scene rows."""
    hills = HILLS + [(mirror_box(b), level) for b, level in HILLS]
    ramps = RAMPS + [(mirror_box(b), level, FLIP[up]) for b, level, up in RAMPS]
    rows = lambda box: dict(zip(["x0", "z0", "x1", "z1"], box))
    return ([{**rows(b), "level": level} for b, level in hills],
            [{**rows(b), "level": level, "up": up} for b, level, up in ramps])


def raised(x, z, margin=0):
    """The point (world units) is within margin of a hill or a ramp, or of
    the ground in front of a ramp's ends."""
    def near(box, grow_x=0, grow_z=0):
        x0, z0, x1, z1 = box
        return x0 - margin - grow_x < x < x1 + margin + grow_x and z0 - margin - grow_z < z < z1 + margin + grow_z
    hills, ramps = ground()
    if any(near((h["x0"], h["z0"], h["x1"], h["z1"])) for h in hills):
        return True
    return any(near((r["x0"], r["z0"], r["x1"], r["z1"]), 4 * ("x" in r["up"]), 4 * ("z" in r["up"]))
               for r in ramps)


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
    # No tree on a hill's edge, a ramp or in front of one (T107); mines and
    # temples keep a cell clear of any hill.
    hills, ramps = ground()
    trees = [t for t in trees if not raised(t[0] / 100, t[1] / 100, 1)]
    for x, z, h in blocks:
        assert not raised(x, z, h + 2), (x, z)
    for e in entities:
        assert not raised(e["x"], e["z"], 20), e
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
        "ground": hills,
        "ramps": ramps,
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
    text += '  "trees100": ' + json.dumps(data["trees100"]) + ",\n"
    text += '  "ground": [\n' + rows(data["ground"]) + "\n  ],\n"
    text += '  "ramps": [\n' + rows(data["ramps"]) + "\n  ]\n}\n"
    open(path, "w").write(text)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    write(scene(), os.path.join(here, "scene.json"))
