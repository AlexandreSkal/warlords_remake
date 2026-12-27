"""Join the light body and wings of the Firebat in one mesh with one texture set, and cut its mouth open (T527; from the Dragon, T506).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <light-set.glb of model/light> <out dir> [--draft]
The pieces stay where the accepted light set has them. Metres, span 2.88 m, facing -Y, belly on the floor.
The inner edge of the wing skin, which ended beside the body, goes on into it (`reach`), so no light shows there in a beat.
The right wing is baked and mirrored after that: both share their part of the picture, which leaves more pixels.
The light body is closed all round. The firebat spits fire, so the skin is parted along the painted mouth, and a palate
and a floor of the mouth go inside; with the jaw shut nothing of that shows.
Writes aafb-joined.blend and .glb. Vertex attributes: `part`, the index in PARTS of firebat.py; `jaw`, 1 on the lower jaw.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from bake import _pixels
from firebat import LIGHT, MOUTH, PARTS, TURN

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)
SNAP = .002                                                                                    # a corner this close to the mouth line moves on to it, so fewer faces are cut


def dark_spot(o, n=12):
    """A place of n x n pixels in the picture of the body, as dark and red as the inside of a mouth."""
    nt = o.data.materials[0].node_tree; bs = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); im = bs.inputs['Base Color'].links[0].from_node.image
    a = _pixels(im)[..., :3]; h, w = (k // n for k in a.shape[:2]); c = a[:h * n, :w * n].reshape(h, n, w, n, 3); mean, rough = c.mean((1, 3)), c.std((1, 3)).max(-1)
    miss = np.abs(mean - (.36, .05, .05)).sum(-1) + 2 * rough; i, j = np.unravel_index(miss.argmin(), miss.shape); print('MOUTH colour', mean[i, j].round(2), 'at', i, j)
    return Vector(((j + .5) * n / a.shape[1], (i + .5) * n / a.shape[0])), n * .3 / a.shape[1]


def open_mouth(o):
    line = lambda y: float(np.interp(y, *zip(*MOUTH))); corner = MOUTH[-1][0]; spot, r = dark_spot(o)
    bm = bmesh.new(); bm.from_mesh(o.data); jaw = bm.verts.layers.int.new('jaw'); uv = bm.loops.layers.uv['src']; before = len(bm.faces)
    off = lambda v: v.co.z - line(v.co.y); ahead = lambda v: v.co.y < corner + .004
    for v in bm.verts:
        if ahead(v) and abs(off(v)) < SNAP: v.co.z = line(v.co.y)
    on = {v for v in bm.verts if ahead(v) and abs(off(v)) < 1e-6}
    for e in [e for e in bm.edges if ahead(e.verts[0]) and ahead(e.verts[1]) and not on & set(e.verts) and off(e.verts[0]) * off(e.verts[1]) < 0]:
        a, b = e.verts; lo, hi = 0., 1.
        for _ in range(30):
            t = (lo + hi) / 2; q = a.co.lerp(b.co, t); lo, hi = (t, hi) if (q.z - line(q.y)) * off(a) > 0 else (lo, t)
        on.add(bmesh.utils.edge_split(e, a, lo)[1])
    for f in list(bm.faces):
        two = [v for v in f.verts if v in on]
        if len(f.verts) > 3 and len(two) == 2 and not bm.edges.get(two): bmesh.utils.face_split(f, *two)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    lip = [e for e in bm.edges if e.verts[0] in on and e.verts[1] in on and {(sum(off(v) for v in f.verts) > 0) for f in e.link_faces} == {True, False}]
    ends = [v for v in {v for e in lip for v in e.verts} if sum(e in lip for e in v.link_edges) == 1]; ways = sum(sum(e in lip for e in v.link_edges) > 2 for v in on)
    print('LIP', len(lip), 'edges, ends', [tuple(round(x, 3) for x in v.co) for v in ends], 'forks', ways); assert len(ends) == 2 and not ways and ends[0].co.x * ends[1].co.x < 0
    walk = [max(ends, key=lambda v: v.co.x)]; left = set(lip)                                   # from the left corner round the snout to the right one
    while left: e = next(e for e in walk[-1].link_edges if e in left); left.remove(e); walk.append(e.other_vert(walk[-1]))
    places = [v.co.copy() for v in walk]; bmesh.ops.split_edges(bm, edges=lip)
    for f in bm.faces:
        c = f.calc_center_median()
        if c.y < corner + .004 and c.z < line(c.y):
            for v in f.verts:
                if (v.co - places[0]).length > 1e-5 and (v.co - places[-1]).length > 1e-5: v[jaw] = 1
    cut = len(bm.faces)
    # Palate and floor: a strip from side to side, a little inside the lips.
    half = len(places) // 2; rows = [0, *np.linspace(0, half, 5).round().astype(int)[1:-1]]; pairs = [(places[i], places[-1 - i]) for i in rows]; tip = places[half]; back = Vector((0, .005, 0))
    for low in (0, 1):
        drop = Vector((0, 0, -.001 if low else .001)); made = []
        for i, (a, b) in enumerate(pairs):
            row = [bm.verts.new(((p * .94 + q * .06) if i else p.lerp(q, .1) + back) + (drop if i else Vector()) ) for p, q in ((a, b), (b, a))]; made.append(row)
        end = bm.verts.new(tip + Vector((0, .002, 0)) + drop); faces = []
        for (a, b), (c, d) in zip(made, made[1:]): faces += [bm.faces.new(q) for q in ((a, b, d), (a, d, c))]
        faces.append(bm.faces.new((*made[-1], end)))
        for f in faces:
            f.normal_update()
            if (f.normal.z > 0) != bool(low): f.normal_flip()
            for l, d in zip(f.loops, ((-1, -1), (1, -1), (0, 1))): l[uv].uv = spot + Vector(d) * r
        if low:
            for v in [v for row in made[1:] for v in row] + [end]: v[jaw] = 1
    print('MOUTH cut', cut - before, 'inside', len(bm.faces) - cut, 'triangles more'); bm.to_mesh(o.data); bm.free(); o.data.update()


def reach(wing, body, deep=.012, wide=.12, rear=.085):
    """Pull the inner edge of the skin of the right wing into the body; the pull fades out over `wide` metres, and before the rear corner."""
    skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons]); vs = wing.data.vertices; q = np.array([v.co for v in vs])
    ys = np.linspace(-.075, rear, 12); edge = []; pull = []
    for y in ys:
        near = q[(abs(q[:, 1] - y) < .018) & (q[:, 0] > -.32)]; p = near[near[:, 0].argmax()]; hit = skin.ray_cast(Vector((-1, y, p[2])), Vector((1, 0, 0)))[0]
        edge.append(p[0]); pull.append(max(hit.x + deep - p[0], 0))
    print('SKIN gap closed, cm', (np.array(pull) * 100).round(1)); far = 0
    for v in vs:
        y = v.co.y
        if v.co.x < -.40 or y < ys[0]: continue
        t = np.clip((np.interp(y, ys, edge) - v.co.x) / wide, 0, 1); d = np.interp(y, ys, pull) * (1 - t * t * (3 - 2 * t)); v.co.x += d; far = max(far, d)
    print('SKIN moved at most', round(far * 100, 1), 'cm')


os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update(); got = {}
for x in list(bpy.data.objects):
    if x.type != 'MESH': bpy.data.objects.remove(x); continue
    m = x.matrix_world.copy(); x.parent = None; x.data.transform(TURN @ m); x.matrix_world = Matrix(); got[x.name] = x
bpy.data.objects.remove(got.pop(LIGHT['wing_l'])); body, wing = got[LIGHT['body']], got[LIGHT['wing_r']]
drop = -ju.points(body)[:, 2].min()
for x in (body, wing): x.data.transform(Matrix.Translation((0, 0, drop))); ju.weld(x)
open_mouth(body); reach(wing, body); wing.data.attributes.new('jaw', 'INT', 'POINT')
o = ju.join([body, wing], 'Firebat')                                                             # the order of PARTS
# more picture for the wing, which the game camera sees most, and for the head
ju.one_texture(o, 'aafb', SIZE, SMALL, lambda c, part: part == 1 or c.y < -.30, gain=1.25, layout=ju.charts)

bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; own = [f for f in bm.faces if f.verts[0][lay] == 1]
new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']
for v in new:
    if isinstance(v, bmesh.types.BMVert): v.co.x *= -1; v[lay] = PARTS.index('wing_l')
bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)]); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'aafb-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'aafb-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(c), 'points', c.min(0).round(3), c.max(0).round(3), 'dropped', round(drop, 4))
