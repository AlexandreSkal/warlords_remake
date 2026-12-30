"""Join the light body and wing of the Pegasus in one mesh with one texture set, and give it bones and weights (T607).

blender -b --factory-startup --python-exit-code 1 -P build.py -- <dir with body-light.glb and wing-light.glb> <out dir> [--draft]
The wing is baked once and mirrored after that: both share the picture. Writes pegasus-joined.blend/.glb, pegasus.blend/.glb and SK_Pegasus.fbx.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from pegasus import BONES, HEIGHT, J, PARTS, ROOT, SPREAD, WING, horse

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024); os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


body, wing = load('body'), load('wing'); p = ju.points(body); k = HEIGHT / np.ptp(p[:, 2]); turn = ju.rot(-90, 'Z')
body.data.transform(Matrix.Scale(k, 4) @ turn @ Matrix.Translation((0, 0, -p[:, 2].min()))); wing.data.transform(Matrix.Translation(ROOT) @ Matrix.Scale(k * SPREAD, 4) @ turn)
o = ju.join([body, wing], 'Pegasus'); ju.one_texture(o, 'pegasus', SIZE, SMALL, lambda c, part: part == 1 or c.y < -.7 and c.z > 1.35, gain=1.25, layout=lambda x: ju.charts(x, bend=.7))
bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; own = [f for f in bm.faces if f.verts[0][lay] == 1]; new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']
for v in new:
    if isinstance(v, bmesh.types.BMVert): v.co.x *= -1; v[lay] = 2
bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)]); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'pegasus-joined.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'pegasus-joined.glb'), export_format='GLB', export_tangents=True)

me = o.data; co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); edges = np.array([e.vertices[:] for e in me.edges]); names, M = horse.weights(co, edges, J)
all_ = [b[0] for b in BONES]; W = np.zeros((len(co), len(all_))); W[:, [all_.index(q) for q in names]] = M
for s, q in (('l', 1), ('r', -1)):
    who = part == PARTS.index(f'wing_{s}'); W[who] = 0; x = co[:, 0] * q; left, rest = who.astype(float), 'spine_02'
    for i, (a, b) in enumerate(((.12, .26), (.50, .74), (.95, 1.20), (1.32, 1.52))): t = horse.ramp(x, a, b); W[:, all_.index(rest)] += left * (1 - t); left = left * t; rest = f'wing_{s}_0{i + 1}'
    W[:, all_.index(rest)] += left
rig = horse.armature(BONES); horse.bind(o, rig, all_, W)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'pegasus.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'pegasus.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Pegasus.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(all_), 'bones', ju.count(o), 'triangles', co.min(0).round(2), co.max(0).round(2))
