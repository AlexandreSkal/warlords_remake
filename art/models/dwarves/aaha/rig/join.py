"""Join the light body and wings of the Harpy in one mesh with one texture set (T561; from the Firebat, T527).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <light-set.glb of model/light> <out dir> [--draft]
The pieces stay where the accepted light set has them, but for the hands: the views show them flat and upright, thumb on
top. They turn with the forearm to the rest of the shared skeleton, palm down and thumb ahead, and the fingers bend a
little to the palm, because there are no finger bones. The left wing is baked and mirrored after that: both share their
part of the picture. Writes aaha-joined.blend and .glb. Vertex attribute `part`: the index in PARTS of harpy.py.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from harpy import CURL, J, KNUCKLE, LIGHT, PARTS, REACH, TURN, TWIST

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)


def hands(o):
    a, b = Vector(J['lowerarm_l']), Vector(J['hand_l'])
    for v in o.data.vertices:
        s = 1 if v.co.x > 0 else -1; p = Vector((v.co.x * s, v.co.y, v.co.z))
        if p.x < TWIST[0]: continue
        t = (p.x - TWIST[0]) / (TWIST[1] - TWIST[0]); mid = a.lerp(b, min(t, 1)); p = mid + Matrix.Rotation(math.radians(90 * min(t, 1)), 3, 'X') @ (p - mid); p.x = v.co.x * s
        far = p.x - KNUCKLE; thumb = p.y < b.y - .045 and p.x < KNUCKLE + .06
        if far > 0 and not thumb:                                                              # an arc of CURL degrees over REACH metres
            r = REACH / math.radians(CURL); w = far / r; h = p.z - b.z; p.x = KNUCKLE + (r + h) * math.sin(w); p.z = b.z - r + (r + h) * math.cos(w)
        v.co = (p.x * s, p.y, p.z)
    o.data.update()


def smeared(o, least=.3):
    """Faces whose texture is far less dense in one direction than that of the rest, and their share of the surface."""
    me = o.data; uv = me.uv_layers.active.data; k = np.full(len(me.polygons), np.inf); area = np.array([t.area for t in me.polygons])
    for t in me.polygons:
        P = [np.array(me.vertices[i].co) for i in t.vertices]; U = [np.array(uv[l].uv) for l in t.loop_indices]; e, f = P[1] - P[0], P[2] - P[0]
        x = e / max(np.linalg.norm(e), 1e-9); y = np.cross(np.cross(e, f), x); y /= max(np.linalg.norm(y), 1e-9); A = np.array([[e @ x, f @ x], [e @ y, f @ y]])
        if abs(np.linalg.det(A)) > 1e-9: k[t.index] = np.linalg.svd(np.stack([U[1] - U[0], U[2] - U[0]], 1) @ np.linalg.inv(A))[1][1]
    bad = k < np.median(k) * least; return set(np.flatnonzero(bad)), area[bad].sum() / area.sum()


def layout(o):
    """Large pieces, then a place of their own for the faces they smear, as the sides of the claws (the thumb came out grey)."""
    ju.charts(o, bend=.7)
    for _ in range(3):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        bad, share = smeared(o, .45); print('smeared faces', len(bad), f'{share:.1%}')
        if not bad: break
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        for p in o.data.polygons: p.select = p.index in bad
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(40), island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')


os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update(); got = {}
for x in list(bpy.data.objects):
    if x.type != 'MESH': bpy.data.objects.remove(x); continue
    m = x.matrix_world.copy(); x.parent = None; x.data.transform(TURN @ m); x.matrix_world = Matrix(); got[x.name] = x
bpy.data.objects.remove(got.pop(LIGHT['wing_r'])); body, wing = got[LIGHT['body']], got[LIGHT['wing_l']]
for x in (body, wing): ju.weld(x)
hands(body); o = ju.join([body, wing], 'Harpy')                                                 # the order of PARTS
# more picture for the head; the wing is there once for two
ju.one_texture(o, 'aaha', SIZE, SMALL, lambda c, part: 1.35 if part == 0 and c.z > 1.28 and abs(c.x) < .2 else 1.15 if part == 1 else False, layout=layout)
share = smeared(o)[1]; print('SMEARED', f'{share:.2%}'); assert share < .005

bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; own = [f for f in bm.faces if f.verts[0][lay] == 1]
new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']
for v in new:
    if isinstance(v, bmesh.types.BMVert): v.co.x *= -1; v[lay] = PARTS.index('wing_r')
bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)]); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'aaha-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'aaha-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(c), 'points', c.min(0).round(3), c.max(0).round(3))
