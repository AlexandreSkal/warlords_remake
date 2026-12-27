"""Join the light body and wings of the Griffon in one mesh with one texture set, with a beak that opens (T507).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <light-set.glb of model/light> <out dir> [--draft]
The pieces stay where the accepted light set has them. Metres, span 3.46 m, facing -Y, paws on the floor.
The beak is cut along the painted mouth line and both halves get a dark inside. What the wings hide inside the body pays
for it. The left wing is baked and mirrored after that: both share the picture.
Writes griffon-joined.blend and .glb. Vertex attributes: `part`, the index in PARTS; `jaw`, 1 on the edge of the lower beak.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from griffon import MOUTH, PARTS, TURN

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update(); got = {}
for x in list(bpy.data.objects):
    if x.type != 'MESH': bpy.data.objects.remove(x); continue
    m = x.matrix_world.copy(); x.parent = None; x.data.transform(TURN @ m); x.matrix_world = Matrix(); got[x.name] = x
bpy.data.objects.remove(got.pop('wing_r')); body, wing = got['body'], got['wing_l']
drop = -ju.points(body)[:, 2].min()
for x in (body, wing): x.data.transform(Matrix.Translation((0, 0, drop))); ju.weld(x)


def flat(name, colour, data):
    im = bpy.data.images.new(name, 8, 8); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; im.pixels.foreach_set(np.tile(np.array((*colour, 1), np.float32), 64)); im.update(); im.pack(); return im


def open_beak(o):
    """Cut both cheeks along MOUTH, part the edges there and close each half with a dark strip from side to side."""
    mat = bpy.data.materials.new('mouth'); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for k, im in (('Base Color', flat('mouth_color', (.20, .045, .035), False)), ('Roughness', flat('mouth_orm', (1, .7, 0), True))):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], bs.inputs[k])
    o.data.materials.append(mat); bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv['src']; jaw = bm.verts.layers.int.new('jaw'); line = [Vector((0, y, z + drop)) for y, z in MOUTH]
    before = sum(len(f.verts) - 2 for f in bm.faces)
    ys, zs = [q.y for q in line], [q.z for q in line]; corner = ys[-1]; slope = (zs[-1] - zs[-2]) / (ys[-1] - ys[-2])
    height = lambda c: c.z - (np.interp(c.y, ys, zs) if c.y < corner else zs[-1] + slope * (c.y - corner))      # over the mouth line; the corner is passed first and cut back below
    here = lambda c: ys[0] - .002 < c.y < corner + .05 and 1.1 < c.z < 1.26
    way = lambda e, k: e.verts[0].co.lerp(e.verts[1].co, k)
    on = {v for v in bm.verts if here(v.co) and v.co.y < corner and abs(height(v.co)) < .002}
    front = {f for v in bm.verts if here(v.co) and v.co.y < corner for f in v.link_faces} | {f for f in bm.faces if here(f.calc_center_median())}
    for e in {e for f in front for e in f.edges}:
        if set(e.verts) & on: continue
        ks = np.linspace(0, 1, 65); hs = [height(way(e, k)) for k in ks]
        i = next((i for i in range(64) if hs[i] * hs[i + 1] < 0 and here(way(e, ks[i]))), None)
        if i is not None: on.add(bmesh.utils.edge_split(e, e.verts[0], float(ks[i] + (ks[i + 1] - ks[i]) * hs[i] / (hs[i] - hs[i + 1])))[1])
    cut = []
    for f in list({f for v in on for f in v.link_faces}):
        two = [v for v in f.verts if v in on]
        if len(two) != 2 or min(v.co.y for v in two) > corner: continue
        e = bm.edges.get(two)
        if e is None: bmesh.utils.face_split(f, *two); e = bm.edges.get(two)
        if e not in cut: cut.append(e)
    for e in list(cut):                                                                              # the last edge runs past the corner: end there
        v, w = sorted(e.verts, key=lambda v: v.co.y)
        if w.co.y > corner + .004 and v.co.y < corner - .004:
            new, mid = bmesh.utils.edge_split(e, v, (corner - v.co.y) / (w.co.y - v.co.y)); cut.remove(e); cut.append(bm.edges.get((v, mid)))
        elif v.co.y >= corner - .004: cut.remove(e)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    print('mouth edges', sorted(tuple(round(k, 3) for v in e.verts for k in v.co) for e in cut))
    bmesh.ops.split_edges(bm, edges=cut); rim = [e for e in bm.edges if len(e.link_faces) == 1]; assert rim, 'the mouth did not open'
    lower = lambda e: height(e.link_faces[0].calc_center_median()) < 0
    halves = {True: [e for e in rim if lower(e)], False: [e for e in rim if not lower(e)]}
    for low, edges in halves.items():
        pts = {v for e in edges for v in e.verts}
        if low:
            for v in pts: v[jaw] = 1
        l, r = (sorted((v for v in pts if v.co.x * k > .001), key=lambda v: v.co.y) for k in (1, -1)); tip = [v for v in pts if abs(v.co.x) <= .001]
        print('lower' if low else 'upper', 'rim', len(edges), 'left', len(l), 'right', len(r), 'tip', len(tip)); chain = [min(tip, key=lambda v: v.co.y)] if tip else []
        i = j = 0; new = []
        if chain: new.append((chain[0], l[0], r[0]))
        while i < len(l) - 1 or j < len(r) - 1:
            if j == len(r) - 1 or (i < len(l) - 1 and l[i + 1].co.y < r[j + 1].co.y): new.append((l[i], l[i + 1], r[j])); i += 1
            else: new.append((l[i], r[j + 1], r[j])); j += 1
        for vs in new:
            f = bm.faces.new(vs); f.normal_update(); f.material_index = len(o.data.materials) - 1; f.smooth = True
            if (f.normal.z > 0) != low: f.normal_flip()
            for q in f.loops: q[uv].uv = (.5 + q.vert.co.x * 3, .5 + (q.vert.co.y + .97) * 3)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index: e.smooth = False
    print('beak', sum(len(f.verts) - 2 for f in bm.faces) - before, 'more triangles; open edges', sum(len(e.link_faces) != 2 for e in bm.edges), 'lower rim', sum(v[jaw] for v in bm.verts))
    bm.to_mesh(o.data); bm.free(); o.data.update()


def squeezed(o, least=.45):
    """Faces that got too few pixels in one direction: their smallest scale from metres to picture is under `least` of the usual one."""
    uv = o.data.uv_layers.active.data; small = []
    for p in o.data.polygons:
        a, b, c = (o.data.vertices[v].co for v in p.vertices); x = (b - a).normalized(); y = p.normal.cross(x); s = np.array([[(b - a).dot(x), (c - a).dot(x)], [0, (c - a).dot(y)]])
        u, v, w = (np.array(uv[l].uv) for l in p.loop_indices); small.append(np.linalg.svd(np.stack([v - u, w - u], 1) @ np.linalg.inv(s), compute_uv=False)[-1] if abs(np.linalg.det(s)) > 1e-9 else np.nan)
    small = np.array(small); area = np.array([p.area for p in o.data.polygons]); bad = small < least * np.nanmedian(small)
    print('squeezed faces', bad.sum(), 'part of the surface', round(float(area[bad].sum() / area.sum()), 4)); return bad.sum()


open_beak(body)
ju.drop_hidden([wing, body], lambda c: c.x < .16 and c.y > -.5 and c.z > .9 and c.x > .095, rays=300)      # wing root; the body has no faces there but its skin, which is seen
print('now', ju.count(body), '+ 2 x', ju.count(wing))
o = ju.join([body, wing], 'Griffon')                                                             # the order of PARTS
# more picture for the wing, which the game camera sees most, and for the head
ju.one_texture(o, 'griffon', SIZE, SMALL, lambda c, part: part == 1 or (part == 0 and c.y < -.75 and c.z > 1.0), gain=1.25, layout=lambda x: ju.charts(x, bend=.7))      # with .5 the legs, which are tubes, come out smeared
assert squeezed(o) < 10 and len(ju.folded(o)) < 10, 'texture pieces stretched or on top of each other'

bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; own = [f for f in bm.faces if f.verts[0][lay] == 1]
new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']
for v in new:
    if isinstance(v, bmesh.types.BMVert): v.co.x *= -1; v[lay] = PARTS.index('wing_r')
bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)]); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'griffon-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'griffon-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(c), 'points', c.min(0).round(3), c.max(0).round(3), 'dropped', round(drop, 4))
