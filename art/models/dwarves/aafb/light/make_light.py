"""Light body or right wing of the Firebat, reduced from the high detail model of Tripo (T523).

blender -b --factory-startup -P make_light.py -- <body|wing> <high.glb> <out dir> [triangles]

Same way as the Dragon (T505): closed with voxels, reduced with more triangles left on the head, baked at 2048 px, and
the body the same on both sides. The colours Tripo shifted go back to those of the approved views.
Axes, each piece 1 long. Body: front +X, up +Z. Wing: upper side +X, tip +Y, leading edge +Z.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../daemons/daemon/light'))
from reduce import *
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; part, src, out = args[:3]; target = int(args[3]) if len(args) > 3 else dict(body=3000, wing=1000)[part]
VIEWS = os.path.join(ROOT, 'content/art/dwarves/aafb/views')
HEAD, THICK, FLAT = 2.0, .5, np.array((.87, 0, -.5))                       # how much larger the head counts; below 1 the outline of the wing wins over its relief; across the skin of the wing
high = load_high(src)
for im in bpy.data.images: im.name = 'source'                              # calm() looks for the light picture by its name
low = close(high, part + '_light', .0017)


def squash(k): p = points(low); put(low, p + (p @ FLAT)[:, None] * FLAT * (k - 1) / (FLAT @ FLAT))


if part == 'body':
    p = points(low); front = p[:, 0].max()
    m = Stretch(0, [(front - .24, 1), (front - .19, HEAD)], (0, 0, p[p[:, 0] > front - .10][:, 2].mean())); put(low, m.go(points(low)))
    # One half is reduced and mirrored, so both sides are the same to the last corner.
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(low.data); bm.free()
    d = low.modifiers.new('d', 'DECIMATE'); d.ratio = target / 2 / len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
    put(low, m.go(points(low), True))
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    for v in bm.verts:
        if v.is_boundary: v.co.y = 0
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(v.co.y) < 1e-6 for v in f.verts)], context='FACES')      # a face in the middle plane would be its own twin
    bmesh.ops.mirror(bm, geom=[*bm.verts, *bm.edges, *bm.faces], axis='Y', merge_dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    print('triangles', len(bm.faces), 'open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
else:
    squash(THICK); decimate(low, target); squash(1 / THICK)
unwrap(low, 60 if part == 'body' else 66, .003); unfold(low); bake_from_high(high, low, out, 2048, .008, .022, angle=66 if part == 'body' else 60)


def shift(view, parts):
    """Move a colour Tripo changed to the median of the approved view. Added, not multiplied: these reds have hardly any green."""
    img = image('_color'); a = _pixels(img); pic = bpy.data.images.load(os.path.join(VIEWS, part, 'v001', view)); f = _pixels(pic)[..., :3].reshape(-1, 3); f = f[f.min(1) < .8]
    for name, (pick, lead) in parts.items():
        c = a[..., :3]; want, have = (np.median(q[pick(q) > .9], 0) for q in (f, c.reshape(-1, 3))); print(name, (have * 255).round(), 'to', (want * 255).round())
        a[..., :3] = np.clip(c + (want - have) * (pick(c) * np.clip(c[..., lead] / have[lead], 0, 1))[..., None], 0, 1)
    store(img, a); bpy.data.images.remove(pic)


bright = lambda q: RED(q) * np.clip((q[..., 0] - .35) / .25, 0, 1) * np.clip((.45 - q[..., 1]) / .15, 0, 1)
blue = lambda q: BLUE(q) * np.clip((q[..., 2] - .3) / .15, 0, 1)
shift('top.png' if part == 'body' else 'front.png', {'red': (bright, 0), **({'blue': (blue, 2)} if part == 'body' else {})})
matte(.6); calm(); export(low, high, out, part + '-light')
