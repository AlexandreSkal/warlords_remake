"""Light body or right wing of the Harpy, reduced from the high detail model of Tripo (T542).

blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <body|wing> <high.glb> <out dir> [triangles]

Same way as the Firebat (T523): closed with voxels, reduced with more triangles left on head and claws, baked at 2048 px,
and the body the same on both sides. The colours Tripo shifted go back to those of the approved views.
Axes, each piece 1 long. Both: front +X, up +Z, her left +Y. The root of the wing is at +Y, its tip at -Y.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../daemons/daemon/light'))
from reduce import *
import bake
from mathutils.kdtree import KDTree
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; part, src, out = args[:3]; target = int(args[3]) if len(args) > 3 else dict(body=4100, wing=940)[part]
VIEWS = os.path.join(ROOT, 'content/art/dwarves/aaha/views')
HEAD, HANDS, THICK = 1.7, 1.25, .5                                         # how much larger head and hands count; below 1 the outline of the wing wins over its relief
high = load_high(src)
for im in bpy.data.images: im.name = 'source'                              # calm() looks for the light picture by its name
low = close(high, part + '_light', .0026)
p = points(low); lo, hi = p.min(0), p.max(0); print('BOX', lo.round(3), hi.round(3)); Z = lambda r: lo[2] + r * (hi[2] - lo[2])

if part == 'body':
    smooth(low, (p[:, 2] > Z(.82)) & (p[:, 0] < p[p[:, 2] > Z(.86)][:, 0].max() - .09), 4)      # hair: its relief comes back in the normal picture
    head, hand = p[p[:, 2] > Z(.84)].mean(0), p[abs(p[:, 1]) > hi[1] * .82].mean(0); arm = hi[1]
    warps = [Stretch(1, [(-arm * .80, HANDS), (-arm * .72, 1), (arm * .72, 1), (arm * .80, HANDS)], (hand[0], 0, hand[2])),
             Stretch(2, [(Z(.80), 1), (Z(.87), HEAD)], (head[0], 0, 0))]
    for q in warps: put(low, q.go(points(low)))
    # One half is reduced and mirrored, so both sides are the same to the last corner.
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(low.data); bm.free()
    d = low.modifiers.new('d', 'DECIMATE'); d.ratio = target / 2 / len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
    for q in warps[::-1]: put(low, q.go(points(low), True))
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    for v in bm.verts:
        if v.is_boundary: v.co.y = 0
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(v.co.y) < 1e-6 for v in f.verts)], context='FACES')
    bmesh.ops.mirror(bm, geom=[*bm.verts, *bm.edges, *bm.faces], axis='Y', merge_dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    print('triangles', len(bm.faces), 'open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
    r = (np.array([q.center for q in low.data.polygons])[:, 2] - lo[2]) / (hi[2] - lo[2]); y = abs(np.array([q.center for q in low.data.polygons])[:, 1])
    print('triangles: head', int((r > .84).sum()), 'hands', int((y > arm * .76).sum()), 'feet', int((r < .16).sum()))
else:
    put(low, points(low) * (THICK, 1, 1)); decimate(low, target); put(low, points(low) * (1 / THICK, 1, 1))


def positions(n):
    """Where on the piece every texel lies, and which texels belong to a face (as for the RuneLord, T211)."""
    at = np.zeros((n, n, 3), np.float32); used = np.zeros((n, n), bool); uv = low.data.uv_layers.active.data; low.data.calc_loop_triangles()
    for t in low.data.loop_triangles:
        q = np.array([uv[l].uv for l in t.loops]) * n; c = np.array([low.data.vertices[v].co for v in t.vertices]); m = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, n)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w = np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])); ok = (w > -.1).all(0)
        at[y0:y1, x0:x1][ok] = np.einsum('ikl,ij->klj', w, c)[ok]; used[y0:y1, x0:x1] |= ok
    return at, used


def fill_near(img, mask, tint=None):
    """Where no ray met the high model (between feather tips) take the colour of the nearest place on the piece, not the mean of the picture around."""
    plain(img, mask, tint)
    if not img.name.endswith('_color'): return
    a = _pixels(img); at, used = positions(a.shape[0]); good = np.argwhere(used & mask)[::9]; lost = np.argwhere(used & ~mask); print('LOST texels', len(lost), 'of', int(used.sum()))
    tree = KDTree(len(good))
    for i, (r, c) in enumerate(good): tree.insert(at[r, c], i)
    tree.balance(); near = good[[tree.find(at[r, c])[1] for r, c in lost]]; a[lost[:, 0], lost[:, 1], :3] = a[near[:, 0], near[:, 1], :3] * .85; store(img, a)


plain, bake._fill = bake._fill, fill_near
unwrap(low, 60 if part == 'body' else 66, .003); unfold(low)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(margin=.003, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); print('still folded', len(folded(low)))
bake_from_high(high, low, out, 2048, .010, .026, angle=66 if part == 'body' else 35)   # sharp rims on the wing: smooth ones shine grey between the feather tips


ratio = lambda q, a, b: q[..., a] / np.maximum(q[..., b], .02)
step = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
PARTS = dict(body=dict(blue=lambda q: BLUE(q) * step(q[..., 2], .15, .25),
                       skin=lambda q: step(ratio(q, 0, 2), 1.5, 1.8) * step(q[..., 0], .38, .5) * step(ratio(q, 1, 2), 1.05, 1.25)),
             wing=dict(orange=lambda q: step(ratio(q, 0, 2), 3, 4.2) * step(q[..., 0], .25, .4),
                       brown=lambda q: step(-ratio(q, 0, 2), -3, -2.2) * step(-q.mean(-1), -.6, -.5)))[part]


def match(views):
    """Each colour of the light picture goes to the median of the same one in the approved views."""
    f = []
    for v in views:
        pic = bpy.data.images.load(os.path.join(VIEWS, part, 'v001', v + '.png')); q = _pixels(pic)[::2, ::2, :3].reshape(-1, 3); f.append(q[q.min(1) < .85]); bpy.data.images.remove(pic)
    f = np.vstack(f); img = image('_color'); a = _pixels(img); before = a[..., :3].copy()
    for name, pick in PARTS.items():
        flat = before[::2, ::2].reshape(-1, 3); want, have = (np.median(q[pick(q) > .8], 0) for q in (f, flat)); print('COLOUR', name, (have * 255).round(), 'to', (want * 255).round())
        a[..., :3] *= 1 + (want / have - 1) * pick(before)[..., None]
    a[..., :3] = np.clip(a[..., :3], 0, 1); store(img, a)


def clean_rim():
    """Tripo left the thin sides of the feather tips grey: near the rear edge they take the nearest orange."""
    img = image('_color'); a = _pixels(img); at, used = positions(a.shape[0]); v = np.concatenate([points(low)] + [np.array([(low.data.vertices[i].co * (1 - t) + low.data.vertices[j].co * t) for i, j in (e.vertices for e in low.data.edges)]) for t in (.25, .5, .75)])
    bins = np.linspace(-.5, .5, 41); edge = np.array([v[abs(v[:, 1] - b) < .02][:, 2].min() for b in bins])
    near = used & (at[..., 2] - np.interp(at[..., 1], bins, edge) < .11) & (at[..., 1] > -.36)
    good = PARTS['orange'](a[..., :3]) > .8; bad = np.argwhere(near & (ratio(a, 0, 2) < 2.6)); good = np.argwhere(near & good)[::9]; print('RIM texels', len(bad), 'of', int(near.sum()))
    tree = KDTree(len(good))
    for i, (r, c) in enumerate(good): tree.insert(at[r, c], i)
    tree.balance(); hit = [tree.find(at[r, c]) for r, c in bad]; ok = np.array([h[2] < .03 for h in hit]); q = good[[h[1] for h in hit]][ok]; bad = bad[ok]
    a[bad[:, 0], bad[:, 1], :3] = a[q[:, 0], q[:, 1], :3] * .85; store(img, a)


if part == 'wing': clean_rim()
match(('front', 'back')); matte(.6); calm(); export(low, high, out, part + '-light')
