"""Write the Dwarf Mortar for Unreal (T489): the finished machine and the work that makes it. As export_workshop.py.

    blender -b --factory-startup --python-exit-code 1 -P export_mortar.py -- <mortar-light.glb> <mortar-going-up.npz> <mortar_*.png of make_light.py> <WarlordsSpike/SourceArt/Mortar>

SM_Mortar.fbx is the approved light model, SM_MortarSite.fbx every piece of art/models/dwarves/mortar/going_up.py at its
place, moved by site_move.py there. The texture coordinates are those told in export_tower.py. `glow` is the coals under the grate.
The art is in the metres of the game: 6.4 x 6.4 m, askew, on the 4 x 3 cells of 2 m of the rules.
"""
import json
import os
import shutil
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "mortar")]
import building_fbx as fbx
import going_up as up
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "Mortar", 7
os.makedirs(OUT, exist_ok=True)


def along(u, v, z, top=None):
    """A box along the beams. u, v, z: from and to; top: u and v of its upper face, when it is smaller."""
    ring = lambda u, v, h: [tuple(up.at(a, b, h)) for a, b in ((u[0], v[0]), (u[0], v[1]), (u[1], v[1]), (u[1], v[0]))]  # noqa: E731
    return ring(u, v, z[0]) + ring(*(top or (u, v)), z[1])


def hulls(name):
    """Bowl, barrel and mouth; the two beams; bracket and axle on both sides; furnace and hoses."""
    x, y = up.TIP[:2]
    shapes = [fbx.round_shape(x, y, (.45, 1.0), (1.7, 1.7)), fbx.round_shape(x, y, (1.7, 1.7), (3.7, 1.55)), fbx.round_shape(x, y, (3.7, 1.55), (5.25, 1.1))]
    for s in (-1, 1):
        side = lambda a, b: (min(s * a, s * b), max(s * a, s * b))  # noqa: E731, B023
        shapes += [along((0, 5.3), side(1.05, 1.85), (0, 1.12)), along((.95, 2.35), side(1.25, 2.15), (0, 2.9))]
        shapes += [along((3.45, 4.95), side(.7, 1.27), (0, 2.5), ((3.45, 4.95), side(.7, .95)))]
    shapes.append(along((3.36, 5.35), (-.8, .8), (0, 2.45), ((3.36, 5.05), (-.8, .8))))
    return fbx.hulls(name, shapes, 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE, hung=site_move.HUNG)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm", "glow"):
    shutil.copy(os.path.join(PICTURES, f"mortar_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: as for the tower, measured on the blue of the band of the barrel: its usual brightness is .098, its colour (.037, .098, .266).
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "also": [site_move.HUNG], "worn": .098, "share": .46, "pure": .60}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), *(int((data[3][:, 0, 0] == k).sum()) for k in (SIDE, site_move.HUNG))],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "low": low.round(2).tolist(), "high": high.round(2).tolist(), "last start": float(data[0][:, 0].max())}))
