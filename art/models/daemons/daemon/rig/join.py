"""Join the light body, both wings and the whip of the Daemon in one mesh with one texture set (T309).

blender -b --python-exit-code 1 -P join.py -- <dir with the *-light.glb of model/light> <out dir> [--draft] [--shape]
--draft bakes small pictures; --shape stops before the texture. Metres, 2.60 m to the skull, facing -Y, T-pose.
There are no finger bones: the right hand is closed round the whip, the left one is half closed and empty.
At rest the lash lies straight ahead of the handle; rig.py gives it its own bones. The wings stand where
../light/make_set.py put them (accepted by the owner); both use the same place in the picture.
Writes daemon-joined.blend and .glb. The vertex attribute `part` marks the pieces: 0 body, 1 left wing, 2 whip,
3 right wing. grip.json has the line of the handle, where the lash starts and ends, and the wing roots.
"""
import json, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../../../pipeline/tools'))
import join_unit as ju

HEIGHT, SIZE, SMALL = 2.60, 2048, 1024                           # colour 2048 px, normal and ORM 1024 (unit standard)
LIMIT = 5996                                                     # triangles of all; edges on flat places of the body pay for the hands
WING, SIDE, TOP, ROOT, SINK, LEAN = 1.04, .035, 1.497, .80, .022, 12       # as in ../light/make_set.py, in body heights and degrees
R, HOLD, HANDLE = .032, .076, .164                               # handle inside the fist in metres; middle of the fist and end of the collar, parts of the whip
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
if '--draft' in sys.argv: SIZE, SMALL = 512, 512
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


body, wing, whip = load('body'), load('wing'), load('whip'); H = HEIGHT
p = ju.points(body); body.data.transform(Matrix.Scale(H / np.ptp(p[:, 2]), 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -p[:, 2].min())))
print('triangles', {o.name: ju.count(o) for o in (body, wing, whip)})

# --- left wing between the shoulder blades --------------------------------------------------------------------------------
skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [q.vertices for q in body.data.polygons])
back = skin.ray_cast(Vector(((SIDE + .03) * H, 9, ROOT * H)), Vector((0, -1, 0)))[0].y
p = ju.points(wing); wing.data.transform(ju.rot(-90, 'Z') @ Matrix.Scale(WING * H / np.ptp(p[:, 2]), 4)); p = ju.points(wing); lo, hi = p.min(0), p.max(0)
wing.data.transform(Matrix.Translation((SIDE * H, back - SINK * H, TOP * H)) @ ju.rot(LEAN, 'Z') @ Matrix.Translation((-lo[0], -(lo[1] + hi[1]) / 2, -hi[2])))
print('back at', round(back, 3), 'wing', ju.points(wing).min(0).round(3), ju.points(wing).max(0).round(3))

# --- hands ------------------------------------------------------------------------------------------------------------------
thumb = lambda c: c.y < -.012 and c.x < 1.47
hand = dict(wrist=1.27, mid=.145, thumb_root=(1.285, -.02), start=(1.27, 1.32))
GRIP = {'r': ju.bend_hand(body, 'r', thumb, knuckle=1.430, r=R, slant=10, most=205, thumb=(0, 0), cuts=(.006, .05, .10), **hand),
        'l': ju.bend_hand(body, 'l', thumb, knuckle=1.475, r=.085, slant=8, most=100, thumb=(30, -12), cuts=(.012, .09), **hand)}


def thumb_over(side, was, root, stretch):
    """Lay the thumb across the front of the handle, a little longer: Tripo made it short and it did not reach."""
    s = 1 if side == 'l' else -1; g = GRIP[side]; along, away, at = (Vector(g[k]) for k in ('along', 'away', 'at'))
    goal = at + along * .150 + Vector((0, 0, -R - .016)) + away * .020; root = Vector((s * root[0], root[1], at.z + R + .035)); me = body.data
    tip = sorted(was, key=lambda i: -(me.vertices[i].co - root).length)[:4]; d = sum((me.vertices[i].co for i in tip), Vector()) / 4 - root; n = d.normalized()
    turn = n.rotation_difference((goal - root).normalized())
    for i in was:
        q = me.vertices[i].co - root; k = q.dot(n); t = min(max(k / (d.length * .45), 0), 1); q = q + n * max(k, 0) * (stretch - 1)
        me.vertices[i].co = root + Matrix.Identity(3).to_quaternion().slerp(turn, t) @ q
    me.update(); print('thumb', round(d.length, 3), 'to the handle', round((goal - root).length, 3))


thumb_over('r', [v.index for v in body.data.vertices if v.co.x < -1.27 and v.co.z > 1.9 and thumb(Vector((-v.co.x, v.co.y, 0)))], (1.285, -.02), 1.50)

# --- whip: its handle a little slimmer in the fist, the lash on the side of the thumb --------------------------------------------
for v in whip.data.vertices:                                     # length 1, handle at the top (.5), lash down
    t = .5 - v.co.z
    if .02 < t < .147: k = R / H / .0143; v.co.x *= k; v.co.y *= k
g = GRIP['r']; along, away = Vector(g['along']), Vector(g['away'])
whip.data.transform(Matrix.Translation(g['at']) @ Matrix((-away.cross(along), away, -along)).transposed().to_4x4() @ Matrix.Scale(H, 4) @ Matrix.Translation((0, 0, HOLD - .5)))
place = lambda t: list(Vector(g['at']) + along * (t - HOLD) * H)
GRIP['whip'] = {'start': place(HANDLE), 'end': place(1), 'pommel': place(0)}

# --- one mesh, without what nobody can see: handle and palm inside the fist ------------------------------
fist = lambda c: c.x < -1.28 and c.z > 1.9 and (c - Vector(g['at'])).cross(along).length < R + .004 and abs((c - Vector(g['at'])).dot(along)) < .15
ju.drop_hidden([whip, body], fist, rays=250)


def spare(o, most):
    """Collapse the edges that matter least, short ones on flat places first (T308); hands, face, mask and the seams of the texture stay, and the body stays closed."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); uv = bm.loops.layers.uv['src']; tris = lambda: sum(len(f.verts) - 2 for f in bm.faces)
    keep = lambda c: abs(c.x) > 1.2 or (c.y < -.12 and c.z > 2.15) or (abs(c.x) < .2 and c.y < -.2 and .8 < c.z < 1.4)
    def cost(e):
        if len(e.link_faces) != 2 or any(keep(v.co) for v in e.verts): return None
        a, b = e.verts
        if len({w for x in a.link_edges for w in x.verts} & {w for x in b.link_edges for w in x.verts} - {a, b}) != 2: return None
        if any(len({tuple(round(k, 5) for k in l[uv].uv) for l in v.link_loops}) > 1 for v in (a, b)): return None                # on a seam
        m = (a.co + b.co) / 2; worst = 1.
        for v in (a, b):
            for f in v.link_faces:
                if f in e.link_faces: continue
                q = [m if w == v else w.co for w in f.verts]; k = (q[1] - q[0]).cross(q[2] - q[0]); worst = min(worst, k.normalized().dot(f.normal) if k.length > 1e-9 else -1)
        return None if worst < .6 else e.calc_length() * (1.02 - worst)
    start = tris()
    while tris() > most:
        best = sorted(((c, i) for i, e in enumerate(bm.edges) if (c := cost(e)) is not None))[:12]; bm.edges.ensure_lookup_table(); used, pick = set(), []
        for c, i in best:
            ring = {w for v in bm.edges[i].verts for x in v.link_edges for w in x.verts}
            if not ring & used: used |= ring; pick.append(bm.edges[i])
        assert pick, 'nothing left to collapse'; weld = {}
        for e in pick[:max(1, (tris() - most + 1) // 2)]:         # not bmesh.ops.collapse(uvs=True): it averages the texture of whole pieces and smears it
            a, b = e.verts; m = (a.co + b.co) / 2; t = (a.link_loops[0][uv].uv + b.link_loops[0][uv].uv) / 2; a.co = b.co = m; weld[b] = a
            for l in [*a.link_loops, *b.link_loops]: l[uv].uv = t
        bmesh.ops.weld_verts(bm, targetmap=weld); bm.normal_update()
    print('collapsed', start - tris(), 'triangles; edges without two faces', sum(len(e.link_faces) != 2 for e in bm.edges)); bm.to_mesh(o.data); bm.free(); o.data.update()


# The light body has its texture in very many pieces and a collapse over a seam smears it: first large pieces, at twice the size, then collapse inside them.
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body; body.data.attributes.new('part', 'INT', 'POINT')
ju.one_texture(body, 'pass', SIZE * 2, SIZE, lambda c, part: False, layout=ju.charts)
body.data.uv_layers[0].name = 'src'; body.data.attributes.remove(body.data.attributes['part'])
spare(body, LIMIT - 2 * ju.count(wing) - ju.count(whip))
o = ju.join([body, wing, whip], 'Daemon')


def mirror_wing(o):
    """The right wing is the mirror of the left one with the same picture."""
    bm = bmesh.new(); bm.from_mesh(o.data); part = bm.verts.layers.int['part']; faces = [f for f in bm.faces if f.verts[0][part] == 1]
    new = bmesh.ops.duplicate(bm, geom=faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts}))['geom']
    for v in new:
        if isinstance(v, bmesh.types.BMVert): v.co.x *= -1; v[part] = 3
    bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)]); bm.to_mesh(o.data); bm.free(); o.data.update()


if '--shape' in sys.argv: mirror_wing(o); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shape.blend')); sys.exit()
ju.one_texture(o, 'daemon', SIZE, SMALL, lambda c, part: part == 0 and ((c.z > 2.2 and abs(c.x) < .25 and c.y < -.1) or (abs(c.x) < .2 and c.y < -.28 and .85 < c.z < 1.4)), layout=ju.charts)
mirror_wing(o)
GRIP['wing'] = {'back': back}
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'daemon-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'daemon-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
