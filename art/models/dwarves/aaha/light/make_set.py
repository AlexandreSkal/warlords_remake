"""The Harpy put together: body, right wing and its mirror, in metres, front +X, up +Z, claws at 0 (T542).

blender -b --factory-startup --python-exit-code 1 -P make_set.py -- <dir with *-light.glb or *-high.glb> <out.glb> [light|high]

Sizes and places across and up are those of `views/together.py` (T526), in pixels of the drawing of VA02: x from the middle,
z down from the top of the body. In depth the root of the wing sits in the shoulder blades. Join and rig belong to step 7.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; kind = args[2] if len(args) > 2 else 'light'
HEIGHT, METRES = 1210, 1.55 / 1210                                         # upright, claws hanging: 1.55 m beside a dwarf of 1.40 m
WIDE, HIGH, TIP, TOP = 924.5, 719, -986, 50
SINK = .035                                                                # how deep the root goes into the back
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{name}-{kind}.glb')); bpy.context.view_layer.update()
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = o.data.name = f'{name}_{kind}'; return o


def box(o): c = [[v.co[k] for v in o.data.vertices] for k in range(3)]; return Vector(map(min, c)), Vector(map(max, c))


body, wing = load('body'), load('wing')
lo, hi = box(body); k = HEIGHT * METRES / (hi.z - lo.z); body.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -lo.z)))
lo, hi = box(wing); k = WIDE * METRES / (hi.y - lo.y); flat = HIGH * METRES / (hi.z - lo.z) / k; print('wing height corrected by', round(flat, 3))   # Tripo made it taller than the approved view
wing.data.transform(Matrix.Translation((0, TIP * METRES, (HEIGHT - TOP) * METRES)) @ Matrix.Diagonal((k, k, k * flat, 1)) @ Matrix.Translation((0, -lo.y, -hi.z)))
skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons]); edge = box(wing)[1].y
root = [v.co for v in wing.data.vertices if v.co.y > edge - .06]; mid = sum(root, Vector()) / len(root); front = max(q.x for q in root)
hit = skin.ray_cast(Vector((-3, mid.y, mid.z)), Vector((1, 0, 0)))[0]; wing.data.transform(Matrix.Translation((hit.x + SINK - front, 0, 0)))
root = [v.co for v in wing.data.vertices if v.co.y > edge - .06]; deep = [(q - h[0]).dot(h[1]) for q in root for h in [skin.find_nearest(q)]]
print('ROOT', sum(d < 0 for d in deep), 'of', len(deep), 'points inside the body; root at', [round(q, 3) for q in sum(root, Vector()) / len(root)], 'back at', round(hit.x, 3))
other = wing.copy(); other.data = wing.data.copy(); other.name = other.data.name = 'wing_left_' + kind; bpy.context.scene.collection.objects.link(other); other.data.transform(Matrix.Scale(-1, 4, Vector((0, 1, 0)))); other.data.flip_normals()
b = box(body); print('SET triangles', sum(len(q.vertices) - 2 for o in (body, wing, other) for q in o.data.polygons), 'span', round(-2 * box(wing)[0].y, 2), 'height', round(b[1].z - b[0].z, 2), 'arms', round(b[1].y - b[0].y, 2), 'm')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=kind == 'light')
