"""Join the light body of a Human and what he holds in one mesh with one texture set (T607, method of the Peasant, T303).

blender -b --python-exit-code 1 -P join.py -- <unit> <dir with the *-light.glb> <out dir> [--draft] [--shape]
The measures are in ../<unit>/rig/unit.py. Metres, facing -Y, T-pose, no finger bones: the right hand (`hand`) is closed round
the piece, the other one can take it too. Writes <unit>-joined.blend/.glb and grip.json (the line of the piece in both hands);
the vertex attribute `part` marks 0 body, 1 piece. --draft bakes small pictures, --shape stops before the texture.
"""
import json, os, runpy, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../../pipeline/tools'))
import join_unit as ju

unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; U = runpy.run_path(os.path.join(HERE, '..', unit, 'rig/unit.py'))['U']
SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)            # colour 2048 px, normal and ORM 1024 (unit standard)
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


body = load('body'); piece = load(U['piece']) if U.get('piece') else None      # no piece: bare hands
p = ju.points(body); lo, H = p[:, 2].min(), np.ptp(p[:, 2])
body.data.transform(Matrix.Scale(U['height'] / H, 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -lo)))
print('triangles', {o.name: ju.count(o) for o in (body, piece) if o})
thumbs = {q: [v.index for v in body.data.vertices if v.co.x * s > U['hands'][q]['start'][0] and v.co.z > 1.1 and U['thumb'](Vector((abs(v.co.x), v.co.y, 0)))] for q, s in (('r', -1), ('l', 1))}
GRIP = {q: ju.bend_hand(body, q, U['thumb'], **U['hands'][q]) for q in 'rl'}


def thumb_over(side, stretch):
    """Lay the thumb across the front of the piece, a little longer: Tripo makes it short and it does not reach."""
    s = 1 if side == 'l' else -1; g = GRIP[side]; along, away, at = (Vector(g[k]) for k in ('along', 'away', 'at')); R = g['radius']; was = thumbs[side]; x, y = U['hands'][side]['thumb_root']
    goal = at + along * .062 + Vector((0, 0, -R - .006)) + away * .012; root = Vector((s * x, y, at.z + R + .019)); me = body.data
    tip = sorted(was, key=lambda i: -(me.vertices[i].co - root).length)[:4]; d = sum((me.vertices[i].co for i in tip), Vector()) / 4 - root; n = d.normalized()
    turn = n.rotation_difference((goal - root).normalized())
    for i in was:
        q = me.vertices[i].co - root; k = q.dot(n); t = min(max(k / (d.length * .45), 0), 1); q = q + n * max(k, 0) * (stretch - 1)
        me.vertices[i].co = root + Matrix.Identity(3).to_quaternion().slerp(turn, t) @ q
    me.update(); print('thumb', side, round(d.length, 3), 'to the piece', round((goal - root).length, 3))


for q, k in U['over'].items(): thumb_over(q, k)
g = GRIP[U.get('hand', 'r')]; up = Vector(g['along']); front = Vector(g['away'])               # own axes: +Z head, +X flat side, where the fingers point
if piece: piece.data.transform(Matrix.Translation(g['at']) @ Matrix((front, up.cross(front), up)).transposed().to_4x4() @ Matrix.Translation((0, 0, -U['hold'])))
GRIP['staff'] = {'up': list(up), 'front': list(front), 'at': g['at'], 'top': U.get('tall', 0) - U.get('hold', 0), 'foot': -U.get('hold', 0)}

if U.get('hollow'): ju.drop_hidden([body], lambda c: U['hollow'][0] < c.z < U['hollow'][1] and abs(c.x) < .3, lowest=-.3)        # high between legs and cloth no game camera can see
if U.get('fold'):                                                               # folds too small to see pay for the hands
    top, tiny = U['fold']; bm = bmesh.new(); bm.from_mesh(body.data); n = ju.count(body)
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.z < top], dist=tiny); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bm.to_mesh(body.data); bm.free(); print('tiny folds merged', n - ju.count(body))
o = ju.join([body, piece] if piece else [body], U['name'])
if '--shape' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shape.blend')); sys.exit()
z, x = U['face']; ju.one_texture(o, unit.replace('-', '_'), SIZE, SMALL, lambda c, part: part == 0 and c.z > z and abs(c.x) < x and c.y < -.01, layout=ju.charts)
d, area = ju.density(o), np.array([q.area for q in o.data.polygons]); thin = area[d < np.median(d) / 3].sum() / area.sum()
print(f'surface with too little texture {thin:.2%}'); assert thin < .01, 'part of the texture is squeezed'
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
