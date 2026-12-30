"""Skeleton and weights of the Scorpion (T703; method of the Dwarf Ballista, T314).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with body-light.glb> <out dir> [--draft]
The light model is one shell. Wheels, lever and bolts are cut loose along their edges, no triangle is added; each is stiff on its own bone.
  body    the carriage, joint on the axle: nose down lifts the legs off the ground     wheel_l, wheel_r     lever: joint on the drum
  rack    the frame with the bolts, bends forward when it breaks      bolt_1 .. bolt_6: one column of four each, from its left
  draw    the bundle in the middle where arms and ropes meet: + about X draws it to the winch; the arms bend with it
All bones have the axes of the world. Writes scorpion-joined.blend/.glb, scorpion.blend/.glb, SK_Scorpion.fbx.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../humans/kit'), os.path.join(HERE, '../../../../pipeline/tools')]
import horse, join_unit as ju
from unit import AXLE, COLUMNS, K, LONG, at
ramp = horse.ramp
src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(src, 'body-light.glb')); o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix()
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
ju.weld(o); p = ju.points(o); o.data.transform(Matrix.Scale(LONG / np.ptp(p[:, 0]), 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((-(p[:, 0].max() + p[:, 0].min()) / 2, 0, -p[:, 2].min())))

o = ju.join([o], 'Scorpion'); bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.faces.layers.int.new('piece')          # 0 carriage, 1 2 wheels, 3 lever, 4.. bolts
for f in bm.faces:
    c = [v.co / K for v in f.verts]; x, y, z = (sum((v[i] for v in c)) / 3 for i in range(3))
    if all(abs(v.x) > .685 and v.y < -.6 and v.z < .66 for v in c): f[lay] = 1 if x > 0 else 2
    elif all(v.z > .97 and v.y > 1.2 for v in c): f[lay] = 3
    elif any(v.y < -1.10 for v in c) and abs(x) < .62 and z > .5: f[lay] = 4 + min(range(6), key=lambda i: abs(COLUMNS[i] - x))
bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len({f[lay] for f in e.link_faces}) > 1]); bm.verts.ensure_lookup_table(); piece = np.array([v.link_faces[0][lay] if v.link_faces else 0 for v in bm.verts]); bm.to_mesh(o.data); bm.free(); o.name = o.data.name = 'Scorpion'
NAMES = ['body', 'wheel_l', 'wheel_r', 'lever', *(f'bolt_{i + 1}' for i in range(6)), 'rack', 'draw']; X, Y, Z = np.array([v.co for v in o.data.vertices]).T / K; W = np.zeros((len(X), len(NAMES)))
for i in range(10): W[piece == i, i] = 1
free = piece == 0; rack = ramp(Z, .47, .60) * (1 - ramp(Y, -.80, -.45)); draw = ramp(Z, .50, .95) * ramp(Y, -.72, .38) * (1 - ramp(Y, .55, 1.12)); rack, draw = rack * free, draw * free * (1 - rack); W[:, 10], W[:, 11] = rack, draw; W[free, 0] = (1 - rack - draw)[free]
horse.paint(o, NAMES, W); print('PIECES', {k: int((piece == i).sum()) for i, k in enumerate(NAMES[:10])})
ju.one_texture(o, 'scorpion', SIZE, SMALL, lambda c, part: 1.0 if c.z > .4 * K else .8, layout=lambda x: ju.charts(x, bend=.6))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'scorpion-joined.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'scorpion-joined.glb'), export_format='GLB', export_tangents=True)

V, L = Vector, horse.LEVEL
B = [('root', None, V(), L), ('body', 'root', V(AXLE), L), *((f'wheel_{s}', 'root', V((q * .82 * K, *AXLE[1:])), L) for s, q in (('l', 1), ('r', -1))), ('lever', 'body', V(at(.45, 1.35, .78)), L), ('draw', 'body', V(at(0, .42, .48)), L), ('rack', 'body', V(at(0, -.85, .47)), L),
     *((f'bolt_{i + 1}', 'rack', V(at(x, -1.02, .83)), L) for i, x in enumerate(COLUMNS))]
rig = horse.armature(B); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'scorpion.blend'), compress=True); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'scorpion.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Scorpion.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True); print('RIGGED', len(B), 'bones', ju.count(o), 'triangles')
