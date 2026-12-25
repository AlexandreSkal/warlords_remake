"""Write the Dwarven Tower for Unreal (T380): the finished tower and the work that makes it.

    blender -b --factory-startup --python-exit-code 1 -P export_tower.py -- <tower-dwarf-light.glb> <tower-going-up.npz> <tower_*.png of make_light.py> <WarlordsSpike/SourceArt/DwarvenTower>

SM_DwarvenTower.fbx is the approved light model, SM_DwarvenTowerSite.fbx every piece of art/models/dwarves/tower-dwarf/
going_up.py at its place. What a piece does and when is in its texture coordinates; the movement is site_move.py there:
  1 start, end   2 path x, y   3 path z, duration (negative: it does not leave the way it came)
  4 kind (going_up.KINDS; 7: still, in the colour of the side), shade      In the finished tower this last pair is number 1.
The art is in the metres of the game: 5 m wide on the 3 x 3 cells of 2 m of the rules.
"""
import json
import math
import os
import shutil
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "tower-dwarf")]
import building_fbx as fbx
import going_up as up
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "DwarvenTower", 7
# Height and radius of the simple shapes: wall, lower crown, wall between, upper crown, dome.
HULLS = [((0, 2.15), (2.9, 2.15)), ((2.9, 2.5), (3.8, 2.5)), ((3.8, 2.1), (6.9, 1.95)), ((6.9, 2.3), (7.8, 2.3)), ((7.8, 1.9), (11.4, .9))]
os.makedirs(OUT, exist_ok=True)


def hulls(name):
    turn = np.linspace(0, 2 * math.pi, 13)[:-1]
    return fbx.hulls(name, [[(r * math.sin(a), -r * math.cos(a), z) for z, r in ends for a in turn] for ends in HULLS], 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm"):
    shutil.copy(os.path.join(PICTURES, f"tower_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: share and pure (0 is grey) make of the blue of side 1 the approved blue; worn is the usual brightness of it on the picture.
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "worn": .068, "share": .36, "pure": .55}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum())],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "size": (high - low).round(2).tolist(), "last start": float(data[0][:, 0].max())}))
