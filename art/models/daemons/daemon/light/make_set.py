"""Show the light body with both wings and the whip, sizes of concept/body v001 with-wings.png (T302).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
The wings grow from between the shoulder blades, close together and sunk into the back, and lean back (owner, T306).
Only a preview: the whip hangs beside the right hand; the grip, the join and the rig belong to step 7.
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

WING, SIDE, TOP, WHIP = 1.04, .035, 1.497, 1.0                             # in body heights: wing height, its inner edge from the spine, its top, whip length
ROOT, SINK, LEAN = .80, .022, 12                                           # height of the wing root, how deep its middle sits in the back (body heights), degrees the tips lean back
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    o = [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); return o
def box(o): return [(min(v.co[k] for v in o.data.vertices), max(v.co[k] for v in o.data.vertices)) for k in range(3)]
body, wing, whip = load('body'), load('wing'), load('whip')
lo, hi = box(body)[2]; H = hi - lo
skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons])
back = skin.ray_cast(Vector((-9, (SIDE + .03) * H, lo + ROOT * H)), Vector((1, 0, 0)))[0].x                                       # the back where the wings grow
wing.data.transform(Matrix.Scale(WING * H / (box(wing)[2][1] - box(wing)[2][0]), 4)); b = box(wing)
wing.data.transform(Matrix.Translation(Vector((-(b[0][0] + b[0][1]) / 2, -b[1][0], -b[2][1]))))                                  # inner edge on the axis it leans around
wing.data.transform(Matrix.Translation(Vector((back + SINK * H, SIDE * H, lo + TOP * H))) @ Matrix.Rotation(math.radians(LEAN), 4, 'Z'))
other = wing.copy(); other.data = wing.data.copy(); bpy.context.scene.collection.objects.link(other); other.name = other.data.name = 'wing_light_right'
other.data.transform(Matrix.Scale(-1, 4, Vector((0, 1, 0)))); other.data.flip_normals()
whip.data.transform(Matrix.Translation(Vector((.10 * H, -.52 * H, lo + .5 * WHIP * H))) @ Matrix.Scale(WHIP * H, 4))
root = [v.co for v in wing.data.vertices if v.co.y < (SIDE + .05) * H]
print('ROOT points inside the back', sum((lambda h: (q - h[0]).dot(h[1]) < 0)(skin.find_nearest(q)) for q in root), 'of', len(root), 'gap', round(2 * min(v.co.y for v in wing.data.vertices) / H, 3))
print('SET triangles', sum(len(q.vertices) - 2 for o in (body, wing, other, whip) for q in o.data.polygons), 'span', round((box(wing)[1][1] - box(other)[1][0]) / H, 2))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True)
