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
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, _fill

HEIGHT, SIZE, SMALL = 1.40, 2048, 1024                           # colour 2048 px, normal and ORM 1024 (unit standard)
STAFF = 1.23                                                     # of the height, as in model/light
HOLLOW = (.46, .72)                                              # heights of the hollow between the thighs and the mail
PIECES = ('body', 'staff')
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rot = lambda deg, axis: Matrix.Rotation(math.radians(deg), 4, axis)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    o.data.uv_layers[0].name = 'src'
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')              # glTF splits vertices at every seam
    bpy.ops.mesh.remove_doubles(threshold=1e-5, use_sharp_edge_from_normals=True); bpy.ops.object.mode_set(mode='OBJECT')
    return o


points = lambda o: np.array([v.co for v in o.data.vertices])
O = {k: load(k) for k in PIECES}; body, staff = O['body'], O['staff']
p = points(body); lo, H = p[:, 2].min(), np.ptp(p[:, 2])
body.data.transform(Matrix.Scale(HEIGHT / H, 4) @ rot(-90, 'Z') @ Matrix.Translation((0, 0, -lo)))
count = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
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
print('loose flaps removed', len(flaps)); bmesh.ops.delete(bm, geom=flaps, context='FACES'); bm.normal_update(); wall = BVHTree.FromBMesh(bm)
i = np.arange(400) + .5; z = 1 - 2 * i / 400; w = i * math.pi * (1 + 5 ** .5); r = np.sqrt(1 - z * z)
RAYS = [Vector(t) for t in zip(r * np.cos(w), r * np.sin(w), z)]
def seen(f):
    c = f.calc_center_median()
    for q in [c] + [c.lerp(v.co, .9) for v in f.verts]:
        q = q + f.normal * .0015
        if any(d.dot(f.normal) > .05 and not wall.ray_cast(q, d)[0] for d in RAYS): return True
    return False
gone = [f for f in bm.faces if HOLLOW[0] < min(v.co.z for v in f.verts) and max(v.co.z for v in f.verts) < HOLLOW[1] and not seen(f)]
print('hidden under the mail', sum(len(f.verts) - 2 for f in gone)); bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(body.data); bm.free(); body.data.update()

# --- one mesh ---------------------------------------------------------------------------------------------------------
for i, k in enumerate(PIECES):
    part = O[k].data.attributes.new('part', 'INT', 'POINT')
    for d in part.data: d.value = i
bpy.ops.object.select_all(action='DESELECT')
for o in O.values(): o.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); o = body; me = o.data; o.name = me.name = 'RuneLord'
print('JOINED', count(o), 'triangles')
if '--shape' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shape.blend')); sys.exit()

# one UV layout: same density everywhere, more on the face and on the runes
me.uv_layers.new(name='UVMap'); me.uv_layers.active_index = 1; me.uv_layers['UVMap'].active_render = True
def uv_edit(*steps):
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    for f in steps: f()
    bpy.ops.object.mode_set(mode='OBJECT')
uv_edit(bpy.ops.uv.average_islands_scale)
bm = bmesh.new(); bm.from_mesh(me); lay = bm.loops.layers.uv['UVMap']; part = bm.verts.layers.int['part']; todo = set(bm.faces); islands = 0
while todo:
    st = [todo.pop()]; isl = list(st); islands += 1
    while st:
        for l in st.pop().loops:
            for k in [x for x in l.edge.link_loops if x != l]:
                if k.face in todo and (l[lay].uv - k.link_loop_next[lay].uv).length < 1e-5 and (l.link_loop_next[lay].uv - k[lay].uv).length < 1e-5:
                    todo.remove(k.face); st.append(k.face); isl.append(k.face)
    c = sum((f.calc_center_median() for f in isl), Vector()) / len(isl)
    if isl[0].verts[0][part] == 0 and c.z > 1.14 and abs(c.x) < .11 and c.y < -.02:
        for f in isl:
            for l in f.loops: l[lay].uv *= 1.4
bm.to_mesh(me); bm.free(); print('UV islands', islands)
uv_edit(lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0025, shape_method='CONCAVE'))

# --- bake the two texture sets into one ---------------------------------------------------------------------------------
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
b = sc.render.bake; b.use_selected_to_active = False; b.margin = 8; b.use_clear = True; b.target = 'IMAGE_TEXTURES'
imgs = {}
for k in ('color', 'normal', 'orm'):
    im = bpy.data.images.new('runelord_' + k, SIZE, SIZE, alpha=True); im.generated_color = (0, 0, 0, 0)
    im.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; imgs[k] = im
sets = []
for m in me.materials:
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); mo = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'
    for n in [n for n in nt.nodes if n.type == 'TEX_IMAGE']: nt.links.new(u.outputs[0], n.inputs[0])
    for n in nt.nodes:
        if n.type == 'NORMAL_MAP': n.uv_map = 'src'
    came = lambda s: s.links[0].from_node
    rough = came(bs.inputs['Roughness']); rough = rough if rough.type == 'TEX_IMAGE' else came(rough.inputs[0])
    t = nt.nodes.new('ShaderNodeTexImage'); e = nt.nodes.new('ShaderNodeEmission')
    sets.append((nt, bs, mo, t, e, {'color': came(bs.inputs['Base Color']).outputs[0], 'orm': rough.outputs[0]}))
for k in imgs:
    for nt, bs, mo, t, e, s in sets:
        t.image = imgs[k]; nt.nodes.active = t
        if k == 'normal': nt.links.new(bs.outputs[0], mo.inputs[0])
        else: nt.links.new(s[k], e.inputs[0]); nt.links.new(e.outputs[0], mo.inputs[0])
    bpy.ops.object.bake(type='NORMAL' if k == 'normal' else 'EMIT')
    a = _pixels(imgs[k]); hit = a[..., 3] > .5
    if k == 'color': print('texture used', round(float(hit.mean()), 2))
    if k == 'normal': a[~hit] = (.5, .5, 1, 1); a[..., 3] = 1; imgs[k].pixels.foreach_set(a.ravel()); imgs[k].update()
    else: _fill(imgs[k], hit)
    if k == 'orm': a = _pixels(imgs[k]); a[..., 0] = 1; imgs[k].pixels.foreach_set(a.ravel()); imgs[k].update()
    if k != 'color': imgs[k].scale(SMALL, SMALL)
    imgs[k].pack()
mat = bpy.data.materials.new('M_RuneLord'); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
T = {}
for k in imgs: T[k] = nt.nodes.new('ShaderNodeTexImage'); T[k].image = imgs[k]
sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(T['color'].outputs[0], bs.inputs['Base Color']); nt.links.new(T['orm'].outputs[0], sep.inputs[0])
nt.links.new(sep.outputs[1], bs.inputs['Roughness']); nt.links.new(sep.outputs[2], bs.inputs['Metallic'])
nt.links.new(T['normal'].outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
me.materials.clear(); me.materials.append(mat)
for q in me.polygons: q.material_index = 0
me.uv_layers.remove(me.uv_layers['src'])
bpy.ops.outliner.orphans_purge(do_recursive=True)
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'runelord-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'runelord-joined.glb'), export_format='GLB', export_tangents=True)
c = points(o); print('SAVED', count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
