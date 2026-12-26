"""Write the clay Dwarf Citadel, Original (WBC2), for Unreal (T419): five levels, and the work that makes the first.

    blender -b --factory-startup --python-exit-code 1 -P export_citadel_wbc2.py -- <light> <citadel-going-up.npz> <WarlordsSpike/SourceArt>

<light> has the approved GLB files and the citadel-N_*.png of art/models/dwarves/citadel-wbc2/make_light.py. Level 1 goes to
SourceArt/CitadelWbc2, with every piece of going_up.py there, moved by site_move.py; levels 2 to 5 to SourceArt/Citadel<N>Wbc2,
only finished. The names are those WarBuildingLook looks for. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: 16 m, the 8 x 8 cells of the rules.
"""
import json
import math
import os
import shutil
import sys

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "citadel-wbc2")]
import building_fbx as fbx
import site_move

LIGHT, WORK, ART = sys.argv[sys.argv.index("--") + 1:][:3]
SIDE = 7
MAIN = 4.6  # inside this radius is the main building


def hulls(name, t):
    """The mouse finds the building by these; units go round the cells of the rules. The main building, and what stands
    round it in eight directions: each the hull of its outermost corners."""
    p = t[..., :3].reshape(-1, 3)
    round_ = np.hypot(p[:, 0], p[:, 1])
    where = np.where(round_ < MAIN, 8, (np.arctan2(p[:, 1], p[:, 0]) / math.tau * 8 + .5).astype(int) % 8)
    looks = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float)
    out = []
    for i in range(9):
        q = p[where == i]
        if len(q) < 4 or np.ptp(q[:, 2]) < .4:
            continue
        far = q[np.unique((q @ looks.T).argmax(0))]
        bm = bmesh.new()
        for v in fbx.faced(far) * 100:
            bm.verts.new(v)
        made = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(bm, geom=list({v for v in (*made["geom_interior"], *made["geom_unused"]) if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
        me = bpy.data.meshes.new("hull")
        bm.to_mesh(me)
        bm.free()
        out.append(bpy.data.objects.new(f"UCX_{name}_{len(out):02d}", me))
        bpy.context.scene.collection.objects.link(out[-1])
    return out


for level in range(1, 6):
    name = f"Citadel{level if level > 1 else ''}Wbc2"
    folder = os.path.join(ART, name)
    os.makedirs(folder, exist_ok=True)
    fbx.fresh()
    light, mark = fbx.finished(os.path.join(LIGHT, "citadel-light.glb" if level == 1 else f"citadel-level-{level}-light.glb"), SIDE)
    paint = [bpy.data.materials.new(name)]
    shapes = hulls(f"SM_{name}", light)
    fbx.write(folder, f"SM_{name}", [fbx.to_object(f"SM_{name}", light, 1, paint, extra=(mark,)), *shapes])
    # side: as for the tower, measured on the blue ring and banners: usual brightness .072, colour (.023, .071, .204).
    info = {"scale": 1, "triangles": len(light), "site": level == 1, "side": {"kind": SIDE, "worn": .072, "share": .46, "pure": .60}, "flags": False}
    if level == 1:
        works, data = fbx.site(WORK, SIDE)
        fbx.write(folder, f"SM_{name}Site", [fbx.to_object(f"SM_{name}Site", works, 1, paint, extra=data), *hulls(f"SM_{name}Site", light)])
        info.update(siteTriangles=len(works), move=site_move.code().strip().split("\n"))
    for kind in ("color", "normal", "orm"):
        shutil.copy(os.path.join(LIGHT, f"citadel-{level}_{kind}.png"), os.path.join(folder, f"T_{name}_{kind}.png"))
    json.dump(info, open(os.path.join(folder, "building.json"), "w"), indent=1)
    p = light[..., :3].reshape(-1, 3)
    print("EXPORT", name, len(light), "triangles,", int((mark[:, 0, 0] == SIDE).sum()), "of the side,", len(shapes), "shapes,", p.min(0).round(2), p.max(0).round(2), info.get("siteTriangles", ""))
