"""Skeleton of the Wisps (T703): root, body (middle of the ball), and on it glass, core and crystal, each stiff.

blender -b --factory-startup --python-exit-code 1 -P rig_wisp.py -- <wisp|ancient-wisp> <dir with body-light.glb> <out dir>
Its two materials stay, solid and glass (../units/README.md): one more than the standard, on purpose.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; sys.path[:0] = [os.path.join(HERE, '..', unit, 'rig'), os.path.join(HERE, '../../humans/kit'), os.path.join(HERE, '../../../pipeline/tools')]
import horse, join_unit as ju
from unit import SIZE, U
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(src, 'body-light.glb')); o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(Matrix.Scale(SIZE, 4) @ m); o.matrix_world = Matrix(); o.name = o.data.name = U['name']
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
co = ju.points(o); tri = np.array([p.vertices[:] for p in o.data.polygons]); glass = np.array([o.data.materials[p.material_index].name.startswith('glass') for p in o.data.polygons]); c = (co[tri[glass]].min((0, 1)) + co[tri[glass]].max((0, 1))) / 2; r = np.ptp(co[tri[glass]][..., 2]) / 2
high = ~glass & (co[tri].mean(1)[:, 2] > c[2] + r); inner = ~glass & (np.linalg.norm(co[tri] - c, axis=2).max(1) < r * .7); assert high.sum() == 8; W = np.zeros((len(co), 3)); crystal = np.isin(np.arange(len(co)), tri[high]); assert not np.isin(tri[~high], tri[high]).any()      # the file keeps the points of each flat face apart
W[:, 0] = 1
for i, k in ((1, np.isin(np.arange(len(co)), tri[inner])), (2, crystal)): W[k] = 0; W[k, i] = 1
horse.paint(o, ['glass', 'core', 'crystal'], W); print('PIECES', W.sum(0), 'crystal from', co[crystal][:, 2].min(), co[crystal][:, 2].max())
bpy.ops.object.select_all(action='SELECT'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-joined.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '-joined.glb'), export_format='GLB', export_tangents=True)
V, L = Vector, horse.LEVEL; rig = horse.armature([('root', None, V(), L), ('body', 'root', V(c), L), ('glass', 'body', V(c), L), ('core', 'body', V(c), L), ('crystal', 'body', V((0, 0, co[crystal][:, 2].min())), L)]); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '.blend'), compress=True); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"SK_{U['name']}.fbx"), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True); print('RIGGED', ju.count(o), 'triangles')
