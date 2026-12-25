"""Write the Dwarf Armory for Unreal (T402): the finished building and the work that makes it. As export_tower.py.

    blender -b --factory-startup --python-exit-code 1 -P export_armory.py -- <armory-light.glb> <armory-going-up.npz> <armory_*.png of make_light.py> <WarlordsSpike/SourceArt/Armory>

SM_Armory.fbx is the approved light model, SM_ArmorySite.fbx every piece of art/models/dwarves/armory/going_up.py at its
place, moved by site_move.py there. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: 11 m wide on the 6 x 6 cells of 2 m of the rules.
"""
import json
import math
import os
import shutil
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "armory")]
import building_fbx as fbx
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "Armory", 7
os.makedirs(OUT, exist_ok=True)


def round_shape(x, y, low, high, n=12):
    """low, high: height and radius."""
    return [(x + r * math.sin(a), y - r * math.cos(a), z) for z, r in (low, high) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]


def box(low, high, top=None):
    """top: x and y of the upper face, when it is smaller."""
    (x0, y0, z0), (x1, y1, z1) = low, high
    u0, v0, u1, v1 = top or (x0, y0, x1, y1)
    return [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]


def hulls(name):
    """Skirt, wall and dome; four pillars and four turrets; three buttresses, gate, ramp and the racks."""
    shapes = [round_shape(0, 0, (0, 4.75), (2.2, 4.0)), round_shape(0, 0, (2.2, 3.95), (8.95, 3.3)), round_shape(0, 0, (8.95, 3.1), (11.9, 1.0))]
    shapes += [round_shape(3.13 * x, 3.13 * y, (0, 1.36), (6.6, .85), 8) for x in (-1, 1) for y in (-1, 1)]
    shapes += [round_shape(x, y, (6, .2), (11.7, .8), 8) for x, y in ((0, -3.1), (3.1, 0), (0, 3.1), (-3.1, 0))]
    shapes += [box((3.2, -1.06, 0), (5.48, 1.06, 2.7), (3.2, -.5, 4.0, .5)), box((-5.48, -1.06, 0), (-3.2, 1.06, 2.7), (-4.0, -.5, -3.2, .5)), box((-1.06, 3.2, 0), (1.06, 5.5, 2.7), (-.5, 3.2, .5, 4.0))]
    shapes += [box((-1.28, -4.88, 0), (1.28, -3.5, 3.55)), box((-1.17, -6.15, 0), (1.17, -4.45, .95), (-1.17, -4.6, 1.17, -4.45))]
    shapes += [box((x, -5.47, 0), (x + 2, -4.63, 2.3)) for x in (-4.05, 2.05)]
    return fbx.hulls(name, shapes, 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm"):
    shutil.copy(os.path.join(PICTURES, f"armory_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: as for the tower, measured on the door frame: its usual brightness is .091, its colour (.041, .099, .262).
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "worn": .091, "share": .46, "pure": .60}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum())],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "low": low.round(2).tolist(), "high": high.round(2).tolist(), "last start": float(data[0][:, 0].max())}))
