"""Join the light body, cap, tongs and two hammers of the Dwarven Smith in one mesh with one texture set (T213).

blender -b -P join.py -- <dir with the *-light.glb of model/light> <out dir> [draft]
`draft` bakes small pictures, to look at the fit quickly.
Metres, 1.40 m tall without the cap, facing -Y, T-pose. There are no finger bones, so both
hands are closed round the hafts here. Writes smith-joined.blend and .glb; the vertex attribute
`part` marks the pieces: 0 body, 1 cap, 2 tongs, 3 right hammer, 4 left hammer. grip.json has
the line of the haft in both hands. The left hammer is a copy that shares the texture of the right one.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, _fill

HEIGHT, SIZE, SMALL = 1.40, 2048, 1024                           # colour 2048 px, normal and ORM 1024 (unit standard)
CAP, TONGS, HAMMER = .2002, .27, .27                             # parts of the height, as in model/light
TINY = .0095                                                    # metres
PIECES = ('body', 'cap', 'tongs', 'hammer')
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
if 'draft' in sys.argv: SIZE, SMALL = 512, 512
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
def four_fingers(s):
    """Tripo gave each hand five fingers and a thumb: the outer one goes, the others fill its place."""
    bm = bmesh.new(); bm.from_mesh(body.data); extra = {v for v in bm.verts if v.co.x * s > .700 and v.co.y > .108}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in extra for v in f.verts)], context='FACES')
    rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(v.co.x * s > .68 for v in e.verts)]
    lay = bm.loops.layers.uv['src']; near = max((e.link_faces[0] for e in rim), key=lambda f: f.calc_area()); patch = [l[lay].uv.copy() for l in near.loops]
    new = bmesh.ops.triangle_fill(bm, use_beauty=True, edges=rim)['geom']; bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.calc_center_median().x * s > .60])
    for f in (g for g in new if isinstance(g, bmesh.types.BMFace)):        # skin of the hand beside it
        f.material_index = near.material_index; f.smooth = True
        for l, u in zip(f.loops, patch): l[lay].uv = u
    print('rim', len(rim), 'closed with', sum(isinstance(g, bmesh.types.BMFace) for g in new))
    for v in bm.verts:
        c = v.co; k = min(max((c.x * s - .665) / .03, 0), 1)
        if c.x * s > .665 and c.y > -.012: c.y = c.y + k * .19 * (c.y + .012)
    left = sum(len(e.link_faces) == 1 for e in bm.edges if e.verts[0].co.x * s > .6); bm.to_mesh(body.data); bm.free(); body.data.update()
    print('finger removed', 'l' if s == 1 else 'r', 'points', len(extra), 'open edges in the hand', left)


KNUCKLE, MID, R = .684, .050, .0225                              # where the fingers start; middle of the hand; haft in the hand
SLANT, MOST = 20, 205                                            # degrees: the haft leans to the fingertips; how far they close
GRIP = {}


def close_hand(side):
    """Fold the fingers round a bar below the palm."""
    s = 1 if side == 'l' else -1; a = math.radians(SLANT)
    bar = Vector((s * math.sin(a), -math.cos(a), 0)); away = Vector((s * math.cos(a), math.sin(a), 0)); at = Vector((s * KNUCKLE, MID, 0))
    bm = bmesh.new(); bm.from_mesh(body.data)
    is_thumb = lambda c: c.y < -.010 and .64 < abs(c.x) < .726 and c.z < 1.032 and not (abs(c.x) > .69 and c.y > -.020)
    palm = .996; half = .021
    for k in (.006, .034, .062):
        near = [f for f in bm.faces if all(v.co.x * s > .63 for v in f.verts) and not any(is_thumb(v.co) for v in f.verts)]
        bmesh.ops.bisect_plane(bm, geom=list({g for f in near for g in [f, *f.edges, *f.verts]}), plane_co=at + away * k, plane_no=away, dist=.004)
    centre = at + Vector((0, 0, palm - R)); root = Vector((s * .655, -.020, palm + .015))
    for v in bm.verts:
        c = v.co
        if c.x * s < .62: continue
        if is_thumb(c):                                          # across the closed fingers
            t = min(max((c.x * s - .650) / .03, 0), 1); q = c - root
            v.co = root + rot(s * 62 * t, 'Y').to_3x3() @ (rot(s * 34 * t, 'Z').to_3x3() @ q); continue
        along = (c - at).dot(away)
        if along <= 0: continue
        h = min(max(c.z - palm - half + min(along, .10) * .02, -half), half); w = min(along / (R + half) * 1.42, math.radians(MOST))
        side_ = (c - at).dot(bar) * (1 - .04 * w); reach = R + half + h
        v.co = centre + bar * side_ + away * (reach * math.sin(w)) + Vector((0, 0, reach * math.cos(w)))
    bm.to_mesh(body.data); bm.free(); body.data.update()
    GRIP[side] = {'at': list(centre), 'along': list(bar), 'away': list(away), 'radius': R}


for s in (-1, 1): four_fingers(s)
for k in 'rl': close_hand(k)

# --- hammer: the haft tapers to the hand, a striking face looks along the arm ----------------------------------------
HOLD, S = -.26, HAMMER * HEIGHT                                  # place of the hand on the haft, in the piece's own length of 1
ham = O['hammer']
for v in ham.data.vertices:
    if v.co.z < .28 and math.hypot(v.co.x, v.co.y) < .08:        # the head stays as it is
        k = np.interp(v.co.z, [-.45, .275], [.021 / .026, 1]); v.co.x *= k; v.co.y *= k
def held(side):
    g = GRIP[side]; z, y = Vector(g['along']), Vector(g['away']); m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    return Matrix.Translation(g['at']) @ m @ Matrix.Scale(S, 4) @ Matrix.Translation((0, 0, -HOLD))
ham.data.transform(held('r')); GRIP['hammer'] = {'head': (.38 - HOLD) * S, 'end': (-.499 - HOLD) * S}

# --- tongs on the back of the belt, leaning on the trousers ------------------------------------------------------------
p = points(body); skin = BVHTree.FromPolygons([Vector(x) for x in p], [tuple(f.vertices) for f in body.data.polygons])
tongs = O['tongs']; s = TONGS * HEIGHT; best = None
bm = bmesh.new(); bm.from_mesh(tongs.data); todo = set(bm.verts)  # the rivet and plate on the side of the cloth are never seen
while todo:
    st = [todo.pop()]; isl = list(st)
    while st:
        for w in {w for e in st.pop().link_edges for w in e.verts} & todo: todo.remove(w); st.append(w); isl.append(w)
    if max(v.co.x for v in isl) < -.015: bmesh.ops.delete(bm, geom=isl, context='VERTS')
bm.to_mesh(tongs.data); bm.free()
for lean in range(-4, 13):                                       # the lean that brings the tips closest to the cloth
    m = Matrix.Translation((0, 0, .58 * HEIGHT)) @ rot(-lean, 'X') @ rot(90, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -.35)); q = [m @ v.co for v in tongs.data.vertices]
    gap = [v.y - h.y for v in q if (h := skin.ray_cast(Vector((v.x, 2, v.z)), Vector((0, -1, 0)))[0])]
    push = .001 - min(gap); far = np.mean(gap) + push
    if best is None or far < best[0]: best = far, lean, push, m
tongs.data.transform(Matrix.Translation((0, best[2], 0)) @ best[3]); print('tongs lean', best[1], 'mean gap', round(float(best[0]), 3))

# --- cap: hair is pressed inside it, and away with what nobody can see ---------------------------------------------------
cap = O['cap']; k = HEIGHT / .879                                # sizes and place as in ../light/make_set.py
band = p[(p[:, 2] > .925 * HEIGHT) & (p[:, 2] < .965 * HEIGHT) & (abs(p[:, 0]) < .3)]; cx, cy = (band[:, 0].min() + band[:, 0].max()) / 2, (band[:, 1].min() + band[:, 1].max()) / 2
seat = Matrix.Translation((cx, cy + .004 * k, .981 * HEIGHT)) @ rot(-90, 'Z') @ rot(-7, 'Y') @ Matrix.Diagonal((CAP * HEIGHT, CAP * HEIGHT, CAP * HEIGHT * .88, 1))
tree = BVHTree.FromPolygons([v.co for v in cap.data.vertices], [tuple(f.vertices) for f in cap.data.polygons]); back = seat.inverted(); mid_ = Vector((0, 0, -.30)); tucked = 0
for v in body.data.vertices:
    d = back @ v.co - mid_
    if d.z < .03 or d.length > 3: continue
    h = tree.ray_cast(mid_ + d.normalized() * 3, -d.normalized())[0]
    if h and d.length > (r := (h - mid_).length) * .93: v.co = seat @ (mid_ + d.normalized() * r * .93); tucked += 1
cap.data.transform(seat)
# head and cap move as one: a face from which no ray gets out between them is never seen
bm, hb = bmesh.new(), bmesh.new(); bm.from_mesh(body.data); hb.from_mesh(cap.data); bm.normal_update(); hb.normal_update()
walls = [BVHTree.FromBMesh(bm), BVHTree.FromBMesh(hb)]
i = np.arange(400) + .5; z = 1 - 2 * i / 400; w = i * math.pi * (1 + 5 ** .5); r = np.sqrt(1 - z * z)
RAYS = [Vector(t) for t in zip(r * np.cos(w), r * np.sin(w), z)]
def seen(f):
    c = f.calc_center_median()
    for q in [c] + [c.lerp(v.co, .9) for v in f.verts]:
        q = q + f.normal * .0015
        if any(d.dot(f.normal) > .05 and not any(t.ray_cast(q, d)[0] for t in walls) for d in RAYS): return True
    return False
gone = [[f for f in m_.faces if min(v.co.z for v in f.verts) > .86 * HEIGHT and abs(f.calc_center_median().x) < .25 and not seen(f)] for m_ in (bm, hb)]
# the trousers high under the front of the apron: legs move, but no camera looks up there
gone[0] += [f for f in bm.faces if all(.52 < v.co.z < .73 and v.co.y < .03 and abs(v.co.x) < .2 for v in f.verts) and not seen(f)]
print('hidden in body', sum(len(f.verts) - 2 for f in gone[0])); bmesh.ops.delete(bm, geom=gone[0], context='FACES')
# folds of the trousers and boots too small to see pay for the closed hands
before = sum(len(f.verts) - 2 for f in bm.faces)
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.z < .72], dist=TINY); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
print('tiny folds merged', before - sum(len(f.verts) - 2 for f in bm.faces), 'triangles')
print('hidden in cap', sum(len(f.verts) - 2 for f in gone[1])); bmesh.ops.delete(hb, geom=gone[1], context='FACES')
for m_, o_ in ((bm, body), (hb, cap)): m_.to_mesh(o_.data); m_.free(); o_.data.update()
print('hair tucked', tucked)

# --- one mesh ---------------------------------------------------------------------------------------------------------
for i, k in enumerate(PIECES):
    part = O[k].data.attributes.new('part', 'INT', 'POINT')
    for d in part.data: d.value = i
bpy.ops.object.select_all(action='DESELECT')
for o in O.values(): o.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); o = body; me = o.data; o.name = me.name = 'DwarvenSmith'
print('JOINED', count(o), 'triangles with one hammer')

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
    if isl[0].verts[0][part] == 0 and c.z > 1.17 and abs(c.x) < .11 and c.y < -.02:
        for f in isl:
            for l in f.loops: l[lay].uv *= 1.5
bm.to_mesh(me); bm.free(); print('UV islands', islands)
uv_edit(lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0025, shape_method='CONCAVE'))

# --- bake the four texture sets into one --------------------------------------------------------------------------------
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
b = sc.render.bake; b.use_selected_to_active = False; b.margin = 8; b.use_clear = True; b.target = 'IMAGE_TEXTURES'
imgs = {}
for k in ('color', 'normal', 'orm'):
    im = bpy.data.images.new('smith_' + k, SIZE, SIZE, alpha=True); im.generated_color = (0, 0, 0, 0)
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
mat = bpy.data.materials.new('M_DwarvenSmith'); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
T = {}
for k in imgs: T[k] = nt.nodes.new('ShaderNodeTexImage'); T[k].image = imgs[k]
sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(T['color'].outputs[0], bs.inputs['Base Color']); nt.links.new(T['orm'].outputs[0], sep.inputs[0])
nt.links.new(sep.outputs[1], bs.inputs['Roughness']); nt.links.new(sep.outputs[2], bs.inputs['Metallic'])
nt.links.new(T['normal'].outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
me.materials.clear(); me.materials.append(mat)
for q in me.polygons: q.material_index = 0
me.uv_layers.remove(me.uv_layers['src'])
# the second hammer: a turned copy, never mirrored, so the normal picture stays right
bm = bmesh.new(); bm.from_mesh(me); part = bm.verts.layers.int['part']; mv = held('l') @ held('r').inverted()
new = bmesh.ops.duplicate(bm, geom=list({g for f in bm.faces if f.verts[0][part] == 3 for g in [f, *f.edges, *f.verts]}))['geom']; new = list({v for v in new if isinstance(v, bmesh.types.BMVert)})
bmesh.ops.transform(bm, matrix=mv, verts=new)
for v in new: v[part] = 4
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.outliner.orphans_purge(do_recursive=True)
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'smith-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'smith-joined.glb'), export_format='GLB', export_tangents=True)
c = points(o); print('SAVED', count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
