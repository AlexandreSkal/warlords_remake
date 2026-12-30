"""Light model of the Titan: rider, lizard with its harness, standard and grip in one mesh and one texture set, baked from the high parts (T676).

    blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <folder with the high parts> <out dir> [size of the picture, 2048]

Lizard and harness are closed with voxels into one skin, so cloth, straps and iron sheets need no meshes of their own; the rider is closed the same way. Each part is baked
only from its own high models: nothing of the rider lands on the saddle. Metres, front -Y, claws on the floor. The vertex attribute `part` keeps which part a point is of:
0 lizard, 1 rider, 2 poles, 3 banner, 4 skull on his left, 5 skull on his right, 6 grip. Writes titan-light.glb and .blend, prints STATS.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../high'), os.path.join(HERE, '../../../../pipeline/tools')]
import put, join_unit as ju
from bake import _pixels, _fill
src, out, *size = sys.argv[sys.argv.index('--') + 1:]; size = int(size[0]) if size else 2048; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; high = {}
for n, m in put.PLACE.items():
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, n + '.glb')); high[n] = []
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type != 'MESH': continue
        w = m @ o.matrix_world; o.parent = None; o.matrix_world = Matrix(); o.data.transform(w); high[n].append(o)
        if w.determinant() < 0: o.data.flip_normals()
    for o in [o for o in bpy.data.objects if o not in old and o.type != 'MESH']: bpy.data.objects.remove(o)
named = lambda k: [o for o in high['standard-high'] if o.name.startswith(k)]


def only(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def closed(objects, voxel, name, solid=0):
    """One closed skin round the objects; solid: open sheets get that thickness first."""
    parts = []
    for o in objects:
        q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); q.data.materials.clear(); parts.append(q); only(q)
        bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(q.data); bm.free()
        if solid: m = q.modifiers.new('s', 'SOLIDIFY'); m.thickness = solid; m.offset = -1; bpy.ops.object.modifier_apply(modifier='s')
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in parts]; bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]; o.name = o.data.name = name; o.data.remesh_voxel_size = voxel; o.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh(); keep_large(o); return o
def keep_large(o, share=.04):
    bm = bmesh.new(); bm.from_mesh(o.data); left = set(bm.verts); parts = []
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().link_edges:
                for v in e.verts:
                    if v in left: left.remove(v); todo.append(v); part.append(v)
        parts.append(part)
    most = max(map(len, parts)); gone = [v for p in parts if len(p) < share * most for v in p]; print(o.name, 'pieces', len(parts), 'dropped points', len(gone)); bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(o.data); bm.free()
def smooth(o, times, where):
    bm = bmesh.new(); bm.from_mesh(o.data); vs = [v for v in bm.verts if where(v.co)]
    for _ in range(times): bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(o.data); bm.free()
def reduce(o, target, swell=()):
    """Collapse to `target` triangles; balls (centre, radius, gain) swell before it, so what lies in them keeps more."""
    def ball(c, r, g):
        t = np.linspace(0, 1, 2001); a, b = t * r, t * r * (1 + (g - 1) * (1 - t * t * (3 - 2 * t))); assert (np.diff(b) > 0).all(), 'gain too large'; c = np.array(c)
        def go(p, back):
            d = p - c; q = np.linalg.norm(d, axis=1); x, y = (b, a) if back else (a, b); k = np.ones(len(p)); n = (q < r) & (q > 1e-9); k[n] = np.interp(q[n], x, y) / q[n]; return c + d * k[:, None]
        return go
    def move(f): p = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', p); o.data.vertices.foreach_set('co', f(p.reshape(-1, 3)).ravel()); o.data.update()
    balls = [ball(*s) for s in swell]; [move(lambda p: b(p, False)) for b in balls]; only(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, target / tris(o)); bpy.ops.object.modifier_apply(modifier='d'); [move(lambda p: b(p, True)) for b in balls[::-1]]
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.validate(); print('LOW', o.name, tris(o))


B, S = put.BIG, put.SEAT; on = lambda x, y, z: (S.x + x * B, S.y + y * B, S.z + z * B)
lizard = closed(high['mount-metres'] + high['harness-high'], .0085, 'lizard'); smooth(lizard, 3, lambda c: c.y > -.95)
reduce(lizard, 2560, [((0, -1.10, .46), .42, 1.55)] + [((s * .28, y, .04), .16, 1.25) for s in (1, -1) for y in (-.82, -.02)])
rider = closed(high['seated-high'], .0055, 'rider', .013); smooth(rider, 4, lambda c: c.z < on(0, 0, .62)[2])         # open sheets with a thickness: what is inside goes away again by rays
reduce(rider, 16000); whole = lizard.data.copy(); ju.drop_hidden([rider, lizard], lambda c: c.z > S.z - .42 * B, 160); lizard.data = whole; keep_large(rider, .02)
reduce(rider, 2060, [(on(0, -.10, .92), .27, 1.75)] + [(on(s * .19, -.42, .34), .11, 1.35) for s in (1, -1)])
skulls = []
for k in (1, -1): q = closed(named(f'skull{k}'), .006, f'low-skull{k}'); reduce(q, 330); skulls.append(q)


def tube(name, line, n, caps=True):
    """line: points and radius, in the order from the bottom up."""
    bm = bmesh.new(); rings = []; P = [Vector(p) for p, _ in line]; ref = Vector((0, 1, 0))
    for i, (p, r) in enumerate(line):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(ref).normalized(); w = d.cross(u); rings.append([bm.verts.new(P[i] + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
    if caps: bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


T = put.STANDARD; px = lambda x, y, d=0: T @ Vector((d / 1950, (x - 1023) / 1950, (1440 - y) / 1950)); u_ = T.to_scale().x / 1950; poles = []       # pixels of views/standard, as in make_standard.py
for k in (1, -1):
    at = lambda y: 1023 + k * (336 - .3005 * (y - 480)); poles.append(tube(f'low-pole{k}', [(px(1023 + k * 40, 1915, -k * 8), 14 * u_), (px(1023 + k * 32, 1735, -k * 8), 32 * u_), (px(1023 + k * 50, 1480, -k * 10), 41 * u_), (px(at(1200), 1200), 40 * u_), (px(at(800), 800), 39 * u_), (px(at(330), 330), 40 * u_)], 6))
    poles.append(tube(f'low-cord{k}', [(px(1023 + k * 232, 376), 21 * u_), (px(1023 + k * 268, 344), 15 * u_), (px(1023 + k * 350, 300), 12 * u_)], 4))
poles.append(tube('low-belt', [(px(1023, 1552), 58 * u_), (px(1023, 1480), 78 * u_), (px(1023, 1412), 80 * u_)], 8)); belt = poles[-1]
for v in belt.data.vertices: c = T.inverted() @ v.co; c.x *= .62; v.co = T @ c
# the cloth: its outline, simplified, with a few points inside so that it can hang and swing; front and back
cloth = named('banner')[0]; inv = T.inverted(); P = np.array([inv @ v.co for v in cloth.data.vertices]); X, Y, D = P[:, 1] * 1950 + 1023, 1440 - P[:, 2] * 1950, P[:, 0] * 1950
from PIL import Image, ImageDraw
im = Image.new('1', (2048, 2048)); pen = ImageDraw.Draw(im); lp = np.array([l.vertex_index for l in cloth.data.loops])
for p in cloth.data.polygons: pen.polygon([(X[lp[i]], Y[lp[i]]) for i in p.loop_indices], fill=1)
full = np.array(im); rows = np.arange(368, 1148, 1)
def edge(side):
    e = []
    for y in rows: x = np.where(full[int(y)])[0]; e.append((x.max() if side > 0 else x.min()) if len(x) else 1023)
    return np.array(e, float)
def simple(x, y, tol):
    keep = [0, len(x) - 1]; todo = [(0, len(x) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        i = np.arange(a + 1, b); off = abs(x[i] - np.interp(y[i], [y[a], y[b]], [x[a], x[b]])); j = off.argmax()
        if off[j] > tol: keep.append(i[j]); todo += [(a, i[j]), (i[j], b)]
    return sorted(keep)
L_, R_ = edge(-1), edge(1); top = [(x, np.where(full[:, x])[0].min() + 2) for x in range(int(L_[40]) + 12, int(R_[40]) - 11, 82)]
right = [(R_[i], rows[i]) for i in simple(R_, rows, 15) if rows[i] > 400]; left = [(L_[i], rows[i]) for i in simple(L_, rows, 15) if rows[i] > 400]; ring = top + right + left[::-1]; ring = [p for i, p in enumerate(ring) if i == 0 or math.dist(p, ring[i - 1]) > 9]; print('outline of the cloth', len(ring))
inside = [(x, y) for y in (480, 600, 720, 860) for x in (880, 950, 1023, 1096, 1166) if full[y, max(x - 40, 0):x + 40].all()]
from mathutils.geometry import delaunay_2d_cdt
vs, _, fs, *_ = delaunay_2d_cdt([Vector(p) for p in ring + inside], [], [list(range(len(ring)))], 1, 1e-4); depth = lambda x, y: float(np.mean(D[np.argsort((X - x) ** 2 + (Y - y) ** 2)[:12]])); bm = bmesh.new()
for off, flip in ((3, 0), (-3, 1)):
    w = [bm.verts.new(px(p.x, p.y, depth(p.x, p.y) + off)) for p in vs]
    for f in fs: bm.faces.new([w[i] for i in (f[::-1] if flip else f)])
bm.normal_update(); front_ = [f for f in bm.faces][0]
if front_.normal.y > 0: [f.normal_flip() for f in bm.faces]
bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new('low-banner'); bm.to_mesh(me); bm.free(); banner = bpy.data.objects.new('low-banner', me); sc.collection.objects.link(banner)
G = put.GRIP; grip = tube('low-grip', [(G + Vector((t * .335, -.012 * (1 - t * t), .018 * t * t - .012)) * B, r * B) for t, r in ((-1, .022), (-.93, .040), (-.5, .031), (0, .037), (.5, .031), (.93, .040), (1, .022))], 6)
def one(name, objects): only(objects[0]); [o.select_set(True) for o in objects]; bpy.ops.object.join() if len(objects) > 1 else None; objects[0].name = objects[0].data.name = name; return objects[0]
low = [lizard, rider, one('poles', poles), banner, *skulls, grip]; names = [o.name for o in low]; print('PARTS', {o.name: tris(o) for o in low}, sum(map(tris, low)))

# --- pictures: one layout, then every part gets its paint from its own high models
HIGH = [high['mount-metres'] + high['harness-high'], high['seated-high'], named('pole') + named('cord') + named('belt'), named('banner'), named('skull1'), named('skull-1'), high['grip-high']]; RAY = [(.034, .100), (.022, .055), (.02, .05), (.008, .016), (.012, .03), (.012, .03), (.012, .03)]
for o in low:
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.materials.clear()
unit = ju.join(low, 'SM_TitanOrc'); unit.data.uv_layers.new(name='UVMap'); ju.charts(unit, .45, 10); me = unit.data
def uv_edit(f): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); f(); bpy.ops.object.mode_set(mode='OBJECT')
uv_edit(bpy.ops.uv.average_islands_scale); bm = bmesh.new(); bm.from_mesh(me); lay = bm.loops.layers.uv.active; part = bm.verts.layers.int['part']; todo = set(bm.faces); face_ = Vector(on(0, -.16, .90)); beast = Vector((0, -1.12, .48))
while todo:
    st = [todo.pop()]; isl = list(st)
    while st:
        for l in st.pop().loops:
            for k in [x for x in l.edge.link_loops if x != l]:
                if k.face in todo and (l[lay].uv - k.link_loop_next[lay].uv).length < 1e-5: todo.remove(k.face); st.append(k.face); isl.append(k.face)
    c = sum((f.calc_center_median() for f in isl), Vector()) / len(isl); p = isl[0].verts[0][part]; g = {0: 1.35 if (c - beast).length < .26 else .85, 1: 1.7 if (c - face_).length < .20 else 1.05, 2: .7, 3: 1.0, 4: 1.35, 5: 1.35, 6: .8}[p]
    if sum(f.normal.z * f.calc_area() for f in isl) < -.8 * sum(f.calc_area() for f in isl): g *= .6                     # what only the ground sees
    for f in isl:
        for l in f.loops: l[lay].uv *= g
bm.to_mesh(me); bm.free(); uv_edit(lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0025, shape_method='CONCAVE'))
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(62)); mat = bpy.data.materials.new('M_TitanOrc'); mat.use_nodes = True; nt = mat.node_tree; me.materials.clear(); me.materials.append(mat); bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tex = {}
for k in ('color', 'normal', 'rough', 'metal'):
    i = bpy.data.images.new('T_TitanOrc_' + k, size, size, alpha=True); i.generated_color = (0, 0, 0, 0); i.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; tex[k] = nt.nodes.new('ShaderNodeTexImage'); tex[k].image = i
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1; b = sc.render.bake; b.use_selected_to_active = True; b.margin = 0; b.use_clear = False
ident = np.array([a.value for a in me.attributes['part'].data]); pieces = []
for i in range(len(low := names)):                                                                            # one object for each part, same layout
    q = unit.copy(); q.data = me.copy(); sc.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); lay = bm.verts.layers.int['part']; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] != i], context='VERTS'); bm.to_mesh(q.data); bm.free(); pieces.append(q)
unit.hide_render = True; mats = {}
for o in [o for h in high.values() for o in h]:
    for m in o.data.materials:
        if m.name in mats: continue
        t = m.node_tree; B_ = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); O = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); mats[m.name] = (t, B_, O, t.nodes.new('ShaderNodeEmission'))
for k, socket in (('color', 'Base Color'), ('rough', 'Roughness'), ('metal', 'Metallic'), ('normal', None)):
    for t, B_, O, E in mats.values():
        if not socket: t.links.new(B_.outputs[0], O.inputs[0]); continue
        s = B_.inputs[socket]; [t.links.remove(l) for l in list(E.inputs[0].links)]
        if s.links: t.links.new(s.links[0].from_socket, E.inputs[0])
        else: E.inputs[0].default_value = tuple(s.default_value) if k == 'color' else (s.default_value,) * 3 + (1,)
        t.links.new(E.outputs[0], O.inputs[0])
    nt.nodes.active = tex[k]
    for n in nt.nodes: n.select = n == tex[k]
    for q, hs, (ext, reach) in zip(pieces, HIGH, RAY):
        assert hs, 'no high part'
        for o in sc.objects: o.hide_render = o != q and o not in hs
        bpy.ops.object.select_all(action='DESELECT'); [h.select_set(True) for h in hs]; q.select_set(True); bpy.context.view_layer.objects.active = q; b.cage_extrusion, b.max_ray_distance = ext, reach; bpy.ops.object.bake(type='EMIT' if socket else 'NORMAL')
    i = tex[k].image; a = _pixels(i); hit = a[..., 3] > .5
    if k == 'color': print('texture used', round(float(hit.mean()), 2))
    if k == 'rough': a[..., 0] = np.maximum(a[..., 0], .45); i.pixels.foreach_set(a.ravel())
    if k == 'normal':                                                                                         # margins by hand: the nearest baked colour
        for _ in range(6):
            for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): r = np.roll(a, d, ax); h = np.roll(hit, d, ax) & ~hit; a[h] = r[h]; hit = hit | h
        a[~hit] = (.5, .5, 1, 1); a[..., 3] = 1; i.pixels.foreach_set(a.ravel())
    else: _fill(i, hit)
    i.update()
orm = bpy.data.images.new('T_TitanOrc_orm', size, size, alpha=False); orm.colorspace_settings.name = 'Non-Color'; a = np.ones((size, size, 4), np.float32); a[..., 1] = _pixels(tex['rough'].image)[..., 0]; a[..., 2] = _pixels(tex['metal'].image)[..., 0]; orm.pixels.foreach_set(a.ravel()); orm.update()
for i in (orm, tex['normal'].image): i.scale(size // 2, size // 2)
for i in (orm, tex['normal'].image, tex['color'].image): i.pack()
nt.nodes.remove(tex['rough']); nt.nodes.remove(tex['metal']); n = nt.nodes.new('ShaderNodeTexImage'); n.image = orm; sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap')
for a, c in ((tex['color'].outputs[0], bs.inputs['Base Color']), (n.outputs[0], sep.inputs[0]), (sep.outputs[1], bs.inputs['Roughness']), (sep.outputs[2], bs.inputs['Metallic']), (tex['normal'].outputs[0], nm.inputs['Color']), (nm.outputs[0], bs.inputs['Normal'])): nt.links.new(a, c)
for o in [o for o in bpy.data.objects if o != unit]: bpy.data.objects.remove(o)
unit.hide_render = False; bpy.ops.outliner.orphans_purge(do_recursive=True); only(unit)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'titan-light.glb'), use_selection=True, export_format='GLB', export_tangents=True, export_attributes=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'titan-light.blend'), compress=True)
print('STATS', json.dumps({'triangles': tris(unit), 'vertices': len(me.vertices), 'parts': {n: int(sum(ident[p.vertices[0]] == i for p in me.polygons)) for i, n in enumerate(names)}}))
