"""Show the light body with helm and poleaxe, sizes read from concept/character v002 and option-a (T210).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the pieces are not joined or rigged; the final fit belongs to step 7.
Hair and ears are pressed inside the helm and the mane is laid on the back plate
(in this set only: body-light.glb and helmet-light.glb keep their shapes).
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
HELM, AXE = .378, 1.06                                                     # lengths of the pieces over the body height
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    o = [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); return o
body, helm, axe = (load(n) for n in ('body', 'helmet', 'poleaxe'))
pts = [v.co.copy() for v in body.data.vertices]; lo = min(p.z for p in pts); H = max(p.z for p in pts) - lo
skull = [p for p in pts if p.z > lo + .93 * H]; hx = (min(p.x for p in skull) + max(p.x for p in skull)) / 2 + .012 * H     # a little forward: the nose guard must clear the brow
s = HELM * H; helm.data.transform(Matrix.Translation((hx - .070 * s, 0, lo + H - .232 * s)) @ Matrix.Scale(s, 4)); c = Vector((hx, 0, lo + H - .232 * s))

moved = 0
for v in body.data.vertices:                                               # inside of the brow band, dome and cheek plates
    p = (v.co - c) / s
    if p.z < -.20 or abs(v.co.y) > .1: continue
    if p.z > .02: r = Vector((p.x / .200, p.y / .168, max(p.z - .05, 0) / .185)).length; k = 1 / r if r > 1 else 1
    else: k = 1
    if k < 1: v.co.x, v.co.y = c.x + p.x * k * s, p.y * k * s; v.co.z = c.z + (p.z if p.z < .05 else .05 + (p.z - .05) * k) * s; moved += 1
plates = BVHTree.FromPolygons([v.co for v in helm.data.vertices], [tuple(p.vertices) for p in helm.data.polygons])
for v in body.data.vertices:                                               # cheeks, ears and beard behind the cheek plates
    p = (v.co - c) / s
    if not (-.32 < p.z <= .04 and 0 < p.x < .32 and abs(v.co.y) < .1): continue
    side = math.copysign(1, v.co.y); near = [h.y * side for dx in (-.012, 0, .012) for dz in (-.012, 0, .012) if (h := plates.ray_cast(Vector((v.co.x + dx, 0, v.co.z + dz)), Vector((0, side, 0)))[0]) and abs(h.y) > .09 * s]
    if near and abs(v.co.y) > min(near) - .004: v.co.y = side * (min(near) - .004); moved += 1
print('head vertices pressed inside', moved)

skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])
def back(y, z): h = skin.ray_cast(Vector((-2, y, z)), Vector((1, 0, 0)))[0]; return h.x if h else None
mane = [v for v in helm.data.vertices if (v.co.z - c.z) / s < -.10 and v.co.x < hx - .02 * s]
flat = [(v, v.co.copy()) for v in mane]
for v, p in flat:
    q = max(p.z, lo + .55 * H); b = min(x for d in (0, .02, .04) for y in (-.05, 0, .05) if (x := back(y, q + d)) is not None)
    level = [o.x for _, o in flat if abs(o.z - p.z) < .03 * s] or [p.x]; depth = (max(level) - p.x) / max(max(level) - min(level), .02)
    v.co.x = min(p.x, b + .010 - depth * .050)
axe.data.transform(Matrix.Translation((0, -.52, lo + .5 * AXE * H)) @ Matrix.Scale(AXE * H, 4))
tris = sum(len(q.vertices) - 2 for o in (body, helm, axe) for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
