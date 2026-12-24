"""Join the light body, hat, quiver and crossbow of the Dwarf Crossbow in one mesh with one texture set (T207).

blender -b -P join.py -- <dir with the *-light.glb of model/light> <out dir>
Metres, 1.40 m tall without the hat, facing -Y, T-pose. There are no finger bones, so the
right hand is closed round the stock and the left one is bent to carry it from below.
Writes crossbow-joined.blend and .glb; the vertex attribute `part` marks the pieces:
0 body, 1 hat, 2 quiver, 3 crossbow. grip.json has the line of the stock in both hands.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, _fill

HEIGHT, SIZE, SMALL = 1.40, 2048, 1024                           # colour 2048 px, normal and ORM 1024 (unit standard)
HAT, QUIVER, BOW = .36, .44, .46                                 # parts of the height, as in model/light
PIECES = ('body', 'helmet', 'quiver', 'crossbow')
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
O = {k: load(k) for k in PIECES}; body = O['body']
p = points(body); lo, H = p[:, 2].min(), np.ptp(p[:, 2])
body.data.transform(Matrix.Scale(HEIGHT / H, 4) @ rot(-90, 'Z') @ Matrix.Translation((0, 0, -lo)))
count = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
print('triangles', {k: count(o) for k, o in O.items()})

# --- hands ----------------------------------------------------------------------------------------------------------
KNUCKLE = .652                                                   # where the fingers start, on the middle of the hand
MID = .010                                                       # middle of the hand, front to back
HANDS = {'r': dict(r=.026, slant=28, most=205, thumb=74), 'l': dict(r=.046, slant=16, most=112, thumb=42)}
GRIP = {}


def bend_hand(side, r, slant, most, thumb):
    """Fold the fingers round a bar below the palm. slant: degrees the bar runs from thumb side to finger side."""
    s = 1 if side == 'l' else -1; a = math.radians(slant)
    bar = Vector((s * math.sin(a), -math.cos(a), 0)); away = Vector((s * math.cos(a), math.sin(a), 0)); at = Vector((s * KNUCKLE, MID, 0))
    me = body.data; bm = bmesh.new(); bm.from_mesh(me)
    is_thumb = lambda c: c.y < -.022 and abs(c.x) < .705 and c.z < 1.046 - max(0, -.030 - c.y) * .2 and not (c.y > -.030 and c.z > 1.036)
    tips = [v.co.z for v in bm.verts if v.co.x * s > KNUCKLE + .02 and not is_thumb(v.co)]
    palm, half = min(tips), (np.percentile(tips, 95) - min(tips)) / 2
    for k in ((.004, .034, .064) if side == 'r' else (.004, .045)):                 # the light hand has no edges across the fingers
        near = [f for f in bm.faces if all(v.co.x * s > .61 for v in f.verts) and not all(is_thumb(v.co) for v in f.verts)]
        bmesh.ops.bisect_plane(bm, geom=list({g for f in near for g in [f, *f.edges, *f.verts]}), plane_co=at + away * k, plane_no=away, dist=.004)
    centre = at + Vector((0, 0, palm - r)); root = Vector((s * .640, -.030, palm + half))
    for v in bm.verts:
        c = v.co
        if c.x * s < .61: continue
        if is_thumb(c):
            t = min(max((c.x * s - .636) / .022, 0), 1); q = c - root
            v.co = root + rot(s * thumb * t, 'Y').to_3x3() @ (rot(-s * 12 * t, 'Z').to_3x3() @ q); continue
        along = (c - at).dot(away)
        if along <= 0: continue
        h = min(max(c.z - palm - half + along * .06, -half), half); w = min(along / (r + half), math.radians(most))
        side_ = (c - at).dot(bar) * (1 - .05 * w); reach = r + half + h
        v.co = centre + bar * side_ + away * (reach * math.sin(w)) + Vector((0, 0, reach * math.cos(w)))
    bm.to_mesh(me); bm.free(); me.update()
    GRIP[side] = {'at': list(centre), 'along': list(bar), 'radius': r}
    print('hand', side, 'palm', round(palm, 3), 'half', round(float(half), 3))


for k, h in HANDS.items(): bend_hand(k, **h)

# --- crossbow: slim where the hand holds it, top towards the thumb side of the wrist -----------------------------------
HOLD, S = -.262, BOW * HEIGHT                                    # place of the hand on the stock, in the piece's own length of 1
bow = O['crossbow']; p = points(bow); q = p.copy()
slim = np.interp(p[:, 2], [-.43, -.34, -.19, -.10], [0, 1, 1, 0])
half_w, top, deep = .024 / S, .097, .046 / S                     # half width and depth of the stock in the hand
wood = (p[:, 2] < -.04) & (p[:, 0] > -.101) & (abs(p[:, 1]) > .03)
wide = np.abs(p[wood][:, 1] - .002).max()
q[wood, 1] = .002 + (p[wood, 1] - .002) * (1 - slim[wood] * (1 - half_w / .0585))
floor = np.interp(p[:, 2], [-.485, -.42, -.36, -.27, -.17, -.05], [-.1, -.099, -.083, -.045, -.02, -.018])
under = wood & (p[:, 0] < .05); q[under, 0] = p[under, 0] + slim[under] * (top - deep - floor[under])
lever = ~wood & (p[:, 2] < -.05) & (p[:, 0] < .02)               # the long trigger lies under the fingers, almost on the wood
q[lever, 0] = p[lever, 0] + slim[lever] * (top - deep - floor[lever] + .75 * (floor[lever] - p[lever, 0]))
for v, c in zip(bow.data.vertices, q): v.co = c
g = GRIP['r']; along = Vector(g['along']); down = Vector((0, 0, -1)); ROLL = 20
tip = (along + Vector((0, 0, .10))).normalized()                 # butt a little below the wrist
face = tip.cross(down).normalized(); face = (Matrix.Rotation(math.radians(-ROLL), 3, tip) @ face).normalized()
m = Matrix((face, tip.cross(face), tip)).transposed().to_4x4()   # own axes: +X top of the stock, +Z front end
bow.data.transform(Matrix.Translation(g['at']) @ m @ Matrix.Scale(S, 4) @ Matrix.Translation((-(top - deep / 2), -.002, -HOLD)))
GRIP['crossbow'] = {'front': list(tip), 'top': list(face), 'at': g['at'], 'fore': (.10 - HOLD) * S, 'butt': (-.485 - HOLD) * S, 'under': (top - deep / 2 + .018) * S}

# --- quiver on the strap over the left shoulder ----------------------------------------------------------------------
p = points(body); s = QUIVER * HEIGHT; qv = O['quiver']
qv.data.transform(Matrix.Translation((.195, .60, .745 * HEIGHT)) @ rot(-4, 'X') @ rot(-90, 'Z') @ rot(-27, 'X') @ rot(180, 'Z') @ Matrix.Scale(s, 4))
coat = BVHTree.FromPolygons([Vector(x) for x in p], [tuple(f.vertices) for f in body.data.polygons])
gap = sorted(v.co.y - h.y for v in qv.data.vertices if (h := coat.ray_cast(v.co, Vector((0, -1, 0)))[0]))       # pushed on until its loops sink in the wool
qv.data.transform(Matrix.Translation((0, -gap[0] - .022, 0))); print('quiver pushed', round(gap[0], 3))

# --- hat, and away with what it hides of the head ---------------------------------------------------------------------
hat = O['helmet']; skull = p[p[:, 2] > .93 * HEIGHT]; s = HAT * HEIGHT
seat = Matrix.Translation(((skull[:, 0].min() + skull[:, 0].max()) / 2, (skull[:, 1].min() + skull[:, 1].max()) / 2, .962 * HEIGHT)) @ rot(-90, 'Z') @ rot(-6, 'Y')
hat.data.transform(Matrix.Scale(s, 4)); own = [v.co.copy() for v in hat.data.vertices]
tree = BVHTree.FromPolygons(own, [tuple(f.vertices) for f in hat.data.polygons]); hat.data.transform(seat); back_ = seat.inverted()
up = Vector((0, 0, 1)); roof = lambda x, y: tree.ray_cast(Vector((x, y, -1)), up)[0]
bm = bmesh.new(); bm.from_mesh(body.data); tucked = 0
for v in bm.verts:                                               # hair that stands through the brim lies down under it
    if v.co.z < .85 * HEIGHT or abs(v.co.x) > .25: continue
    d = back_ @ v.co; h = roof(d.x, d.y)
    if h and d.z > h.z - .003:
        flat = Vector((d.x, d.y, 0))
        while flat.length > .02 and (not roof(flat.x, flat.y) or d.z > roof(flat.x, flat.y).z - .003): flat *= .97
        v.co = seat @ (flat + up * d.z); tucked += 1
flaps = [f for f in bm.faces if any(len(e.link_faces) > 2 for e in f.edges) and sum(len(e.link_faces) == 1 for e in f.edges) >= len(f.edges) - 1]
bmesh.ops.delete(bm, geom=flaps, context='FACES'); print('loose flaps removed', len(flaps))
bm.normal_update(); bm.to_mesh(body.data); body.data.update()
# head and hat move as one: a face from which no ray gets out between them is never seen
hb = bmesh.new(); hb.from_mesh(hat.data); hb.normal_update()
walls = [BVHTree.FromBMesh(bm), BVHTree.FromBMesh(hb)]
i = np.arange(400) + .5; z = 1 - 2 * i / 400; w = i * math.pi * (1 + 5 ** .5); r = np.sqrt(1 - z * z)
RAYS = [Vector(t) for t in zip(r * np.cos(w), r * np.sin(w), z)]
def seen(f):
    c = f.calc_center_median()
    for q in [c] + [c.lerp(v.co, .9) for v in f.verts]:
        q = q + f.normal * .0015
        if any(d.dot(f.normal) > .05 and not any(t.ray_cast(q, d)[0] for t in walls) for d in RAYS): return True
    return False
for name, m_, o_ in (('head', bm, body), ('hat', hb, hat)):
    gone = [f for f in m_.faces if min(v.co.z for v in f.verts) > .88 * HEIGHT and f.calc_center_median().x < .25 and not seen(f)]
    print('hidden', name, sum(len(f.verts) - 2 for f in gone), 'tucked', tucked); m_.faces.ensure_lookup_table()
    globals()['gone_' + name] = gone
for m_, o_, gone in ((bm, body, gone_head), (hb, hat, gone_hat)):
    bmesh.ops.delete(m_, geom=gone, context='FACES'); m_.to_mesh(o_.data); m_.free(); o_.data.update()

# --- one mesh ---------------------------------------------------------------------------------------------------------
for i, k in enumerate(PIECES):
    part = O[k].data.attributes.new('part', 'INT', 'POINT')
    for d in part.data: d.value = i
bpy.ops.object.select_all(action='DESELECT')
for o in O.values(): o.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); o = body; me = o.data; o.name = me.name = 'DwarfCrossbow'
print('JOINED', count(o), 'triangles')

# one UV layout: same density everywhere, more on the face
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
            for k in l.link_loops if hasattr(l, 'link_loops') else [x for x in l.edge.link_loops if x != l]:
                if k.face in todo and (l[lay].uv - k.link_loop_next[lay].uv).length < 1e-5 and (l.link_loop_next[lay].uv - k[lay].uv).length < 1e-5:
                    todo.remove(k.face); st.append(k.face); isl.append(k.face)
    c = sum((f.calc_center_median() for f in isl), Vector()) / len(isl)
    if isl[0].verts[0][part] == 0 and c.z > 1.14 and abs(c.x) < .11 and c.y < -.02:
        for f in isl:
            for l in f.loops: l[lay].uv *= 1.5
bm.to_mesh(me); bm.free(); print('UV islands', islands)
uv_edit(lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0025, shape_method='CONCAVE'))

# --- bake the four texture sets into one --------------------------------------------------------------------------------
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
b = sc.render.bake; b.use_selected_to_active = False; b.margin = 8; b.use_clear = True; b.target = 'IMAGE_TEXTURES'
imgs = {}
for k in ('color', 'normal', 'orm'):
    im = bpy.data.images.new('crossbow_' + k, SIZE, SIZE, alpha=True); im.generated_color = (0, 0, 0, 0)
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
mat = bpy.data.materials.new('M_DwarfCrossbow'); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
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
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'crossbow-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'crossbow-joined.glb'), export_format='GLB', export_tangents=True)
c = points(o); print('SAVED', count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
