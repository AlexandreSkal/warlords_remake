"""The Battering Ram put together: six wheels, two slings, metres, front +X like the other units (T404).

blender -b --factory-startup -P make_set.py -- <dir with *-light.glb or *-high.glb> <out.glb> [light|high]
"""
import math, os, sys
import bpy
from mathutils import Matrix

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; kind = args[2] if len(args) > 2 else 'light'
bpy.ops.wm.read_factory_settings(use_empty=True); made = []; FIT = Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Scale(.68, 4)
move = lambda y: Matrix.Translation((0, y, 0)); half = Matrix.Rotation(math.pi, 4, 'Z')
PLACES = {'body': {'body': move(0)}, 'log': {'log': move(0)}, 'head': {'head': move(0)}, 'sling': {'sling_f': move(0), 'sling_r': move(2.05)},
          'wheel': {f'wheel_{n}{s}': move(y) @ (move(1.79) if s == 'l' else half @ move(1.79)) for n, y in (('f', -1.79), ('m', -.68), ('r', 1.51)) for s in 'lr'}}
for part, places in PLACES.items():
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{part}-{kind}.glb')); bpy.context.view_layer.update()
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); own = o.matrix_world.copy()
    for k, (name, m) in enumerate(places.items()):
        c = o if k == 0 else o.copy()
        if k: bpy.context.scene.collection.objects.link(c)
        c.name = name; c.matrix_world = FIT @ m @ own; made.append(c)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=kind == 'light')
print('SET triangles', sum(len(q.vertices) - 2 for o in made for q in o.data.polygons), {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in made})
