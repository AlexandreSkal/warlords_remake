"""Two pieces of Tripo completed with their own geometry and paint, no second run (T655).

    blender -b --factory-startup --python-exit-code 1 -P mend.py -- <horn|pole> <in.glb> <out.glb>

horn: the cauldron came with one of its two tall horns; the other is its mirror. pole: only the head of the standard went to Tripo, at a
scale where the thin pole comes out clean; the rest of the pole is its own lower part mirrored down twice. Result: longest side 1, middle at 0.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarves/dwarf-infantry/light'))
from bake import load_high
what, src, out = sys.argv[sys.argv.index('--') + 1:]
o = load_high(src); me = o.data; bpy.ops.mesh.customdata_custom_splitnormals_clear()
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0); H = hi[2] - lo[2]
print('box', lo.round(3), hi.round(3))
bm = bmesh.new(); bm.from_mesh(me)


def copy(faces, axis, at):
    """Mirror image of some faces, facing outwards again."""
    new = [e for e in bmesh.ops.duplicate(bm, geom=faces)['geom']]
    for v in new:
        if isinstance(v, bmesh.types.BMVert): v.co[axis] = 2 * at - v.co[axis]
    f = [e for e in new if isinstance(e, bmesh.types.BMFace)]; bmesh.ops.reverse_faces(bm, faces=f); return f


bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)  # Tripo cuts the mesh along its paint
if what == 'horn':
    rim = lo[2] + .715 * H; top = [v for v in bm.verts if v.co.z > lo[2] + .85 * H and abs(v.co.y) < .26]; c = np.mean([v.co for v in top], 0); print('horn at', c.round(3))
    f = [f for f in bm.faces if all(v.co.z > rim and np.hypot(v.co.x - c[0], v.co.y - c[1]) < .085 for v in f.verts)]
    left, best = set(f), []  # the horn alone, not the bits of the rim beside it
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().edges:
                for g in e.link_faces:
                    if g in left: left.remove(g); todo.append(g); part.append(g)
        if len(part) > len(best): best = part
    new = copy(best, 1, 0); own = set(new); edge = [e for g in new for e in g.edges if len(e.link_faces) == 1]
    down = bmesh.ops.extrude_edge_only(bm, edges=list(set(edge)))['geom']  # its foot goes on into the lava, narrower and inwards, clear of the rim
    for v in down:
        if isinstance(v, bmesh.types.BMVert): v.co = (c[0] + .06 + (v.co.x - c[0]) * .45, -c[1] * .85 + (v.co.y + c[1]) * .45, v.co.z - .06 * H)
    print('faces copied', len(best))
else:
    low = [v.co for v in bm.verts if v.co.z < lo[2] + .03 * H]; c = np.mean(low, 0); r = max(np.hypot(v[0] - c[0], v[1] - c[1]) for v in low); print('pole at', c.round(3), 'radius', round(r, 4))
    cut = lo[2] + .004 * H; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1), clear_inner=True)
    want = .731 * H; part = want / 2; up = cut + part
    bmesh.ops.bisect_plane(bm, geom=[e for e in bm.verts[:] + bm.edges[:] + bm.faces[:]], plane_co=(0, 0, up), plane_no=(0, 0, 1))
    f = [f for f in bm.faces if all(v.co.z <= up + 1e-6 and v.co.x < c[0] + r * 1.05 and abs(v.co.y - c[1]) < r * 1.25 for v in f.verts)]
    a = copy(f, 2, cut); copy(a, 2, cut - part); end = cut - 2 * part
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.z < cut + 1e-5], dist=2e-5)
    rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(v.co.z < end + 1e-4 for v in e.verts)]; bmesh.ops.holes_fill(bm, edges=rim, sides=0); print('faces copied', len(f), 'rim', len(rim))
bm.to_mesh(me); bm.free()
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0); co = (co - (lo + hi) / 2) / (hi - lo).max(); me.vertices.foreach_set('co', co.ravel()); me.update()
print('box', co.min(0).round(3), co.max(0).round(3)); bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB')
