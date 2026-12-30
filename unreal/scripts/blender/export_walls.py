"""Write the walls for Unreal (T592): the pieces of art/models/common/walls/make_light.py, one FBX for each.

    blender -b --factory-startup --python-exit-code 1 -P export_walls.py -- <folder of make_light.py> <WarlordsSpike/SourceArt/Walls>

SM_Stone<Piece>.fbx, SM_Wood<Piece>.fbx and SM_Bone<Piece>.fbx (<Piece>Site: with what stands there only while it is built), in cm of the art,
which the match shows at half. Texture coordinates: 0 the picture, 1 the hours of the part (start, end), 2 its shade.
SM_StoneFire.fbx is the fire of the brazier, upright cards as those of export_mine.py.
The pieces were made along X with their front at -Y; here they run along Y with the front at +X.
"""
import json
import os
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import building_fbx as fbx

LIGHT, OUT = (Path(p) for p in sys.argv[sys.argv.index("--") + 1:][:2])
OUT.mkdir(parents=True, exist_ok=True)
FIRE_AT, FIRE_WIDE, FIRE_HIGH, TONGUES = 6.35, .95, 1.25, 7  # metres of the art


def read(path):
    bpy.context.scene.unit_settings.scale_length = 1  # else it comes in centimetres
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.scene.unit_settings.scale_length = .01
    o = next(o for o in bpy.data.objects if o.type == "MESH")
    me, turn = o.data, np.array(o.matrix_world)
    me.calc_loop_triangles()
    loops = np.array([t.loops for t in me.loop_triangles]).ravel()
    corner = np.array([l.vertex_index for l in me.loops])[loops]
    co = np.array([v.co for v in me.vertices])[corner] @ turn[:3, :3].T + turn[:3, 3]
    no = np.array([n.vector for n in me.corner_normals])[loops] @ turn[:3, :3].T
    uv, when = (np.array([v.vector for v in layer.uv])[loops] for layer in me.uv_layers)
    tone = me.color_attributes[0]
    tone = np.array([c.color[0] for c in tone.data])[corner if tone.domain == "POINT" else loops]
    bpy.data.objects.remove(o)
    return np.concatenate([co, no, uv], 1).reshape(-1, 3, 8), when.reshape(-1, 3, 2), np.stack([tone, tone], 1).reshape(-1, 3, 2)


def fire():
    """Each card: its own place in the noise, its height and its width travel in the coordinates."""
    rows, hours, wide = [], [], []
    rnd = np.random.default_rng(592)
    for i in range(TONGUES):
        a, r = i * 2.4, (0 if i == 0 else .3)
        x, y, w, h = r * np.cos(a), r * np.sin(a), FIRE_WIDE * rnd.uniform(.6, 1), FIRE_HIGH * (1 if i == 0 else rnd.uniform(.5, .85))
        corners = [((-.5, 0), (0, 0)), ((.5, 0), (1, 0)), ((.5, 1), (1, 1)), ((-.5, 1), (0, 1))]
        for q in ((0, 1, 2), (0, 2, 3)):
            rows.append([(x + corners[k][0][0] * w, y, FIRE_AT + corners[k][0][1] * h, 0, -1, 0, *corners[k][1]) for k in q])
            hours.append([(i / TONGUES, h)] * 3)
            wide.append([(w, 0)] * 3)
    return np.array(rows), np.array(hours), np.array(wide)


fbx.fresh()
told = {}
for kind in [k for k in ("stone", "wood", "bone") if (LIGHT / k).is_dir()]:  # one wall alone may be written again
    wall = kind.capitalize()
    for file in sorted((LIGHT / kind).glob("*.glb")):
        if file.stem.startswith("Free"):  # of the bone wall, only for the pictures of the Hub
            continue
        name = f"SM_{wall}{file.stem}"
        t, when, tone = read(file)
        fbx.write(str(OUT), name, [fbx.to_object(name, t, 1, [bpy.data.materials.new(wall)], extra=(when, tone))])
        told[name] = len(t)
    for picture in ("color", "normal", "orm"):
        shutil.copy(LIGHT / kind / f"mine_{picture}.png", OUT / f"T_{wall}_{picture}.png")
if (LIGHT / "stone").is_dir():
    t, hours, wide = fire()
    fbx.write(str(OUT), "SM_StoneFire", [fbx.to_object("SM_StoneFire", t, 1, [bpy.data.materials.new("Fire")], extra=(hours, wide))])
    told["SM_StoneFire"] = len(t)
listed = json.loads((OUT / "walls.json").read_text())["triangles"] if (OUT / "walls.json").exists() else {}
(OUT / "walls.json").write_text(json.dumps({"triangles": listed | told}, indent=1))
print("EXPORT", json.dumps(told))
