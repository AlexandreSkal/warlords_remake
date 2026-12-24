"""Join the light body, helmet and two forearm blades of the Dwarf Berserker in one mesh with one texture set (T228).

blender -b -P join.py -- <light-set.glb of model/light> <out dir>
Metres, 1.40 m tall without the spike of the helmet, facing -Y, T-pose. His hands are fists already and hold
nothing: the blades sit on the forearms, with the bracers pressed into them by make_set.py (T227).
Writes berserker-joined.blend and .glb; the vertex attribute `part` marks the pieces: 0 body, 1 helmet,
2 left blade, 3 right blade.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import join_unit as ju

HEIGHT, H, LOW = 1.40, .956, -.478                               # H, LOW: body height with the head and its soles, as in make_set.py; the light body has no head
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
O = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    m = Matrix.Scale(HEIGHT / H, 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -LOW)) @ o.matrix_world
    o.parent = None; o.matrix_world = Matrix(); o.data.transform(m); ju.weld(o)
    p = ju.points(o); O[o.name.split('_')[0] + ('' if 'blade' not in o.name else '_l' if p[:, 0].mean() > 0 else '_r')] = o
body, helm, left, right = (O[k] for k in ('body', 'helmet', 'blade_l', 'blade_r'))
low = ju.points(body)[:, 2].min()
for o in O.values(): o.data.transform(Matrix.Translation((0, 0, -low)))
print('triangles', {k: ju.count(o) for k, o in O.items()})

# The bracer inside a blade turns with it, so nobody can see it. The lid of the neck stays: it shows when the head tilts.
ju.drop_hidden((body, left, right), lambda c: .47 < abs(c.x) < .62)
o = ju.join([body, helm, left, right], 'DwarfBerserker')
ju.one_texture(o, 'berserker', 2048, 1024, lambda c, part: part == 1, 1.3)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'berserker-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'berserker-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
