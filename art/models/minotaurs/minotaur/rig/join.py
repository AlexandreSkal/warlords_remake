"""Join the light body and flail of the Minotaur in one mesh with one texture set (T308).

blender -b --python-exit-code 1 -P join.py -- <dir with the *-light.glb of model/light> <out dir> [--draft] [--shape]
--draft bakes small pictures; --shape stops before the texture. Metres, 2.10 m to the horn tips, facing -Y, T-pose.
There are no finger bones: the right hand is closed round the grip, the left one is half closed and
empty. At rest the chain lies straight ahead of the grip; rig.py gives every link its own bone.
Writes minotaur-joined.blend and .glb. Vertex attributes: `part` 0 body, 1 flail; `link` 0 body, 1 grip
with its cap and ring, 2 to 6 the links, 7 the ball. grip.json has the line of the grip and the joints of the chain.
"""
import json, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '..')]
import join_unit as ju
import flail_views as F

HEIGHT, SIZE, SMALL = 2.10, 2048, 1024                           # colour 2048 px, normal and ORM 1024 (unit standard)
R, HOLD = .031, 25                                               # metres: the grip inside the fist; cm above the cap: where the fist holds it
LIMIT = 5996                                                     # triangles of both; edges on flat places of the body pay for the hands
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


body, flail = load('body'), load('flail')
p = ju.points(body); body.data.transform(Matrix.Scale(HEIGHT / np.ptp(p[:, 2]), 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -p[:, 2].min())))
print('triangles', {o.name: ju.count(o) for o in (body, flail)})

# --- hands --------------------------------------------------------------------------------------------------------------
thumb = lambda c: c.y < -.020 and c.x < 1.03
for v in body.data.vertices:                                     # one middle finger ends in a thorn
    if abs(v.co.x) > 1.145: v.co.x = np.sign(v.co.x) * (1.145 + (abs(v.co.x) - 1.145) * .25)
hand = dict(wrist=.930, mid=.065, thumb_root=(.945, -.015), start=(.930, .965))
GRIP = {'r': ju.bend_hand(body, 'r', thumb, knuckle=1.035, r=R, slant=10, most=200, thumb=(0, 0), cuts=(.006, .045, .085), **hand),
        'l': ju.bend_hand(body, 'l', thumb, knuckle=1.045, r=.075, slant=8, most=95, thumb=(30, -12), cuts=(.012, .065), **hand)}


def thumb_over(side, was, root, stretch):
    """Lay the thumb across the front of the grip, a little longer: Tripo made it short and it did not reach."""
    s = 1 if side == 'l' else -1; g = GRIP[side]; along, away, at = (Vector(g[k]) for k in ('along', 'away', 'at'))
    goal = at + along * .088 + Vector((0, 0, -R - .010)) + away * .012; root = Vector((s * root[0], root[1], at.z + R + .025)); me = body.data
    tip = sorted(was, key=lambda i: -(me.vertices[i].co - root).length)[:4]; d = sum((me.vertices[i].co for i in tip), Vector()) / 4 - root; n = d.normalized()
    turn = n.rotation_difference((goal - root).normalized())
    for i in was:
        q = me.vertices[i].co - root; k = q.dot(n); t = min(max(k / (d.length * .45), 0), 1); q = q + n * max(k, 0) * (stretch - 1)
        me.vertices[i].co = root + Matrix.Identity(3).to_quaternion().slerp(turn, t) @ q
    me.update(); print('thumb', round(d.length, 3), 'to the grip', round((goal - root).length, 3))


thumb_over('r', [v.index for v in body.data.vertices if v.co.x < -.930 and v.co.z > 1.4 and thumb(Vector((-v.co.x, v.co.y, 0)))], (.945, -.015), 1.35)

# --- flail: links told apart by their shells, grip slimmer inside the fist, chain towards the thumb ---------------------------
z0 = -.6 - 13 / 2 + 2 * F.ROD - F.LINK_H / 2; ball = z0 - 5 * F.PITCH                          # middles in cm, as in ../flail_views.py
top, bottom = F.GRIP_LEN, z0 - 4 * F.PITCH - F.LINK_H / 2 + 4 * F.ROD - 13 / 2 - 1 - 2 * F.BALL_R - F.STUD_LEN + .3
q = ju.points(flail); cm = lambda z: (z - q[:, 2].min()) / np.ptp(q[:, 2]) * (top - bottom) + bottom
bm = bmesh.new(); bm.from_mesh(flail.data); link = bm.verts.layers.int.new('link'); todo = set(bm.verts); shells = []
while todo:
    st = [todo.pop()]; shell = list(st)
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w in todo: todo.remove(w); st.append(w); shell.append(w)
    z = [cm(v.co.z) for v in shell]; m = (min(z) + max(z)) / 2; k = 1 if m > -2 else 7 if max(z) < z0 - 4 * F.PITCH - 3 else 2 + round((z0 - m) / F.PITCH); shells.append((k, round(m, 1), len(shell)))
    for v in shell: v[link] = k
print('shells', sorted(shells))
for v in bm.verts:
    if v[link] == 1 and 9 < cm(v.co.z) < 37: k = R / (F.GRIP_R / 100); v.co.x *= k; v.co.y *= k
bm.to_mesh(flail.data); bm.free()
g = GRIP['r']; along, away = Vector(g['along']), Vector(g['away']); mid = (HOLD - bottom) / (top - bottom) * np.ptp(q[:, 2]) + q[:, 2].min(); S = (top - bottom) / 100 / np.ptp(q[:, 2])
flail.data.transform(Matrix.Translation(g['at']) @ Matrix((-away.cross(along), away, -along)).transposed().to_4x4() @ Matrix.Scale(S, 4) @ Matrix.Translation((0, 0, -mid)))
place = lambda z: list(Vector(g['at']) + along * (HOLD - z) / 100)
GRIP['flail'] = {'joints': [place(z0 + F.LINK_H / 2 - F.ROD - i * F.PITCH) for i in range(6)], 'ball': place((bottom + z0 - 4 * F.PITCH) / 2 + 1), 'pommel': place(top), 'cap': place(0), 'radius': F.BALL_R / 100}

# --- one mesh, without what nobody can see of the grip in the fist ------------------------------------------------------------
fist = lambda c: c.x < -.95 and (c - Vector(g['at'])).cross(along).length < R + .002
ju.drop_hidden([flail, body], lambda c: False if c.z < 1.3 else fist(c), rays=250)


pieces = lambda o: ju.charts(o, bend=.7)                       # with .5 the piece of his round back came out squeezed and its texture smeared


def spare(o, most):
    """Collapse the edges that matter least, short ones on flat places first; hands, face and the seams of the texture stay, and the body stays closed."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); uv = bm.loops.layers.uv['src']; n = len(bm.faces); tris = lambda: sum(len(f.verts) - 2 for f in bm.faces)
    keep = lambda c: abs(c.x) > .88 or (c.y < -.15 and c.z > 1.55)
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
        for e in pick[:max(1, (tris() - most + 1) // 2)]:         # both ends meet in the middle, in the shape and in the texture
            a, b = e.verts; m = (a.co + b.co) / 2; t = (a.link_loops[0][uv].uv + b.link_loops[0][uv].uv) / 2; a.co = b.co = m; weld[b] = a
            for l in [*a.link_loops, *b.link_loops]: l[uv].uv = t
        bmesh.ops.weld_verts(bm, targetmap=weld); bm.normal_update()
    print('collapsed', start - tris(), 'triangles; edges without two faces', sum(len(e.link_faces) != 2 for e in bm.edges)); bm.to_mesh(o.data); bm.free(); o.data.update()


# The light body has its texture in very many pieces and a collapse over a seam smears it: first large pieces, at twice the size, then collapse inside them.
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body; body.data.attributes.new('part', 'INT', 'POINT')
ju.one_texture(body, 'pass', SIZE * 2, SIZE, lambda c, part: False, layout=pieces)
body.data.uv_layers[0].name = 'src'; body.data.attributes.remove(body.data.attributes['part'])
spare(body, LIMIT - ju.count(flail))
o = ju.join([body, flail], 'Minotaur')
if '--shape' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shape.blend')); sys.exit()
ju.one_texture(o, 'minotaur', SIZE, SMALL, lambda c, part: part == 0 and c.z > 1.60 and abs(c.x) < .2 and c.y < -.15, layout=pieces)
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'minotaur-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'minotaur-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
