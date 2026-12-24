"""Close the holes Tripo left in the light body and paint the patches from the high model (T168).

blender -b -P repair_body.py -- <body-light.blend> <high body.glb> <out dir>
Writes body-closed.blend, the input of assemble.py. The patches are a second
material, which assemble.py bakes into the one atlas with everything else.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bake import bake_from_high, load_high

light, high_path, out = sys.argv[sys.argv.index('--') + 1:][:3]
high = load_high(high_path)
with bpy.data.libraries.load(os.path.abspath(light)) as (a, b): b.objects = [n for n in a.objects if n.startswith('body')]
low = next(o for o in b.objects if o.type == 'MESH'); bpy.context.scene.collection.objects.link(low); bpy.context.view_layer.update()
low.data.transform(low.matrix_world); low.parent = None; low.matrix_world.identity()
zl, zh = (min(v.co.z for v in o.data.vertices) for o in (low, high)); high.data.transform(__import__('mathutils').Matrix.Translation((0, 0, zl - zh)))


def holes(bm):
    """Boundary edges as ordered paths of vertices; at a junction the path that turns least is not needed, any will do."""
    bm.edges.index_update(); bm.verts.index_update(); left = [e for e in bm.edges if len(e.link_faces) == 1]; res = []      # lists: same result every run
    while left:
        deg = {}
        for e in left:
            for v in e.verts: deg[v] = deg.get(v, 0) + 1
        v = next((v for v, n in deg.items() if n % 2), None) or left[0].verts[0]; path = [v]
        while True:
            e = next((e for e in path[-1].link_edges if e in left), None)
            if not e: break
            left.remove(e); w = e.other_vert(path[-1]); path.append(w)
            if w in path[:-1]:                                   # cut off a closed ring
                i = path.index(w); res.append(path[i:-1]); path = path[:i + 1]
        if len(path) > 2: res.append(path)
    return res


bm = bmesh.new(); bm.from_mesh(low.data); new = []
crumple = [v for v in bm.verts if v.co.x < -.112 and (v.co - Vector((-.139, -.053, .618))).length < .034]
print('CRUMPLE', len(crumple)); bmesh.ops.delete(bm, geom=crumple, context='VERTS')          # folded into itself: cut out, closed below
for old, to in (((.094, .134, .223), (.101, .131, .200)), ((.088, .129, .221), (.095, .126, .198))):      # a notch in the hem of the coat
    v = min(bm.verts, key=lambda v: (v.co - Vector(old)).length); assert (v.co - Vector(old)).length < .003; v.co = to
for v in bm.verts:                                                # rags under the arm lie inside the cloak, or they come through when the arm drops
    d = abs(v.co.y)
    if v.co.x < -.065 and .155 < d < .24 and v.co.z < .652: v.co.x += .042 * min((.652 - v.co.z) / .03, 1) * min((d - .155) / .012, 1)
rim = [v for v in bm.verts if any(len(e.link_faces) == 1 for e in v.link_edges)]
bmesh.ops.remove_doubles(bm, verts=rim, dist=.008)                 # slits a few millimetres wide close by themselves
for _ in range(4):                                               # closing one hole can leave a smaller one beside it
    before = len(new)
    for ring in holes(bm):
        if len(ring) < 3: continue
        for i in range(len(ring)):                                   # shortest-diagonal triangulation, corner by corner
            if len(ring) < 3: break
            k = min(range(len(ring)), key=lambda j: (ring[j - 1].co - ring[(j + 1) % len(ring)].co).length)
            tri = [ring[k - 1], ring[k], ring[(k + 1) % len(ring)]]
            if not bm.faces.get(tri):
                side = next((f for e in (bm.edges.get(tri[:2]), bm.edges.get(tri[1:])) if e for f in e.link_faces), None)
                f = bm.faces.new(tri)
                if side:                                             # wind it like the face next to it
                    e = next(e for e in f.edges if side in e.link_faces); order = lambda g: next((l.vert, l.link_loop_next.vert) for l in g.loops if l.edge == e)
                    if order(f) == order(side): f.normal_flip()
                f.smooth = True; new.append(f)
            del ring[k]
    if len(new) == before: break
bm.normal_update()
for f in new:                                                     # the cut in the cloak faces backwards
    c = f.calc_center_median()
    if c.x < -.11 and (c - Vector((-.139, -.053, .618))).length < .08 and f.normal.x > 0: f.normal_flip()
# the cloak is crumpled round its hole: lay it on the high model again, seen from behind
from mathutils.bvhtree import BVHTree
tree = BVHTree.FromPolygons([v.co for v in high.data.vertices], [tuple(p.vertices) for p in high.data.polygons])
for v in bm.verts:
    if -.14 < v.co.y < .02 and .57 < v.co.z < .665 and v.co.x < -.08:
        h = tree.ray_cast(Vector((-.4, v.co.y, v.co.z)), Vector((1, 0, 0)))
        if h[0] and abs(h[0].x - v.co.x) < .05: v.co.x = h[0].x
bm.verts.index_update(); bm.faces.index_update(); n_new = len(new); left = sum(len(e.link_faces) == 1 for e in bm.edges)
for f in new: print('PATCH', [round(x, 3) for x in f.calc_center_median()], 'area %.6f' % f.calc_area())
patch = bpy.data.objects.new('patch', bpy.data.meshes.new('patch')); bpy.context.scene.collection.objects.link(patch)
b2 = bmesh.new(); vm = {}
for f in new: b2.faces.new([vm.setdefault(v, b2.verts.new(v.co)) if v not in vm else vm[v] for v in f.verts]).smooth = True
for v in [v for v in b2.verts if not v.link_faces]: b2.verts.remove(v)
b2.to_mesh(patch.data); b2.free()
bmesh.ops.delete(bm, geom=new, context='FACES_ONLY'); bm.to_mesh(low.data); bm.free(); low.data.uv_layers[0].name = 'source'        # the patches come back with their own texture
bake_from_high(high, patch, out, 512, extrusion=.03, reach=.09)
patch.data.uv_layers[0].name = 'source'
bpy.data.objects.remove(high, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT'); patch.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.join()
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(low.data)
for e in bm.edges:
    if len(e.link_faces) == 1: print('OPEN', [round(x, 3) for x in (e.verts[0].co + e.verts[1].co) / 2], '%.3f' % e.calc_length())
print('STATS patches', n_new, 'open edges left', sum(len(e.link_faces) == 1 for e in bm.edges), 'triangles', sum(len(f.verts) - 2 for f in bm.faces)); bm.free()
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'body-closed.blend'), compress=True)
