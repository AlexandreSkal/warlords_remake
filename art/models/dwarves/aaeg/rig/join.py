"""Join the light body, wings and tail of the Eagle in one mesh with one texture set (T351).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <light-set.glb of model/light> <out dir> [--draft]
The pieces stay where the accepted light set has them. Metres, span 2.6 m, facing -Y, feet on the floor.
The left wing is baked and mirrored after that: both share their part of the picture, which leaves more pixels.
Writes eagle-joined.blend and .glb. Vertex attribute `part`: the index in PARTS of bird.py.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from bird import PARTS, SPAN, TURN

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update(); got = {}
for x in list(bpy.data.objects):
    if x.type != 'MESH': bpy.data.objects.remove(x); continue
    m = x.matrix_world.copy(); x.parent = None; x.data.transform(TURN @ Matrix.Scale(SPAN, 4) @ m); x.matrix_world = Matrix(); got[x.name] = x
bpy.data.objects.remove(got.pop('wing_light_right')); body, wing, tail = (got[k] for k in ('body_light', 'wing_light', 'tail_light'))
drop = -ju.points(body)[:, 2].min()
for x in (body, wing, tail): x.data.transform(Matrix.Translation((0, 0, drop))); ju.weld(x)
o = ju.join([body, wing, tail], 'Eagle')                                                        # the order of PARTS
# more picture for the wing, which the game camera sees most, and for the head
ju.one_texture(o, 'eagle', SIZE, SMALL, lambda c, part: part == 1 or (part == 0 and c.y < -.17), gain=1.25, layout=ju.charts)

bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; own = [f for f in bm.faces if f.verts[0][lay] == 1]
new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']
for v in new:
    if isinstance(v, bmesh.types.BMVert): v.co.x *= -1; v[lay] = PARTS.index('wing_r')
bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)]); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'eagle-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'eagle-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(c), 'points', c.min(0).round(3), c.max(0).round(3), 'dropped', round(drop, 4))
