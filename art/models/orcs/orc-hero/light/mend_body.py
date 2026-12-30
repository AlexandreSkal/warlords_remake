"""Take the sixth finger off both hands of the Orc Hero: Tripo put it beside the little one (T702).

    blender -b --factory-startup --python-exit-code 1 -P mend_body.py -- <decoded.glb> <out.glb>        (front +X, his left +Y, up +Z)

The finger is drawn in until the skin round its root closes over it like a membrane; there it has the colour of the palm beside it.
"""
import sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
A, B = Vector((-.0570, .4040, .2120)), Vector((-.0635, .4310, .2110)); long_ = (B - A).length; axis = (B - A) / long_                      # the finger from its root to its tip, on his left hand; the little one lies nearer to the front
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o = next(x for x in bpy.data.objects if x.type == 'MESH'); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world.identity(); me = o.data
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); uv = bm.loops.layers.uv.active
img = next(i for i in bpy.data.images if 'olor' in i.name); S = img.size[0]; px = np.empty(S * S * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(S, S, 4)
def green(f): u = f.loops[0][uv].uv; c = px[int(u.y * S) % S, int(u.x * S) % S]; return c[1] > .80 * c[0]
for s in (1, -1):
    pts = set()
    for v in bm.verts:
        p = Vector((v.co.x, v.co.y * s, v.co.z)); t = max(0, min((p - A).dot(axis), long_)); c = A + axis * t
        if (p - c).length < .0125 and p.x < -.0520 - .06 * (p.y - .400): pts.add(v)
    ix = {v: i for i, v in enumerate(pts)}; ring = {w for v in pts for e in v.link_edges for w in e.verts if w not in ix}; n = len(ix); [ix.setdefault(v, n + i) for i, v in enumerate(ring)]; P = np.array([v.co for v in ix]); E = np.array([(ix[v], ix[e.other_vert(v)]) for v in pts for e in v.link_edges]); deg = np.bincount(E[:, 0], minlength=n)[:n, None]
    P[:n] = P[n:].mean(0)
    for _ in range(3000): g = np.zeros((n, 3)); np.add.at(g, E[:, 0], P[E[:, 1]]); P[:n] = g / deg
    for v in pts: v.co = P[ix[v]]
    fresh = {f for v in pts for f in v.link_faces}; soft = set(ring)
    for _ in range(3): soft |= {w for v in soft for e in v.link_edges for w in e.verts}
    for _ in range(8): bmesh.ops.smooth_vert(bm, verts=list(soft), factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    palm = min((f for f in bm.faces if f not in fresh), key=lambda f: (f.calc_center_median() - Vector((-.030, s * .400, .207))).length); ref = palm.loops[0][uv].uv.copy(); wide = set(pts)
    for _ in range(9): wide |= {w for v in wide for e in v.link_edges for w in e.verts}
    fresh |= {f for v in wide for f in v.link_faces if f.calc_center_median().y * s < .4215 and f.calc_center_median().x < -.044 and green(f)}      # what is left of its skin beside the root
    for f in fresh:
        for l in f.loops: l[uv].uv = ref
    print('finger', s, n, 'points drawn in, rim', len(ring))
bm.to_mesh(me); bm.free()
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True)
