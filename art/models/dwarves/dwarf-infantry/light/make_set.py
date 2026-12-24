"""Show the light body, hat, axe and shield together at the sizes of the approved concept (T165).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the pieces are not joined or rigged. Sizes are parts of the body
height read from concept/option-e1 v002; the hat is placed over the brows.
"""
import sys, os
import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    o = [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]; o.rotation_mode = 'XYZ'
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    return o, Vector(map(min, *p)), Vector(map(max, *p)), p
body, lo, hi, p = load('body'); H = hi.z - lo.z
head = [v for v in p if v.z > lo.z + .90 * H]; hx = (min(v.x for v in head) + max(v.x for v in head)) / 2; hy = (min(v.y for v in head) + max(v.y for v in head)) / 2
def place(name, scale, x, y, bottom):
    o, a, b, _ = load(name); o.scale = (scale,) * 3; c = (a + b) / 2
    o.location = Vector((x, y, bottom)) - Vector((c.x, c.y, a.z)) * scale
    return o
place('hat', .215, hx, hy, lo.z + .912 * H)
place('axe', .45 * H, 0, -.36, lo.z); place('shield', .62 * H, 0, .36, lo.z)
bpy.context.view_layer.update()
tris = sum(len(q.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris, 'head centre', round(hx, 3), round(hy, 3))
