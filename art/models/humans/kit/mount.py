"""A horse, or a beast that stands like one, without a rider: what it wears joined to it, one texture set, the skeleton of horse.py (T703, first the Unicorn).

blender -b --factory-startup --python-exit-code 1 -P mount.py -- <unit> <dir with body-light.glb and its pieces> <out dir> [--draft]
MOUNT in ../<unit>/rig/unit.py: name; J and the rest as RIDE of ride.py (tall, level, face, elbow, brush, jaw); `pieces`: {name: dict(at, turn, bone)} for <name>-light.glb: where its origin
goes in the light animal (1 long, front +X), its quaternion, and the bone it goes with, or 'skin': as the skin under it. The attribute `piece` holds 1.. for the pieces in their order.
Other races: KIT_UNITS, as join.py. Then ride_clips.py and ride_verify.py as for a rider: they leave out what has no bone. Writes <unit>-joined.blend/.glb, <unit>.blend/.glb, SK_<Name>.fbx, grip.json.
"""
import json, os, runpy, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
import horse, join_unit as ju

unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; D = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py'))['MOUNT']; J = D['J']; os.makedirs(out, exist_ok=True)
SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024); bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


body = load('body'); p = ju.points(body); t = ju.rot(D.get('level', 0), 'X') @ Matrix.Scale(D.get('tall', 2) / np.ptp(p[:, 2]), 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -p[:, 2].min())); t = Matrix.Translation((0, 0, -min((t @ v.co).z for v in body.data.vertices))) @ t
body.data.transform(t); co = np.array([v.co for v in body.data.vertices]); names, M = horse.weights(co, np.array([e.vertices[:] for e in body.data.edges]), J, D.get('cloth'), look=D.get('face', (-.8, .35)), low=D.get('elbow'), brush=D.get('brush', .15))
i, j = names.index('tail_02'), names.index('tail_03'); M[:, i] += M[:, j]; M = np.delete(M, j, 1); names = [k for k in names if k != 'tail_03']
if D.get('jaw'): w = D['jaw']['is_'](*co.T).astype(float); M = np.c_[M * (1 - w[:, None]), w]; names.append('jaw')
horse.paint(body, names, M); F = [tuple(f.vertices) for f in body.data.polygons]; tree = BVHTree.FromPolygons([Vector(c) for c in co], F); parts = [body]
for n, (name, w) in enumerate(D.get('pieces', {}).items()):
    x = load(name); x.data.transform(t @ Matrix.Translation(w['at']) @ Quaternion(w['turn']).to_matrix().to_4x4()); W = []
    for v in x.data.vertices:
        if w['bone'] == 'skin': at, _, f, _ = tree.find_nearest(v.co); q = np.array(poly_3d_calc([Vector(co[k]) for k in F[f]], at)); W.append(q @ M[list(F[f])] / q.sum())
        else: W.append(np.array([k == w['bone'] for k in names], float))
    horse.paint(x, names, np.array(W)); parts.append(x)
for n, x in enumerate(parts):
    for d in x.data.attributes.new('piece', 'INT', 'POINT').data: d.value = n
bpy.ops.object.select_all(action='DESELECT')
for x in parts: x.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); o = ju.join([body], D['name']); print('TRIANGLES', ju.count(o))
for d in (o.data.attributes.get('part') or o.data.attributes.new('part', 'INT', 'POINT')).data: d.value = 1
ju.one_texture(o, unit.replace('-', '_'), SIZE, SMALL, lambda c, part: 1.25 if c.y < -.75 and c.z > 1.35 else 1.0, layout=lambda x: ju.charts(x, bend=.6))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-joined.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '-joined.glb'), export_format='GLB', export_tangents=True)

B = [b for b in horse.bones(J) if b[0] != 'tail_03'] + ([('jaw', 'head', Vector(D['jaw']['at']), horse.LEVEL)] if D.get('jaw') else []); rig = horse.armature(B); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
json.dump({'rider': False}, open(os.path.join(out, 'grip.json'), 'w')); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '.blend'), compress=True); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"SK_{D['name']}.fbx"), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
c = ju.points(o); print('RIGGED', len(B), 'bones', ju.count(o), 'triangles', c.min(0).round(2), c.max(0).round(2))
