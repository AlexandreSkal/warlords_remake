"""One mesh, one texture set and the skeleton of the Basilisk (T670).

agents/with-ram.py blender -- blender -b --factory-startup --python-exit-code 1 -P rig.py -- <body-light.glb of model/light> <out dir> [--draft]
Writes basilisk.blend, basilisk.glb and SK_Basilisk.fbx.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
import lizard
import horse

light, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024); os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=light); bpy.context.view_layer.update(); o = next(x for x in bpy.data.objects if x.type == 'MESH')
o.data.transform(Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ o.matrix_world); o.parent = None; o.matrix_world = Matrix()          # the light set faces +X
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
p = ju.points(o); k = lizard.LONG / np.ptp(p[:, 1]); o.data.transform(Matrix.Scale(k, 4)); p = p * k; o.data.transform(Matrix.Translation((0, -(p[:, 1].min() + p[:, 1].max()) / 2, -p[:, 2].min())))
ju.weld(o); o = ju.join([o], 'Basilisk'); ju.one_texture(o, 'basilisk', SIZE, SMALL, lambda c, part: c.y < -.80 and c.z > .25, gain=1.35, layout=lambda x: ju.charts(x, bend=.7))      # more picture for the head

co = ju.points(o); E = np.array([e.vertices[:] for e in o.data.edges]); names, M = lizard.weights(co, E)
# The horns are orange: a point is on the skin unless most of its faces are.
im = next(i for i in bpy.data.images if i.name == 'basilisk_color'); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); uv = o.data.uv_layers.active.data; orange = np.zeros(len(co)); count = np.zeros(len(co))
for f in o.data.polygons:
    c = sum((uv[l].uv for l in f.loop_indices), start=uv[0].uv * 0) / len(f.loop_indices); r, g, b = px[min(int(c.y * h), h - 1), min(int(c.x * w), w - 1), :3]; hot = r > g * 1.35 and r > b * 1.9 and f.center.z > .5 and abs(f.center.x) < .13
    for v in f.vertices: orange[v] += hot; count[v] += 1
print('HORNS', lizard.horns(co, [tuple(f.vertices) for f in o.data.polygons], M, orange / count < .6))
rig = horse.armature(lizard.BONES); horse.bind(o, rig, names, M)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'basilisk.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'basilisk.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Basilisk.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False,
                         mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones', ju.count(o), 'triangles', len(co), 'points', 'folded', len(ju.folded(o)))
