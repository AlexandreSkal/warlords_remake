"""Write the Dwarf Eyrie for Unreal (T467): three levels, the work that makes the first, and the work that raises each level
into the next. As export_citadel_wbc2.py.

    blender -b --factory-startup --python-exit-code 1 -P export_eyrie.py -- <light> <work> <WarlordsSpike/SourceArt> [levels, as 23]

<light>: the GLB files and eyrie-N_*.png of make_light.py; <work>: eyrie-going-up.npz and eyrie-level-N-upgrade.npz of
make_going_up.py, both in art/models/dwarves/eyrie/. Level 1 goes to SourceArt/Eyrie, levels 2 and 3 to Eyrie2 and Eyrie3:
the names WarBuildingLook looks for. Everything is moved by site_move.py there. An upgrade shows the pictures of the level
below, its own, and those of level 1 for timber and crane. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: 10 x 7.2 m on the 5 x 3 cells of 2 m of the rules.
"""
import json
import os
import shutil
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "eyrie")]
import building_fbx as fbx
import site_move
import work

LIGHT, WORK, ART = sys.argv[sys.argv.index("--") + 1:][:3]
LEVELS = [int(c) for a in sys.argv[sys.argv.index("--") + 4:] for c in a] or [1, 2, 3]
SIDE = 7


def called(level):
    return f"Eyrie{level if level > 1 else ''}"


def hulls(name, t, level):
    """The crag in two, each nest, the hood, and the stones and boulders at the foot by direction."""
    p = t[..., :3].reshape(-1, 3)
    x, y, z = p.T
    first, second = work.NEST + (0, 0, 1.6 * (level > 1)), work.NEST_2
    nest = (np.hypot(x - first[0], y - first[1]) < 2.75) & (z > first[2] - .75) & (z < first[2] + 1.6)
    ledge = (level == 3) & (np.hypot(x - second[0], y - second[1]) < 2.2) & (z > second[2] - .7) & (z < second[2] + 1.5) & ~nest
    hood = (level == 3) & (z > 4.4) & (y > 1.2) & ~nest & ~ledge
    rock = ~(nest | ledge | hood)
    foot = rock & (np.hypot(x - work.HOME[0], y - work.HOME[1]) > 3.4) & (z < 1.7)
    side = ((np.arctan2(y - work.HOME[1], x - work.HOME[0]) / (2 * np.pi) * 8 + .5).astype(int)) % 8
    crag = rock & ~foot
    return fbx.wrapped(name, [p[crag & (z < 3)], p[crag & (z > 2.4)], p[nest], p[ledge], p[hood], *(p[foot & (side == i)] for i in range(8))])


def upgrade(level, folder, light):
    """The work from the level below; for building.json."""
    works, data, pic = fbx.site(os.path.join(WORK, f"eyrie-level-{level}-upgrade.npz"), SIDE, sets=True)
    uses = [called(level - 1), called(level), called(1)]  # work.OLD, NEW and SITE
    names = sorted(set(uses))
    slot = np.array([names.index(n) for n in uses])[pic]
    mesh = f"SM_{called(level)}Raise"
    fbx.write(folder, mesh, [fbx.to_object(mesh, works, 1, [bpy.data.materials.get(n) or bpy.data.materials.new(n) for n in names], slot, extra=data), *hulls(mesh, light, level)])
    print("EXPORT", mesh, len(works), "triangles,", {n: int((slot == i).sum()) for i, n in enumerate(names)})
    return {"triangles": len(works), "pictures": names, "move": site_move.code(level).strip().split("\n")}


for level in LEVELS:
    name = called(level)
    folder = os.path.join(ART, name)
    os.makedirs(folder, exist_ok=True)
    fbx.fresh()
    light, mark = fbx.finished(os.path.join(LIGHT, "eyrie-light.glb" if level == 1 else f"eyrie-level-{level}-light.glb"), SIDE)
    paint = [bpy.data.materials.new(name)]
    shapes = hulls(f"SM_{name}", light, level)
    fbx.write(folder, f"SM_{name}", [fbx.to_object(f"SM_{name}", light, 1, paint, extra=(mark,)), *shapes])
    # side: as for the tower, measured on the stripes of the four stones: usual brightness .089, colour (.029, .084, .285).
    info = {"scale": 1, "triangles": len(light), "site": level == 1, "side": {"kind": SIDE, "worn": .089, "share": .46, "pure": .60}, "flags": False}
    if level == 1:
        works, data = fbx.site(os.path.join(WORK, "eyrie-going-up.npz"), SIDE)
        fbx.write(folder, f"SM_{name}Site", [fbx.to_object(f"SM_{name}Site", works, 1, paint, extra=data), *hulls(f"SM_{name}Site", light, level)])
        info.update(siteTriangles=len(works), move=site_move.code().strip().split("\n"))
    else:
        info["raise"] = upgrade(level, folder, light)
    for kind in ("color", "normal", "orm"):
        shutil.copy(os.path.join(LIGHT, f"eyrie-{level}_{kind}.png"), os.path.join(folder, f"T_{name}_{kind}.png"))
    json.dump(info, open(os.path.join(folder, "building.json"), "w"), indent=1)
    p = light[..., :3].reshape(-1, 3)
    print("EXPORT", name, len(light), "triangles,", int((mark[:, 0, 0] == SIDE).sum()), "of the side,", len(shapes), "shapes,", p.min(0).round(2), p.max(0).round(2), info.get("siteTriangles", ""))
