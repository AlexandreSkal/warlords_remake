"""One mesh, one texture set and the skeleton of the Titan of the Orcs (T676).

    agents/with-ram.py 2 -- blender -b --factory-startup --python-exit-code 1 -P rig.py -- <titan-light.blend of make_light.py> <seated.npz of seat.py> <out dir>
Writes titan-orc.blend, titan-orc.glb and SK_TitanOrc.fbx. The light model is already one mesh with one texture set in the frame of the lizard: only bones and weights are added.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../../humans/kit')]
import join_unit as ju
import titan, lizard, horse
light, seated, out = sys.argv[sys.argv.index('--') + 1:][:3]; os.makedirs(out, exist_ok=True); npz = np.load(seated); titan.joints(npz)
bpy.ops.wm.open_mainfile(filepath=light); o = next(x for x in bpy.data.objects if x.type == 'MESH'); o.name = o.data.name = 'TitanOrc'; me = o.data
co = ju.points(o); E = np.array([e.vertices[:] for e in me.edges]); part = np.array([round(a.value) for a in me.attributes['part'].data])
# free horns of the lizard are orange: each turns as its foot does
im = next(i for i in bpy.data.images if i.name.startswith('T_TitanOrc_color')); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); uv = me.uv_layers.active.data; orange, count = np.zeros(len(co)), np.zeros(len(co))
for f in me.polygons:
    c = sum((uv[l].uv for l in f.loop_indices), start=uv[0].uv * 0) / len(f.loop_indices); r, g, b = px[min(int(c.y * h), h - 1), min(int(c.x * w), w - 1), :3]; hot = r > g * 1.35 and r > b * 1.9 and f.center.z > .5 and abs(f.center.x) < .13 and not -.72 < f.center.y < -.05
    for v in f.vertices: orange[v] += hot; count[v] += 1


def stiff(own, L):
    at = {v: i for i, v in enumerate(own)}; faces = [tuple(at[v] for v in f.vertices) for f in me.polygons if all(v in at for v in f.vertices)]; print('HORNS', lizard.horns(co[own], faces, L, (orange / np.maximum(count, 1) < .6)[own])); return L


names, M = titan.weights(co, E, part, npz, stiff); rig = horse.armature(titan.BONES); horse.bind(o, rig, names, M)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'titan-orc.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'titan-orc.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_TitanOrc.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones', ju.count(o), 'triangles', len(co), 'points', 'folded', len(ju.folded(o)))
