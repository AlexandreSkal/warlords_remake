"""Write the Dwarf Brewery for Unreal (T496): the finished building and the work that makes it. As export_workshop.py.

    blender -b --factory-startup --python-exit-code 1 -P export_brewery.py -- <brewery-light.glb> <brewery-going-up.npz> <brewery_*.png of make_light.py> <WarlordsSpike/SourceArt/Brewery>

SM_Brewery.fbx is the approved light model, SM_BrewerySite.fbx every piece of art/models/dwarves/brewery/going_up.py at its
place, moved by site_move.py there. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: 11.7 x 11.9 m on the 7 x 5 cells of 2 m of the rules.
"""
import json
import os
import shutil
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "brewery")]
import building_fbx as fbx
import going_up as up
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "Brewery", 7
os.makedirs(OUT, exist_ok=True)


def gate():
    """The arch of the door and its sill: a box that looks away from the middle of the hall."""
    ring = lambda near, far, half, z: [tuple(up.polar(up.DOOR, r, z) + (up.polar(up.DOOR + 90, s) - up.D)) for r, s in ((far, -half), (far, half), (near, half), (near, -half))]  # noqa: E731
    return ring(3.2, 6.05, 1.62, 0) + ring(3.2, 5.05, 1.25, 2.88)


def hulls(name):
    """Hall and its two roofs, tower and its roof, turret with the ball, the door, both barrels. The thin rail stops nobody."""
    x, y = up.D[:2]
    u, v = up.TOWER[:2]
    shapes = [fbx.round_shape(x, y, (0, 5.5), (1.5, 5.05), 16), fbx.round_shape(x, y, (1.5, 5.05), (3.0, 4.25), 16), fbx.round_shape(x, y, (3.0, 4.2), (4.4, 2.85)), fbx.round_shape(x, y, (4.4, 2.6), (6.2, .3))]
    shapes += [fbx.round_shape(u, v, (0, 1.57), (4.3, 1.5)), fbx.round_shape(u, v, (4.3, 1.7), (6.85, .2)), fbx.round_shape(*up.TURRET[:2], (0, .54), (4.4, .5), 8)]
    shapes += [gate(), *(fbx.round_shape(a, b, (0, .5), (.96, .45), 8) for a, b in ((-2.59, -5.63), (-1.43, -5.91)))]
    return fbx.hulls(name, shapes, 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm"):
    shutil.copy(os.path.join(PICTURES, f"brewery_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: as for the tower, measured on the stones of the door arch: their usual brightness is .129, their colour (.041, .130, .356).
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "worn": .129, "share": .46, "pure": .60}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum())],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "low": low.round(2).tolist(), "high": high.round(2).tolist(), "last start": float(data[0][:, 0].max())}))
