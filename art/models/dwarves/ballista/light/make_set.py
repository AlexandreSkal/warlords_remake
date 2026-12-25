"""The light Ballista put together: four copies of the wheel, metres, front +X like the other units (T311).

blender -b --factory-startup -P make_set.py -- <dir with *-light.glb> <out.glb> [light|high]
"""
import math, os, sys
import bpy
from mathutils import Matrix

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; kind = args[2] if len(args) > 2 else 'light'
bpy.ops.wm.read_factory_settings(use_empty=True); made = []; FIT = Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Scale(.75, 4)
for part in ('body', 'stock', 'bow', 'winch', 'wheel', 'bolt'):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{part}-{kind}.glb')); bpy.context.view_layer.update()
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); at = [Matrix.Identity(4)]
    if part == 'wheel':
        back, turn = Matrix.Translation((0, 2.25, 0)), Matrix.Rotation(math.pi, 4, 'Z')     # hubs at y -1.12 and 1.13
        at = [Matrix.Identity(4), back, Matrix.Translation((0, -2.24, 0)) @ turn, Matrix.Translation((0, .01, 0)) @ turn]
    own = o.matrix_world.copy()
    for k, m in enumerate(at):
        c = o if k == 0 else o.copy()
        if k: bpy.context.scene.collection.objects.link(c)
        c.name = part if len(at) == 1 else 'wheel_' + ('fl', 'rl', 'fr', 'rr')[k]; c.matrix_world = FIT @ m @ own; made.append(c)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=kind == 'light')
print('SET triangles', sum(len(q.vertices) - 2 for o in made for q in o.data.polygons))
