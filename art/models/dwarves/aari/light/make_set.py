"""The Griffon put together from its pieces: body and two wings, still separate (T504).

blender -b --factory-startup -P make_set.py -- <folder> <out.glb> [light|high]

The right wing is the mirror of the left one. ROOT is where the middle of the root chord sits, from the side and the
view from above of concept/character v001: on top of the shoulder, right behind the mane.
"""
import math, os, sys
import bpy
from mathutils import Matrix

src, out, *kind = sys.argv[sys.argv.index('--') + 1:]; kind = kind[0] if kind else 'light'
ROOT, RAISE = (.19, .09, 1.06), math.radians(6)
PITCH = math.radians(5)                                                    # the rear edge lies on the back
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{name}-{kind}.glb')); o = bpy.context.selected_objects[0]
    o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.name = o.data.name = name; return o


body, wing = load('body'), load('wing')
wing.data.transform(Matrix.Translation(ROOT) @ Matrix.Rotation(RAISE, 4, 'X') @ Matrix.Rotation(-PITCH, 4, 'Y')); wing.name = 'wing_l'
other = wing.copy(); other.data = wing.data.copy(); other.name = 'wing_r'; bpy.context.scene.collection.objects.link(other)
other.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); other.data.flip_normals()
y = [v.co.y for v in wing.data.vertices]
print('SET triangles', sum(len(q.vertices) - 2 for o in (body, wing, other) for q in o.data.polygons), 'span', round(2 * max(y), 2))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=kind == 'light')
