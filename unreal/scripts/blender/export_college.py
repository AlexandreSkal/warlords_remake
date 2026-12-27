"""Write the Dwarf College for Unreal (T503): the finished building and the work that makes it. As export_workshop.py.

    blender -b --factory-startup --python-exit-code 1 -P export_college.py -- <college-light.glb> <college-going-up.npz> <college_*.png of make_light.py> <WarlordsSpike/SourceArt/College>

SM_College.fbx is the approved light model, SM_CollegeSite.fbx every piece of art/models/dwarves/college/going_up.py at its
place, moved by site_move.py there. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: a tower of 6.3 x 6.3 m, 14.2 m high, on the 4 x 4 cells of 2 m of the rules, without their corners.
"""
import json
import os
import shutil
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "college")]
import building_fbx as fbx
import going_up as up
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "College", 7
os.makedirs(OUT, exist_ok=True)


def gate():
    """The arch of the door and its sill: a box that looks away from the axis of the tower."""
    ring = lambda near, far, half, z: [tuple(up.polar(up.DOOR, r, z) + up.polar(up.DOOR + 90, s)) for r, s in ((far, -half), (far, half), (near, half), (near, -half))]  # noqa: E731
    return ring(1.2, 2.55, 1.44, 0) + ring(1.0, 2.2, 1.0, 2.95)


def hulls(name):
    """The slabs at the foot, the wall, the collar, the shaft and its dome, the door, four turrets with theirs. The low rails stop nobody."""
    axis = ((0, 2.95), (1.42, 2.35)), ((1.42, 2.15), (5.7, 1.55)), ((5.7, 1.55), (8.6, 2.75)), ((8.6, 1.52), (12.57, 1.52)), ((12.57, 1.5), (14.2, .4))
    shapes = [fbx.round_shape(0, 0, low, high) for low, high in axis] + [gate()]
    for deg in (0, 90, 180, 270):
        x, y = up.polar(deg, up.RING)[:2]
        shapes += [fbx.round_shape(x, y, (8.2, up.SMALL_R), (10.55, up.SMALL_R), 8), fbx.round_shape(x, y, (10.55, up.SMALL_R), (11.73, .15), 8)]
    return fbx.hulls(name, shapes, 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm"):
    shutil.copy(os.path.join(PICTURES, f"college_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: as for the tower, measured on the stones of the door arch: their usual brightness is .125, their colour (.040, .126, .350).
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "worn": .125, "share": .46, "pure": .60}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum())],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "low": low.round(2).tolist(), "high": high.round(2).tolist(), "last start": float(data[0][:, 0].max())}))
