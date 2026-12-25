"""Show the light body with both wings and the whip, sizes and places of concept/body v001 with-wings.png (T302).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the whip hangs beside the right hand; the grip, the join and the rig belong to step 7.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector

WING, SIDE, TOP, BACK, WHIP = 1.04, .127, 1.497, .0, 1.0                    # in body heights: wing height, its inner edge, its top, depth into the back, whip length
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    o = [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); return o
def box(o): return [(min(v.co[k] for v in o.data.vertices), max(v.co[k] for v in o.data.vertices)) for k in range(3)]
body, wing, whip = load('body'), load('wing'), load('whip')
lo, hi = box(body)[2]; H = hi - lo
spine = min(v.co.x for v in body.data.vertices if .78 < (v.co.z - lo) / H < .88 and SIDE < abs(v.co.y) / H < SIDE + .08)          # the back where the wings grow
wing.data.transform(Matrix.Scale(WING * H / (box(wing)[2][1] - box(wing)[2][0]), 4)); b = box(wing)
wing.data.transform(Matrix.Translation(Vector((spine + BACK * H - (b[0][0] + b[0][1]) / 2, SIDE * H - b[1][0], lo + TOP * H - b[2][1]))))
other = wing.copy(); other.data = wing.data.copy(); bpy.context.scene.collection.objects.link(other); other.name = other.data.name = 'wing_light_right'
other.data.transform(Matrix.Scale(-1, 4, Vector((0, 1, 0)))); other.data.flip_normals()
whip.data.transform(Matrix.Translation(Vector((.10 * H, -.52 * H, lo + .5 * WHIP * H))) @ Matrix.Scale(WHIP * H, 4))
print('SET triangles', sum(len(q.vertices) - 2 for o in (body, wing, other, whip) for q in o.data.polygons), 'span', round((box(wing)[1][1] - box(other)[1][0]) / H, 2))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True)
