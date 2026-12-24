"""Join the light body and staff of the RuneLord in one mesh with one texture set (T214).

blender -b --python-exit-code 1 -P join.py -- <dir with the *-light.glb of model/light> <out dir>
Metres, 1.40 m tall, facing -Y, T-pose. There are no finger bones: the right hand is closed
round the staff and the left one is half closed, so that it can take the staff or hang free.
Writes runelord-joined.blend and .glb; the vertex attribute `part` marks the pieces:
0 body, 1 staff. grip.json has the line of the staff in both hands.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import join_unit as ju

HEIGHT, SIZE, SMALL = 1.40, 2048, 1024                           # colour 2048 px, normal and ORM 1024 (unit standard)
STAFF = 1.23                                                     # of the height, as in model/light
HOLLOW = (.49, .72)                                              # heights of the hollow between the thighs and the mail
PIECES = ('body', 'staff')
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rot, points, count = ju.rot, ju.points, ju.count


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o)
    return o


O = {k: load(k) for k in PIECES}; body, staff = O['body'], O['staff']
p = points(body); lo, H = p[:, 2].min(), np.ptp(p[:, 2])
body.data.transform(Matrix.Scale(HEIGHT / H, 4) @ rot(-90, 'Z') @ Matrix.Translation((0, 0, -lo)))
print('triangles', {k: count(o) for k, o in O.items()})

# --- hands ----------------------------------------------------------------------------------------------------------
KNUCKLE, MID = .652, .040                                        # where the fingers start to close; middle of the hand, front to back
HANDS = {'r': dict(r=.026, slant=15, cuts=(.006, .036, .066), thumb=60, curl=.45), 'l': dict(r=.034, slant=12, cuts=(.010, .050), thumb=44, curl=.7)}
GRIP = {}


def bend_hand(side, r, slant, cuts, thumb, curl):
    """Fold the fingers round a bar below the palm. slant: how far the thumb end of the bar leans to the finger tips."""
    s = 1 if side == 'l' else -1; a = math.radians(slant)
    bar = Vector((s * math.sin(a), -math.cos(a), 0)); away = Vector((s * math.cos(a), math.sin(a), 0)); at = Vector((s * KNUCKLE, MID, 0))
    me = body.data; bm = bmesh.new(); bm.from_mesh(me)
    is_thumb = lambda c: c.y < -.030
    tips = [v.co.z for v in bm.verts if v.co.x * s > KNUCKLE + .015 and not is_thumb(v.co)]
    palm, half = np.percentile(tips, 8), (np.percentile(tips, 90) - np.percentile(tips, 8)) / 2
    for k in cuts:
        near = [f for f in bm.faces if all(v.co.x * s > .61 for v in f.verts) and not any(is_thumb(v.co) for v in f.verts)]
        bmesh.ops.bisect_plane(bm, geom=list({g for f in near for g in [f, *f.edges, *f.verts]}), plane_co=at + away * k, plane_no=away, dist=.006)
    centre = at + Vector((0, 0, palm - r)); root = Vector((s * .612, -.030, palm + half))
    for v in bm.verts:
        c = v.co
        if c.x * s < .605: continue
        if is_thumb(c):                                          # swings down in front of the fingers, against the bar
            t = min(max((c.x * s - .605) / .030, 0), 1); q = c - root
            v.co = root + rot(s * thumb * t, 'Y').to_3x3() @ (rot(s * 14 * t, 'Z').to_3x3() @ q); continue
        along = (c - at).dot(away)
        if along <= 0: continue
        h = min(max(c.z - palm - half, -half), half); w = along / (r + curl * half)
        side_ = (c - at).dot(bar) * (1 - .05 * w); reach = r + half + h
        v.co = centre + bar * side_ + away * (reach * math.sin(w)) + Vector((0, 0, reach * math.cos(w)))
    bm.to_mesh(me); bm.free(); me.update()
    GRIP[side] = {'at': list(centre), 'along': list(bar), 'radius': r}
    print('hand', side, 'palm', round(float(palm), 3), 'half', round(float(half), 3))


for k, h in HANDS.items(): bend_hand(k, **h)

# --- staff: the leather wrap gets as thin as the hand can close, the shaft tapers towards it ---------------------------
HOLD, S, SHAFT = -.0265, STAFF * HEIGHT, .85                      # the hand in the middle of the wrap, in the piece's own length of 1
WRAP = (-.111, .058)
for v in staff.data.vertices:
    c = v.co
    if c.z > .2995 or math.hypot(c.x, c.y) > .0305: continue
    in_wrap = WRAP[0] - .001 < c.z < WRAP[1] + .001; next_ = WRAP[0] - .01 < c.z < WRAP[1] + .01
    k = (HANDS['r']['r'] + (.001 if in_wrap else -.0025)) / S / math.hypot(c.x, c.y) if next_ else SHAFT; c.x *= k; c.y *= k
g = GRIP['r']; up = Vector(g['along']); front = Vector((-1, 0, 0)); front = (front - up * front.dot(up)).normalized()      # rune to where the fingers point: ahead with the elbow bent
m = Matrix((front, up.cross(front), up)).transposed().to_4x4()   # own axes: +X rune, +Z head
staff.data.transform(Matrix.Translation(g['at']) @ m @ Matrix.Scale(S, 4) @ Matrix.Translation((0, 0, -HOLD)))
GRIP['staff'] = {'up': list(up), 'front': list(front), 'at': g['at'], 'top': (.4995 - HOLD) * S, 'foot': (-.5 - HOLD) * S, 'wrap': [(z - HOLD) * S for z in WRAP]}

# --- a loose flap behind an ear, and the top of the hollow under the mail, where no ray from outside gets in -------------------------------------------
bm = bmesh.new(); bm.from_mesh(body.data); flaps = [f for f in bm.faces if sum(len(e.link_faces) == 1 for e in f.edges) >= 2]
print('loose flaps removed', len(flaps)); bmesh.ops.delete(bm, geom=flaps, context='FACES'); bm.to_mesh(body.data); bm.free(); body.data.update()
ju.drop_hidden([body], lambda c: HOLLOW[0] < c.z < HOLLOW[1])

# --- one mesh, one texture set, more of it on the face --------------------------------------------------------------------
o = ju.join([body, staff], 'RuneLord')
if '--shape' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shape.blend')); sys.exit()
ju.one_texture(o, 'runelord', SIZE, SMALL, lambda c, part: part == 0 and c.z > 1.14 and abs(c.x) < .11 and c.y < -.02, 1.4)
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'runelord-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'runelord-joined.glb'), export_format='GLB', export_tangents=True)
c = points(o); print('SAVED', count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
