"""Write the Dwarf Workshop for Unreal (T457): the finished building and the work that makes it. As export_armory.py.

    blender -b --factory-startup --python-exit-code 1 -P export_workshop.py -- <workshop-light.glb> <workshop-going-up.npz> <workshop_*.png of make_light.py> <WarlordsSpike/SourceArt/Workshop>

SM_Workshop.fbx is the approved light model, SM_WorkshopSite.fbx every piece of art/models/dwarves/workshop/going_up.py at its
place, moved by site_move.py there. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: 8.4 x 8.4 m on the 5 x 4 cells of 2 m of the rules.
"""
import json
import math
import os
import shutil
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "workshop")]
import building_fbx as fbx
import going_up as up
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "Workshop", 7
os.makedirs(OUT, exist_ok=True)


def out_from(deg, far, half, z, top=None):
    """A box that looks away from the middle of the drum. far, half, z: distance, half its width, height; top: far of its upper face."""
    a = math.radians(deg)
    at = lambda f, s, h: (up.D[0] + math.sin(a) * f + math.cos(a) * s, up.D[1] - math.cos(a) * f + math.sin(a) * s, h)  # noqa: E731
    ring = lambda f, h: [at(f[1], -half, h), at(f[1], half, h), at(f[0], half, h), at(f[0], -half, h)]  # noqa: E731
    return ring(far, z[0]) + ring(top or far, z[1])


def hulls(name):
    """Drum and dome; two chimneys with their mouths; ramp, door and window; the three racks."""
    x, y = up.D[:2]
    shapes = [fbx.round_shape(x, y, (0, 3.35), (4.8, 3.1)), fbx.round_shape(x, y, (4.8, 2.9), (7.0, 1.3))]
    shapes += [fbx.round_shape(*axis[:2], (0, .86), (9.1, .7), 8) for axis in up.AXIS]
    shapes += [out_from(up.DOOR, (2.6, 5.05), 1.22, (0, 1.15), (2.6, 3.2)), out_from(up.DOOR, (2.4, 3.6), 1.75, (0, 4.0)), out_from(up.WINDOW, (2.4, 3.5), 1.4, (1.0, 3.5))]
    shapes += [fbx.box((-1.35, -3.6, 0), (.05, -3.35, 2.2)), fbx.box((3.2, -.85, 0), (4.6, -.6, 2.2))]
    shapes.append([(px, py, z) for z in (0, 2.2) for px, py in ((.88, -4.54), (1.12, -4.46), (.60, -3.28), (.36, -3.36))])
    return fbx.hulls(name, shapes, 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm"):
    shutil.copy(os.path.join(PICTURES, f"workshop_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: as for the tower, measured on the bands of the chimneys: their usual brightness is .083, their colour (.040, .080, .231).
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "worn": .083, "share": .46, "pure": .60}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum())],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "low": low.round(2).tolist(), "high": high.round(2).tolist(), "last start": float(data[0][:, 0].max())}))
