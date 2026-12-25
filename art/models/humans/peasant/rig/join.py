"""Join the light body and pick hammer of the Human Peasant in one mesh with one texture set (T303).

blender -b --python-exit-code 1 -P join.py -- <dir with the *-light.glb of model/light> <out dir> [--draft] [--shape]
--draft bakes small pictures; --shape stops before the texture. Metres, 1.70 m tall, facing -Y, T-pose.
There are no finger bones: the right hand is closed round the hammer, the left one is half
closed and empty. Writes peasant-joined.blend and .glb; the vertex attribute `part` marks the
pieces: 0 body, 1 hammer. grip.json has the line of the handle in the right hand.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import join_unit as ju

HEIGHT, SIZE, SMALL = 1.70, 2048, 1024                           # colour 2048 px, normal and ORM 1024 (unit standard)
HAMMER, HOLD, R = .26, -.17, .0205                               # length, part of the height; the hand, in the piece's own length of 1; handle in the hand
TOP = .70                                                        # metres: above it the trousers under the tunic can go
TINY = .0155                                                     # metres: folds of the legs
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
if '--draft' in sys.argv: SIZE, SMALL = 512, 512
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


body, ham = load('body'), load('hammer')
p = ju.points(body); lo, H = p[:, 2].min(), np.ptp(p[:, 2])
body.data.transform(Matrix.Scale(HEIGHT / H, 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -lo)))
print('triangles', {o.name: ju.count(o) for o in (body, ham)})

# --- hands --------------------------------------------------------------------------------------------------------------
def four_fingers():
    """Tripo gave each hand five fingers and a thumb: the little one is pressed flat on its neighbour, then four fill the hand."""
    bm = bmesh.new(); bm.from_mesh(body.data); side, index = .0625, -.035          # groove beside the extra finger; edge at the first finger
    for v in bm.verts:
        c = v.co; k = min(max((abs(c.x) - .765) / .033, 0), 1)
        if k and c.y > index:
            y = min(c.y, side); c.y += k * (index + (y - index) * (.088 - index) / (side - index) - c.y)
    flat = [v for v in bm.verts if abs(v.co.x) > .79 and v.co.y > .0875]; n = len(bm.faces)
    bmesh.ops.remove_doubles(bm, verts=flat, dist=.012); bmesh.ops.dissolve_degenerate(bm, edges=[e for e in bm.edges if all(abs(v.co.x) > .76 for v in e.verts)], dist=1e-4)
    print('extra fingers pressed flat, faces saved', n - len(bm.faces), 'open edges', sum(len(e.link_faces) == 1 for e in bm.edges)); bm.to_mesh(body.data); bm.free(); body.data.update()


four_fingers()
thumb = lambda c: c.y < -.036 and c.x < .762
GRIP = {'r': ju.bend_hand(body, 'r', thumb, wrist=.705, knuckle=.766, mid=.022, r=R, slant=12, most=205, thumb=(0, 0), thumb_root=(.716, -.040), cuts=(.006, .036, .068), start=(.708, .738)),
        'l': ju.bend_hand(body, 'l', thumb, wrist=.705, knuckle=.776, mid=.022, r=.050, slant=8, most=100, thumb=(34, -14), thumb_root=(.716, -.040), cuts=(.012, .055), start=(.708, .738))}


def thumb_over(side, was, root, stretch):
    """Lay the thumb across the front of the handle, a little longer: Tripo made it short and it did not reach."""
    s = 1 if side == 'l' else -1; g = GRIP[side]; along, away, at = (Vector(g[k]) for k in ('along', 'away', 'at'))
    goal = at + along * .060 + Vector((0, 0, -R - .006)) + away * .012; root = Vector((s * root[0], root[1], at.z + R + .019)); me = body.data
    tip = sorted(was, key=lambda i: -(me.vertices[i].co - root).length)[:4]; d = sum((me.vertices[i].co for i in tip), Vector()) / 4 - root; n = d.normalized()
    turn = n.rotation_difference((goal - root).normalized())
    for i in was:
        q = me.vertices[i].co - root; k = q.dot(n); t = min(max(k / (d.length * .45), 0), 1); q = q + n * max(k, 0) * (stretch - 1)
        me.vertices[i].co = root + Matrix.Identity(3).to_quaternion().slerp(turn, t) @ q
    me.update(); print('thumb', round(d.length, 3), 'to the handle', round((goal - root).length, 3))


thumb_over('r', [v.index for v in body.data.vertices if v.co.x < 0 and v.co.z > 1.27 and thumb(Vector((-v.co.x, v.co.y, 0))) and v.co.x < -.708], (.716, -.040), 1.45)

# --- hammer: the handle tapers to the hand; its point looks along the fingers, as in concept/option-a ---------------------
S = HAMMER * HEIGHT; own = -.054                                 # the handle stands beside the middle of the piece
for v in ham.data.vertices:
    c = v.co; c.y -= own
    if c.z < .3 and math.hypot(c.x, c.y) < .08: k = np.interp(c.z, [HOLD + .08, .335], [R / S / .0555, 1]); c.x *= k; c.y *= k
g = GRIP['r']; along, away = Vector(g['along']), Vector(g['away'])
ham.data.transform(Matrix.Translation(g['at']) @ Matrix((away.cross(along), away, along)).transposed().to_4x4() @ Matrix.Scale(S, 4) @ Matrix.Translation((0, 0, -HOLD)))
GRIP['hammer'] = {'head': (.40 - HOLD) * S, 'end': (-.5 - HOLD) * S, 'point': .337 * S, 'face': -.229 * S}

# --- one mesh, without what no game camera can see high between trousers and tunic ------------------------------------------
ju.drop_hidden([body], lambda c: TOP < c.z < .95 and abs(c.x) < .3, lowest=-.3)
bm = bmesh.new(); bm.from_mesh(body.data); n = ju.count(body)          # folds of trousers and boots too small to see pay for the hands
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.z < .60], dist=TINY); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
bm.to_mesh(body.data); bm.free(); print('tiny folds merged', n - ju.count(body))
o = ju.join([body, ham], 'Peasant')
if '--shape' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shape.blend')); sys.exit()
ju.one_texture(o, 'peasant', SIZE, SMALL, lambda c, part: part == 0 and c.z > 1.44 and abs(c.x) < .11 and c.y < -.01, layout=ju.charts)
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'peasant-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'peasant-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
