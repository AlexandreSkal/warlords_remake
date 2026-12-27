"""Light body or right wing of the Dragon, reduced from the high detail model (T505).

blender -b --factory-startup -P make_light.py -- <body|wing> <high.glb> <out dir> [triangles]

Same way as the Eagle (T345): closed with voxels, reduced with more triangles left on head and feet, baked at 2048 px.
The body stays the same on both sides, for the skeleton. Axes and places are those of the high model.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../daemons/daemon/light'))
from reduce import *
from bake import bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; part, src, out = args[:3]; target = int(args[3]) if len(args) > 3 else dict(body=3760, wing=1100)[part]
HEAD, FEET, THICK = 1.9, 1.35, .6                                          # how much larger head and feet count; below 1 the outline of the wing wins over its relief
high = load_high(src)
for im in bpy.data.images: im.name = 'source'                              # calm() looks for the light picture by its name
low = close(high, part + '_light', .0017)
if part == 'body':
    p = points(low); front, foot = p[:, 0].max(), p[:, 2].min(); leg = p[p[:, 2] < foot + .09]
    m = [Stretch(0, [(front - .20, 1), (front - .15, HEAD)], (0, 0, p[p[:, 0] > front - .12][:, 2].mean())), Stretch(2, [(foot + .07, FEET), (foot + .12, 1)], (leg[:, 0].mean(), 0, 0))]
    for q in m: put(low, q.go(points(low)))
    # One half is reduced and mirrored, so both sides are the same to the last corner.
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(low.data); bm.free()
    d = low.modifiers.new('d', 'DECIMATE'); d.ratio = target / 2 / len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
    for q in m[::-1]: put(low, q.go(points(low), True))
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    for v in bm.verts:
        if v.is_boundary: v.co.y = 0
    bmesh.ops.mirror(bm, geom=[*bm.verts, *bm.edges, *bm.faces], axis='Y', merge_dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    print('triangles', len(bm.faces), 'open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
    q = points(low); print('corners without a twin on the other side', sum(np.linalg.norm(q - v * (1, -1, 1), axis=1).min() > 1e-4 for v in q), 'of', len(q))
else:
    put(low, points(low) * (1, 1, THICK)); decimate(low, target); put(low, points(low) * (1, 1, 1 / THICK))
unwrap(low, 60 if part == 'body' else 66, .003); unfold(low); bake_from_high(high, low, out, 2048, .008, .022, angle=66 if part == 'body' else 60)
matte(.6); calm(); export(low, high, out, part + '-light')
