"""The light Citadel and its stages as GLB (T318).

    blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <pictures of light_bake.py> <out dir> <light|stage-1|stage-2>

Writes citadel-<name>.glb: one mesh, one material. The vertex colour (Tone) holds the shade of the large
shapes on each other; it is not on the picture, because the stages use the same one.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import light_shape
import render

TEX, OUT, NAME = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
m = light_shape.finished() if NAME == "light" else light_shape.stage(int(NAME[-1]))
co, no, uv, tone, _, kind = m.arrays()
out = np.array([.22 if k == "roof" else .05 for k in kind])  # Rows of slates do not shade each other.
set_in = np.array([k in ("door", "light") for k in kind])
n = len(co)
row = np.concatenate([co.reshape(-1, 3).round(4), no.reshape(-1, 3).round(3), uv.reshape(-1, 2).round(6), np.repeat(tone, 4)[:, None], np.repeat(out, 4)[:, None], np.repeat(set_in, 4)[:, None]], 1)
keys, back = np.unique(row, axis=0, return_inverse=True)
back = back.reshape(n, 4)
P, N, UV, T, OFF, SET = keys[:, :3], keys[:, 3:6], keys[:, 6:8], keys[:, 8], keys[:, 9], keys[:, 10]
# Corners that fall together make a triangle.
place = np.unique(P, axis=0, return_inverse=True)[1].reshape(-1)
faces = []
for q in back:
    f = [v for i, v in enumerate(q) if place[v] != place[q[i - 1]]]
    if len(f) > 2:
        faces.append(f)

# Shade: how much sky a corner sees, up to 3.5 m around.
tree = BVHTree.FromPolygons([tuple(p) for p in P], faces)
k = np.arange(40) + .5
z, turn = np.sqrt(1 - k / 40), k * math.pi * (1 + 5 ** .5)
rays = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
middle = np.zeros_like(P)  # Start a little inside the face: corners sit on their neighbours.
count = np.zeros(len(P))
for f in faces:
    middle[f] += P[f].mean(0)
    count[f] += 1
middle /= np.maximum(count, 1)[:, None]
shade = np.ones(len(P))
for i in range(len(P)):
    d = N[i]
    x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    start = Vector(P[i] * .94 + middle[i] * .06 + d * OFF[i])
    near = 0
    for r in rays @ np.stack([x, y, d]):
        hit = tree.ray_cast(start, Vector(r), 3.5)
        near += 0 if hit[0] is None else (1 - hit[3] / 3.5) ** .7
    shade[i] = 1 - .68 * max(0, near / len(rays) - .12)
shade = np.where(SET > 0, np.maximum(shade, .9), shade)
T = np.clip(T * shade, 0, 1)

me = bpy.data.meshes.new("citadel-" + NAME)
me.from_pydata(P.tolist(), [], faces, shade_flat=False)
flat = np.concatenate(faces)
me.uv_layers.new(name="UVMap").uv.foreach_set("vector", UV[flat].astype(np.float32).ravel())
c = me.color_attributes.new("Tone", "BYTE_COLOR", "POINT")
c.data.foreach_set("color", np.concatenate([np.repeat(T[:, None], 3, 1), np.ones((len(T), 1))], 1).astype(np.float32).ravel())
me.materials.append(render.material(TEX, 1.6))
me.normals_split_custom_set_from_vertices(N.tolist())
if me.validate():
    raise SystemExit("bad faces")
o = bpy.data.objects.new("citadel-" + NAME, me)
bpy.context.collection.objects.link(o)
o.select_set(True)
bpy.context.view_layer.objects.active = o
path = os.path.join(OUT, f"citadel-fortress-{NAME}.glb")
bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=88)
me.calc_loop_triangles()
print("STATS", json.dumps({"model": NAME, "triangles": len(me.loop_triangles), "vertices": len(P), "size": [round(v, 2) for v in o.dimensions], "MB": os.path.getsize(path) >> 20}))
