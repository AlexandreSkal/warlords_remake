"""The Firebat put together: body, right wing and its mirror, in metres, front +X, up +Z, middle of the body at 0 (T523).

blender -b --factory-startup -P make_set.py -- <dir with *-light.glb or *-high.glb> <out.glb> [light|high]

Size and places are the boxes of the solid the approved views were rendered from (`build_firebat.py`, T521), in its
units: x to the animal's left, y backwards, z up. The pieces are only placed; join and rig belong to step 7.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; kind = args[2] if len(args) > 2 else 'light'
BODY = ((-152.4, 152.4), (0, 727), (.5, 295.2)); WING = ((-914.8, -74.3), (183.4, 579.9), (4.4, 231.5))
METRES = 2.6 / (2 * 914.8); MIDDLE = Vector((363.5, 0, 133.75))
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{name}-{kind}.glb')); bpy.context.view_layer.update()
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = o.data.name = f'{name}_{kind}'; return o


def box(o): c = [[v.co[k] for v in o.data.vertices] for k in range(3)]; return Vector(map(min, c)), Vector(map(max, c))


def place(o, where, axis):
    """Scale by one axis, middle on middle; print how far the other two are from the solid."""
    x, y, z = where; want_lo, want_hi = (Vector((s(-a for a in y), s(x), s(z))) for s in (min, max)); lo, hi = box(o)
    k = (want_hi - want_lo)[axis] / (hi - lo)[axis]; at = (want_lo + want_hi) / 2 + Vector((MIDDLE.x, 0, -MIDDLE.z))
    print(o.name, 'size against the solid', [round(a * k / b, 3) for a, b in zip(hi - lo, want_hi - want_lo)])
    o.data.transform(Matrix.Scale(METRES, 4) @ Matrix.Translation(at) @ Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2))


body, wing = load('body'), load('wing')
wing.data.transform(Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))))      # leading edge to the front, tip to the right, upper side up
place(body, BODY, 0); place(wing, WING, 1)
skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons]); edge = box(wing)[1].y
arm = [v.co for v in wing.data.vertices if v.co.y > edge - .02]; deep = [(q - h[0]).dot(h[1]) for q in arm for h in [skin.find_nearest(q)]]
print('ROOT', sum(d < 0 for d in deep), 'of', len(deep), 'points inside the body, farthest out', round(max(deep), 3), 'm; root at', [round(q, 3) for q in sum(arm, Vector()) / len(arm)])
other = wing.copy(); other.data = wing.data.copy(); other.name = other.data.name = 'wing_left_' + kind; bpy.context.scene.collection.objects.link(other); other.data.transform(Matrix.Scale(-1, 4, Vector((0, 1, 0)))); other.data.flip_normals()
print('SET triangles', sum(len(q.vertices) - 2 for o in (body, wing, other) for q in o.data.polygons), 'span', round(box(other)[1].y - box(wing)[0].y, 2), 'length', round(box(body)[1].x - box(body)[0].x, 2), 'm')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=kind == 'light')
