"""Put the light body, both wings and the tail of the Eagle together (T345).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>

Sizes and places are those of `art/concepts/dwarves/aaeg/views/solid.py`, whose pictures Tripo was given: nothing is guessed.
Units: wing span = 1, front +X, up +Z, middle of the body at x = 0. The pieces are only placed; join and rig belong to step 7.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

BODY, BODY_AT = .2852, Vector((-.1414, 0, -.0861))                         # length of the body, its middle
WING, WING_AT = .4625, Vector((-.1558, .2688, -.0335))                     # length of the visible wing, its middle
TUCK, IN, DOWN = .095, .022, .012                                         # the wing bends from here on: so far inwards and down at the root
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    o = [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); return o
def box(o): c = [[v.co[k] for v in o.data.vertices] for k in range(3)]; return Vector(map(min, c)), Vector(map(max, c))
def place(o, axis, length, at):
    lo, hi = box(o); o.data.transform(Matrix.Translation(at) @ Matrix.Scale(length / (hi - lo)[axis], 4) @ Matrix.Translation(-(lo + hi) / 2))
body, wing, tail = load('body'), load('wing'), load('tail')
place(body, 0, BODY, BODY_AT)
wing.data.transform(Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))))      # leading edge to the front, tip to the left, upper side up
place(wing, 1, WING, WING_AT)
root = box(wing)[0].y
for v in wing.data.vertices:                                               # the round shoulder falls away under the cut: tuck the root into the body
    t = max(0, (TUCK - v.co.y) / (TUCK - root)) ** 1.5; v.co.y -= IN * t; v.co.z -= DOWN * t
other = wing.copy(); other.data = wing.data.copy(); bpy.context.scene.collection.objects.link(other); other.name = other.data.name = 'wing_light_right'
other.data.transform(Matrix.Scale(-1, 4, Vector((0, 1, 0)))); other.data.flip_normals()
skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons])
def sunk(o, pick):
    pts = [v.co for v in o.data.vertices if pick(v.co)]; near = [skin.find_nearest(q) for q in pts]
    deep = [(q - h[0]).dot(h[1]) for q, h in zip(pts, near)]; return sum(d < 0 for d in deep), len(pts), round(max(deep), 4)
root = min(v.co.y for v in wing.data.vertices)
print('ROOT inside the body: wing %d of %d points, farthest out %s;' % sunk(wing, lambda q: q.y < root + .004), 'tail %d of %d, %s' % sunk(tail, lambda q: q.x > -.2325))
for o in (body, wing, other, tail): o.data.transform(Matrix.Translation(Vector((-BODY_AT.x, 0, 0))))
print('SET triangles', sum(len(q.vertices) - 2 for o in (body, wing, other, tail) for q in o.data.polygons), 'span', round(box(wing)[1].y - box(other)[0].y, 3))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True)
