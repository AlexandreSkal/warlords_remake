"""Model the grass tufts of the terrain look study (T146).

  blender -b --python grass_tufts.py -- out_dir

Real blades, no alpha cards: at the RTS distance one screen pixel is
about 2 cm, so blades are wider than in nature or they shimmer.
UV: u = a random number per blade (colour and wind phase), v = height
along the blade (0 root, 1 tip). Normals lean up, so a tuft takes the
light of the ground it stands on.
"""
import math
import os
import random
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
# name: blades, tuft radius, blade height range, width, lean (cm)
KINDS = {
    "grass_short": (46, 34, (9, 20), 2.0, 9),
    "grass_mid": (40, 30, (17, 34), 2.2, 15),
    "grass_tall": (26, 18, (34, 62), 2.4, 26),
}
ROWS = 3


def tuft(name, blades, radius, heights, width, lean, seed):
    rng = random.Random(seed)
    verts, faces, uvs, normals = [], [], [], []
    for _ in range(blades):
        a, d = rng.uniform(0, math.tau), radius * math.sqrt(rng.random())
        x, y = d * math.cos(a), d * math.sin(a)
        tall = rng.uniform(*heights) * (1 - 0.35 * d / radius)
        out_a = a + rng.uniform(-1.1, 1.1)
        face = out_a + math.pi / 2 + rng.uniform(-0.6, 0.6)
        bend = lean * rng.uniform(0.4, 1.2)
        u = rng.random()
        first = len(verts)
        for r in range(ROWS + 1):
            t = r / ROWS
            half = width / 2 * (1 - t) ** 0.6 if r < ROWS else 0
            px, py = x + math.cos(out_a) * bend * t * t, y + math.sin(out_a) * bend * t * t
            for side in ((-1, 1) if r < ROWS else (0,)):
                verts.append((px + side * half * math.cos(face), py + side * half * math.sin(face), tall * t - 2 * (r == 0)))
                uvs.append((u, t))
                n = (math.cos(out_a) * 0.35, math.sin(out_a) * 0.35, 1.0)
                k = math.sqrt(sum(c * c for c in n))
                normals.append(tuple(c / k for c in n))
        for r in range(ROWS - 1):
            i = first + 2 * r
            faces.append((i, i + 1, i + 3, i + 2))
        i = first + 2 * (ROWS - 1)
        faces.append((i, i + 1, i + 2))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        layer.data[loop.index].uv = uvs[loop.vertex_index]
    mesh.materials.append(bpy.data.materials.new("grass"))
    mesh.normals_split_custom_set_from_vertices(normals)
    return bpy.data.objects.new(name, mesh)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "METRIC"
bpy.context.scene.unit_settings.scale_length = 0.01
for i, (name, spec) in enumerate(KINDS.items()):
    o = tuft(name, *spec, seed=20 + i)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, name + ".fbx"), use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_NONE", axis_forward="-Y", axis_up="Z",
                             mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    print(f"tuft {name}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangles")
