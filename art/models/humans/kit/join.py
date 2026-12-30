"""Join the light body of a Human and what he holds in one mesh with one texture set (T607, method of the Peasant, T303).

blender -b --python-exit-code 1 -P join.py -- <unit> <dir with the *-light.glb> <out dir> [--draft] [--shape]
The measures are in ../<unit>/rig/unit.py, or in $KIT_UNITS/<unit> for another race (T638). Metres, facing -Y, T-pose, no finger bones: the right hand (`hand`) is closed round
the piece, the other one can take it too. Writes <unit>-joined.blend/.glb and grip.json (the line of the piece in both hands);
the vertex attribute `part` marks 0 body, 1 piece, 2 the piece in the other hand. --draft bakes small pictures, --shape stops before the texture,
--foot too, for a rider. `other` with `strap`: the place on his forearm where a shield is, instead of the hand; `turn` 180 puts its other end at the hand (T677). `fit`: size in metres and origin of a light
piece that comes 1 long; `other` with `tilt`: a shield in his fist, its bar (own Y) along the hand, turned back this many degrees from where the fist points (T638).
`worn`: loose pieces that are part of him (helmet, quiver, cloak, bag, T703): {name: dict(size, pin, at, turn, bone)}: metres of its longest side, the point of its box
(0 to 1 on each axis, as he wears it) that goes to `at`, turns in degrees after it faces as he does. They get `part` 0 and their number from 1 in the vertex attribute `worn`,
by which rig.py gives them their bone (a name, a dict of weights, a function of the points, or 'skin': as the body under them). No `size`: made on the body, in metres. `body`: his height without them. `hidden`: a function of a point, where faces that no ray leaves go away; `cut`: the same for the body under a piece that is tighter than it (hair in a helmet).
"""
import json, math, os, runpy, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../../pipeline/tools'))
import join_unit as ju

unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; U = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py'))['U']
SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)            # colour 2048 px, normal and ORM 1024 (unit standard)
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    if name in U.get('fit', {}): k, at = U['fit'][name]; o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(at)))        # origin given in the light piece
    if name in U.get('turn', {}): o.data.transform(ju.rot(U['turn'][name], 'X'))        # a round piece whose texture has a pole: that goes into the palm (T679)
    ju.weld(o); return o


body = load('body'); piece = load(U['piece']) if U.get('piece') else None; T = U.get('other'); second = load(T['piece']) if T else None      # no piece: bare hands; `other`: what the other hand holds
p = ju.points(body); lo, H = p[:, 2].min(), np.ptp(p[:, 2])
body.data.transform(Matrix.Scale(U.get('body', U['height']) / H, 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -lo)))
print('triangles', {o.name: ju.count(o) for o in (body, piece, second) if o})
thumbs = {q: [v.index for v in body.data.vertices if v.co.x * s > U['hands'][q]['start'][0] and v.co.z > 1.1 and U['thumb'](Vector((abs(v.co.x), v.co.y, 0)))] for q, s in (('r', -1), ('l', 1))}
GRIP = {q: ju.bend_hand(body, q, U['thumb'], **U['hands'][q]) for q in 'rl'}


def thumb_over(side, stretch):
    """Lay the thumb across the front of the piece, a little longer: Tripo makes it short and it does not reach. `under`: lower, below the fingers of an empty fist (T678)."""
    s = 1 if side == 'l' else -1; g = GRIP[side]; along, away, at = (Vector(g[k]) for k in ('along', 'away', 'at')); R = g['radius']; was = thumbs[side]; x, y = U['hands'][side]['thumb_root']
    goal = at + along * U.get('thumb_at', .062) + Vector((0, 0, -R - .006 - U.get('under', {}).get(side, 0))) + away * .012; root = Vector((s * x, y, at.z + R + .019)); me = body.data
    tip = sorted(was, key=lambda i: -(me.vertices[i].co - root).length)[:4]; d = sum((me.vertices[i].co for i in tip), Vector()) / 4 - root; n = d.normalized()
    turn = n.rotation_difference((goal - root).normalized())
    for i in was:
        q = me.vertices[i].co - root; k = q.dot(n); t = min(max(k / (d.length * .45), 0), 1); q = q + n * max(k, 0) * (stretch - 1)
        me.vertices[i].co = root + Matrix.Identity(3).to_quaternion().slerp(turn, t) @ q
    me.update(); print('thumb', side, round(d.length, 3), 'to the piece', round((goal - root).length, 3))


def thumb_round(side, stretch, along_at, start, tight=.0):
    """Bend the thumb round the piece, from the palm down and under it to the finger tips, for a thumb so short that thumb_over() leaves it in the wood (T678).
    along_at: its place along the piece; start: the angle, seen along the piece, where it leaves the palm (90 is the palm, 180 the wrist, 270 below)."""
    s = 1 if side == 'l' else -1; g = GRIP[side]; along, away, at = (Vector(g[k]) for k in ('along', 'away', 'at')); up = Vector((0, 0, 1)); R = g['radius']; x, y = U['hands'][side]['thumb_root']
    root = Vector((s * x, y, at.z + R + .019)); me = body.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); mine = {bm.verts[i] for i in thumbs[side]}
    far = sorted(mine, key=lambda v: -(v.co - root).dot(away))[:4]; d = sum((v.co - root).dot(away) for v in far) / 4
    for c in (.12, .40, .68):                                                   # rings to bend at
        faces = [f for f in bm.faces if all(v in mine for v in f.verts)]; new = bmesh.ops.bisect_plane(bm, geom=list({e for f in faces for e in [f, *f.edges, *f.verts]}), plane_co=root + away * d * c, plane_no=away, dist=.003)
        mine |= {e for e in new['geom'] if isinstance(e, bmesh.types.BMVert)}
    mine = [v for v in mine if (v.co - root).dot(away) > 0]; h = [(v.co - root).z for v in mine]; a = [(v.co - at).dot(along) for v in mine]; mid = sum(a) / len(a); top = max(h); half = (top - min(h)) / 2
    for v in mine:
        q = v.co - root; k = q.dot(away); t = min(k / (d * .25), 1); w = math.radians(start) + k * stretch / (R + half); r = R - tight + (top - q.z)
        v.co = v.co.lerp(at + along * (along_at + (v.co - at).dot(along) - mid) + away * (r * math.cos(w)) + up * (r * math.sin(w)), t)
    print('thumb', side, 'round the piece: length', round(d, 3), 'thick', round(2 * half, 3), 'at', round(mid, 3), 'ends at', round(start + math.degrees(d * stretch / (R + half))), 'degrees'); bm.to_mesh(me); bm.free(); me.update()


for q, k in U['over'].items(): thumb_over(q, k)
for q, k in U.get('round', {}).items(): thumb_round(q, **k)
g = GRIP[U.get('hand', 'r')]; up = Vector(g['along']); front = Vector(g['away'])               # own axes: +Z head, +X flat side, where the fingers point
def held(o, g, by, twist):                                                      # twist: 90 turns the edge of a blade, not its flat side, to where the fingers point
    up, front = Vector(g['along']), Vector(g['away']); o.data.transform(Matrix.Translation(g['at']) @ Matrix((front, up.cross(front), up)).transposed().to_4x4() @ ju.rot(twist, 'Z') @ Matrix.Translation((0, 0, -by)))


if piece: held(piece, g, U['hold'], U.get('twist', 0))
if second and 'loops' in T:                                                         # own size: how far behind its board the grip (own +Y) and the strap of a shield reach, for a thick arm (T677)
    for v in second.data.vertices:
        if v.co.x < -T['loops']['board']: v.co.x = -T['loops']['board'] - (-v.co.x - T['loops']['board']) * T['loops']['grip' if v.co.y > 0 else 'strap']
if second and 'strap' in T: second.data.transform(Matrix(((0, -1, 0, T['strap'][0]), (0, 0, -1, T['strap'][1]), (1, 0, 0, T['strap'][2]), (0, 0, 0, 1))) @ Matrix.Translation((0, 0, -T['hold'])) @ ju.rot(T.get('turn', 0), 'X'))      # a shield on the back of his left forearm, its top where his thumb is
elif second and 'tilt' in T:
    h = GRIP['l' if U.get('hand', 'r') == 'r' else 'r']; a = math.radians(T['tilt']); x = Vector(h['away']) * math.cos(a) + Vector((0, 0, math.sin(a))); y = -Vector(h['along']); y = (y - x * y.dot(x)).normalized(); z = x.cross(y); y = z.cross(x)
    if x.cross(y).z < 0: y = -y; z = -z
    second.data.transform(Matrix.Translation(h['at']) @ Matrix((x, y, z)).transposed().to_4x4()); GRIP['second'] = {'up': list(z), 'front': list(x), 'at': h['at']}
elif second: h = GRIP['l' if U.get('hand', 'r') == 'r' else 'r']; held(second, h, T['hold'], T.get('twist', 0)); GRIP['second'] = {'up': h['along'], 'front': h['away'], 'at': h['at']}
GRIP['staff'] = {'up': list(up), 'front': list(front), 'at': g['at'], 'top': U.get('tall', 0) - U.get('hold', 0), 'foot': -U.get('hold', 0)}

if U.get('worn'):
    parts = [body]
    for i, (name, w) in enumerate(U['worn'].items()):
        x = load(name)
        if 'size' not in w: parts.append(x); print('worn', name, ju.count(x), 'triangles'); continue        # made on the body, in metres
        x.data.transform(ju.rot(-90, 'Z'))
        for deg, axis in w.get('turn', ()): x.data.transform(ju.rot(deg, axis))
        q = ju.points(x); a, b = q.min(0), q.max(0); k = w['size'] / w.get('long', (b - a).max()); pin = a + (b - a) * np.array(w['pin'])        # long: its own length, when turned pieces have a box that is not it
        x.data.transform(Matrix.Translation(w['at']) @ Matrix.Diagonal((*(k * np.array(w.get('wide', (1, 1, 1)))), 1)) @ Matrix.Translation(-Vector(pin))); parts.append(x); print('worn', name, ju.count(x), 'triangles', ju.points(x).min(0).round(3), ju.points(x).max(0).round(3))
    if 'cut' in U:
        bm = bmesh.new(); bm.from_mesh(body.data); gone = [f for f in bm.faces if U['cut'](f.calc_center_median())]; print('cut', len(gone)); bmesh.ops.delete(bm, geom=gone, context='FACES'); todo = set(bm.faces); crumbs = []
        while todo:                                                              # crumbs that the cut leaves behind
            st = [todo.pop()]; isl = list(st)
            while st:
                for g in {g for v in st.pop().verts for g in v.link_faces} & todo: todo.remove(g); st.append(g); isl.append(g)
            if len(isl) < 12 and U['cut'](isl[0].calc_center_median() + Vector((0, 0, .03))): crumbs += isl
        bmesh.ops.delete(bm, geom=crumbs, context='FACES'); bm.to_mesh(body.data); bm.free(); print('crumbs', len(crumbs))
    if 'hidden' in U: ju.drop_hidden(parts, U['hidden'])
    for i, x in enumerate(parts):
        for d in x.data.attributes.new('worn', 'INT', 'POINT').data: d.value = i
    bpy.ops.object.select_all(action='DESELECT')
    for x in parts: x.select_set(True)
    bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
if U.get('hollow'): ju.drop_hidden([body], lambda c: U['hollow'][0] < c.z < U['hollow'][1] and abs(c.x) < .3, lowest=-.3)        # high between legs and cloth no game camera can see
if U.get('fold'):                                                               # folds too small to see pay for the hands
    top, tiny = U['fold']; bm = bmesh.new(); bm.from_mesh(body.data); n = ju.count(body); worn = bm.verts.layers.int.get('worn')
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.z < top and not ('keep' in U and U['keep'](*v.co)) and not (worn and v[worn])], dist=tiny); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bm.to_mesh(body.data); bm.free(); print('tiny folds merged', n - ju.count(body))
o = ju.join([x for x in (body, piece, second) if x], U['name'])
if '--foot' in sys.argv:                                                         # a rider: kit/ride.py puts him on his horse and bakes both
    json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-joined.blend'), compress=True); sys.exit()
if '--shape' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shape.blend')); sys.exit()
def layout(o):
    """The pieces of the body as always; a standard, long and flat, lies there as it is seen from its front and from its back."""
    ju.charts(o)
    if 'worn' in o.data.attributes:                                                # worn pieces keep the pieces of their own light model
        worn = [d.value for d in o.data.attributes['worn'].data]; uv, src_ = o.data.uv_layers.active.data, o.data.uv_layers['src'].data
        for p in o.data.polygons:
            i = worn[p.vertices[0]]
            if i:
                for l in p.loop_indices: uv[l].uv = (src_[l].uv[0] + 20 + 2 * i, src_[l].uv[1])
    if not second: return
    uv = o.data.uv_layers.active.data; part = o.data.attributes['part'].data; f = Vector(GRIP['second']['front']); u = Vector(GRIP['second']['up']); s = u.cross(f)
    for p in o.data.polygons:
        if part[p.vertices[0]].value != 2: continue
        n = p.normal; a, b, at = (s, u, 3 if n.dot(f) > 0 else 6) if abs(n.dot(f)) > .4 else (f, u, 9 if n.dot(s) > 0 else 10) if abs(n.dot(s)) > abs(n.dot(u)) else (s, f, 12 if n.dot(u) > 0 else 15)
        for l, v in zip(p.loop_indices, p.vertices): c = o.data.vertices[v].co; uv[l].uv = (c.dot(a) + at, c.dot(b))        # what lies over something else there is an island of its own: packing parts them


z, x = U['face']; ju.one_texture(o, unit.replace('-', '_'), SIZE, SMALL, lambda c, part: .62 if part == 2 else part == 0 and c.z > z and abs(c.x) < x and c.y < -.01, layout=layout)
d, area = ju.density(o), np.array([q.area for q in o.data.polygons]); thin = area[d < np.median(d) / 3].sum() / area.sum()
print(f'surface with too little texture {thin:.2%}', {tuple(round(v, 2) for v in o.data.polygons[i].center) for i in np.argsort(-area * (d < np.median(d) / 3))[:5]}); assert thin < .01, 'part of the texture is squeezed'
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
