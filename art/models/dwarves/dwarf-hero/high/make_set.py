"""The high detail or light pieces of the Dwarf Hero together, in metres, front +X, soles at 0 (T575).

    blender -b --factory-startup -P make_set.py -- <folder of the *-high.glb> <out.glb> [head] [light]

The head band sits on his head; standard and hammer stand beside him, only to see their size;
`head` leaves them out. `light` takes the *-light.glb (T579).
"""
import math
import sys

import bpy
from mathutils import Matrix

folder, out, *only = sys.argv[sys.argv.index("--") + 1:]
HEIGHT, BAND = 1.50, 1.442  # his height, the band's middle at the brow
FIT = 1.13, 1.03  # the head of the model is deeper than in the views: the band grows with it
bpy.ops.wm.read_factory_settings(use_empty=True)


def bring(piece, matrix=Matrix()):
    bpy.ops.import_scene.gltf(filepath=f"{folder}/{piece}-{'light' if 'light' in only else 'high'}.glb")
    o = next(o for o in bpy.context.selected_objects if o.type == "MESH")
    world = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = matrix @ world
    bpy.context.view_layer.update()
    return o


body = bring("body")
z = [(body.matrix_world @ v.co).z for v in body.data.vertices]
body.matrix_world = Matrix.Scale(HEIGHT / (max(z) - min(z)), 4) @ Matrix.Translation((0, 0, -min(z))) @ body.matrix_world
bpy.context.view_layer.update()
brow = [p for p in (body.matrix_world @ v.co for v in body.data.vertices) if BAND - .035 < p.z < BAND - .005]
span = [(min(p[i] for p in brow), max(p[i] for p in brow)) for i in (0, 1)]
print("HEAD under the band: deep %.3f wide %.3f" % tuple(b - a for a, b in span))
turn = Matrix.Rotation(math.pi / 2, 4, "Z")  # the solids look to -Y
bring("headband", Matrix.Translation((sum(span[0]) / 2, sum(span[1]) / 2, BAND)) @ Matrix.Diagonal((*FIT, 1, 1)) @ turn)
if "head" not in only:
    bring("standard", Matrix.Translation((0, 1.45, 0)) @ turn)
    bring("hammer", Matrix.Translation((0, -1.15, 0)) @ turn)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_tangents="light" in only)
print("SET triangles", sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons))
