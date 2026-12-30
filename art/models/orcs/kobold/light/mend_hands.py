"""Take the sixth digit off both hands of the Tripo body of the Kobold (T673): Tripo made five fingers and a thumb, the concept has four.

    blender -b --factory-startup --python-exit-code 1 -P mend_hands.py -- <body-high.glb> <out.glb>

The finger beside the thumb goes. It is cut just beyond its two webs, the hole gets a cap with the skin around it, and the place is smoothed.
Points in metres of his 1.75 m: (forward, away from the middle). The mesh stays the source of the detail only.
"""
import sys
import bmesh, bpy
import numpy as np
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
HANDS = {1: dict(tip=(.2305, .852), webs=((.160, .854), (.165, .780))), -1: dict(tip=(.220, .872), webs=((.175, .8865), (.159, .798)))}      # left, right
BEYOND, ROUND = .002, .046                                                       # how far beyond the webs the cut is; how far around it is smoothed

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world.identity()
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); uv = bm.loops.layers.uv.active
z = [v.co.z for v in bm.verts]; k = (max(z) - min(z)) / 1.75
for side, h in HANDS.items():
    at = lambda v: Vector((v.co.x / k, v.co.y * side / k)); a, b = (Vector(w) for w in h['webs']); d = a - b; out_ = Vector((d.y, -d.x)).normalized(); tip = Vector(h['tip'])
    if (tip - a).dot(out_) < 0: out_ = -out_
    far = lambda v: (at(v) - a).dot(out_) > BEYOND
    seed = min((v for v in bm.verts if v.co.y * side > 0), key=lambda v: (at(v) - tip).length); assert far(seed)
    part, todo = {seed}, [seed]
    while todo:
        for e in todo.pop().link_edges:
            for v in e.verts:
                if v not in part and v.co.y * side > 0 and far(v): part.add(v); todo.append(v)
    print('finger', side, len(part), 'points', 'forward', round(min(at(v).x for v in part), 3), round(max(at(v).x for v in part), 3), 'away', round(min(at(v).y for v in part), 3), round(max(at(v).y for v in part), 3))
    ring = {v for q in part for e in q.link_edges for v in e.verts} - part; bmesh.ops.delete(bm, geom=list(part), context='VERTS')
    rim = [e for e in {e for v in ring for e in v.link_edges} if len(e.link_faces) == 1]; mid = sum((v.co for e in rim for v in e.verts), Vector()) / (2 * len(rim)); print('rim', len(rim))
    ends = {}
    for e in rim:
        for v in e.verts: ends[v] = ends.get(v, 0) + 1
    assert all(n == 2 for n in ends.values()), 'the rim is not one ring'
    top = bm.verts.new(mid + Vector((out_.x, out_.y * side, 0)) * .008 * k); steps = 5; rows = {v: [v] + [bm.verts.new(v.co.lerp(top.co, i / steps)) for i in range(1, steps)] + [top] for v in ends}
    for e in rim:
        l = e.link_loops[0]; p, q = l.vert, l.link_loop_next.vert; pu, qu = l[uv].uv.copy(), l.link_loop_next[uv].uv.copy(); mat = l.face.material_index
        deep = sum((x[uv].uv for x in l.face.loops), Vector((0, 0))) / 3
        def skin(w, i): return w.lerp(deep, i / steps)                           # the cap has the skin of its rim
        for i in range(steps):
            f = [rows[q][i], rows[p][i], rows[p][i + 1], rows[q][i + 1]] if i < steps - 1 else [rows[q][i], rows[p][i], top]
            c = [skin(qu, i), skin(pu, i), skin(pu, i + 1), skin(qu, i + 1)] if i < steps - 1 else [skin(qu, i), skin(pu, i), deep]
            g = bm.faces.new(f); g.material_index = mat; g.smooth = True
            for x, w in zip(g.loops, c): x[uv].uv = w
    near = [v for v in bm.verts if (v.co - top.co).length < ROUND * k and -.045 < (at(v) - a).dot(out_) < .012]; w = {v: 1 - ((v.co - top.co).length / (ROUND * k)) ** 2 for v in near}
    for _ in range(140):
        to = {v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges), .5 * max(w[v], 0)) for v in near}
        for v, c in to.items(): v.co = c
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges)); bm.to_mesh(o.data); bm.free()
o.data.update()
if o.data.has_custom_normals:
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.mesh.customdata_custom_splitnormals_clear()
o.data.shade_smooth()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='AUTO'); print('SAVED', len(o.data.polygons))
