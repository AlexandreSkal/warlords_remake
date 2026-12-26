"""Write the Dwarf Foundry for Unreal (T450): the finished building and the work that makes it. As export_armory.py.

    blender -b --factory-startup --python-exit-code 1 -P export_foundry.py -- <foundry-light.glb> <foundry-going-up.npz> <foundry_*.png of make_light.py> <WarlordsSpike/SourceArt/Foundry>

SM_Foundry.fbx is the approved light model, SM_FoundrySite.fbx every piece of art/models/dwarves/foundry/going_up.py at its
place, moved by site_move.py there. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: 14 x 13 m on the 7 x 6 cells of 2 m of the rules.
"""
import json
import os
import shutil
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "foundry")]
import building_fbx as fbx
import going_up as up
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "Foundry", 7
os.makedirs(OUT, exist_ok=True)


def slanted(mid, u, v, z, top=None):
    """A box along the axes of the wheel, up.U and up.V. u, v, z: from and to; top: u and v of the upper face, when smaller."""
    at = lambda a, b, h: tuple(mid[:2] + a * up.U[:2] + b * up.V[:2]) + (h,)  # noqa: E731
    corners = lambda a, b, h: [at(a[0], b[0], h), at(a[1], b[0], h), at(a[1], b[1], h), at(a[0], b[1], h)]  # noqa: E731
    return corners(u, v, z[0]) + corners(*(top or (u, v)), z[1])


def hulls(name):
    """Drum and dome; the crag in four; arch, wheel with its post; saw: four posts, beams and blade."""
    x, y = up.D[:2]
    shapes = [fbx.round_shape(x, y, (0, 3.55), (5, 3.4)), fbx.round_shape(x, y, (5, 2.95), (8.2, 1.1))]
    shapes += [fbx.round_shape(*rock) for rock in ((.7, 2.95, (0, 2.45), (7.3, .8)), (2.5, 1.7, (0, 2.0), (4.4, 1.2)), (1.0, -1.4, (0, 1.6), (3.2, 1.0)))]
    shapes += [fbx.round_shape(.1, -3.4, (0, .85), (4.0, .6), 8), slanted(up.G, (-.9, .4), (-1.8, 1.7), (0, 4.1))]
    shapes += [slanted(up.C, (-.9, .72), (-3.0, 3.0), (2.5, 7.6), ((-.9, .72), (-2.0, 2.0))), slanted((-1.2, -5.7), (-.4, .4), (-.4, .4), (0, 4.4))]
    shapes += [slanted(post, (-.35, .35), (-.35, .35), (0, 4.4)) for post in ((3.4, 6.45), (2.6, 5.5), (6.6, 4.05), (5.85, 3.05))]
    shapes += [slanted(up.B, (-2.0, 3.4), (-.9, .9), (2.9, 4.5)), slanted(up.B, (-2.36, 2.36), (-.15, .15), (2.0, 6.7), ((-1, 1), (-.15, .15)))]
    return fbx.hulls(name, shapes, 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm"):
    shutil.copy(os.path.join(PICTURES, f"foundry_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: as for the tower, measured on the ring of the dome: its usual brightness is .093, its colour (.036, .092, .258).
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "worn": .093, "share": .46, "pure": .60}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum())],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "low": low.round(2).tolist(), "high": high.round(2).tolist(), "last start": float(data[0][:, 0].max())}))
