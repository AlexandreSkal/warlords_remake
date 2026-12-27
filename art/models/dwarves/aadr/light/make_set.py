"""The Dragon put together: body, right wing and its mirror, in metres, front +X, up +Z (T505).

blender -b --factory-startup -P make_set.py -- <dir with *-light.glb or *-high.glb> <out.glb> [light|high]

Size and places are those of `art/concepts/dwarves/aadr/views/finish_views.py` (with-wings-*.png, measured on VA02): the
wing is 0.75 of the length of the body, its tip 0.7875 from the middle, the hook 0.19 behind the snout. The span is 5.6 m
(wbc2-details.md). The pieces are only placed; join and rig belong to step 7.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; kind = args[2] if len(args) > 2 else 'light'
WING, TIP, HOOK, TOP, METRES, ASIDE = .75, .7875, .40 - .19, .09 - .17 * .286, 5.6 / 1.575, .050
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{name}-{kind}.glb')); bpy.context.view_layer.update()
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = o.data.name = f'{name}_{kind}'; return o


def box(o): c = [[v.co[k] for v in o.data.vertices] for k in range(3)]; return Vector(map(min, c)), Vector(map(max, c))


body, wing = load('body'), load('wing'); wing.data.transform(Matrix.Scale(WING, 4)); lo, hi = box(wing)
at = Vector((HOOK - hi.x, -TIP - lo.y, TOP - hi.z)); wing.data.transform(Matrix.Translation(at)); print('SHOULDER of the right wing', [round(q * METRES, 3) for q in at], 'm')
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0), 1))
for v in wing.data.vertices: v.co.y -= ASIDE * ease((at.x - v.co.x - .02) / .13) * (1 - ease((at.y - v.co.y - .02) / .22))      # the last finger passes beside the thigh, not through it
skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons]); inner = [v.co for v in wing.data.vertices if v.co.y > at.y - .002 and v.co.x > at.x - .03]
deep = [(q - h[0]).dot(h[1]) for q in inner for h in [skin.find_nearest(q)]]; print('ROOT', sum(d < 0 for d in deep), 'of', len(deep), 'points inside the body, farthest out', round(max(deep) * METRES, 3), 'm')
hip = [v.co for v in wing.data.vertices if v.co.x < at.x - .10]; print('HIP', sum((q - h[0]).dot(h[1]) < 0 for q in hip for h in [skin.find_nearest(q)]), 'of', len(hip), 'points of the rear wing inside the body')
other = wing.copy(); other.data = wing.data.copy(); other.name = other.data.name = 'wing_left_' + kind; bpy.context.scene.collection.objects.link(other); other.data.transform(Matrix.Scale(-1, 4, Vector((0, 1, 0)))); other.data.flip_normals()
for o in (body, wing, other): o.data.transform(Matrix.Scale(METRES, 4))
print('SET triangles', sum(len(q.vertices) - 2 for o in (body, wing, other) for q in o.data.polygons), 'span', round(box(other)[1].y - box(wing)[0].y, 2), 'length', round(box(body)[1].x - box(body)[0].x, 2), 'm')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=kind == 'light')
