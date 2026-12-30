"""All high parts together on the lizard: -- <folder with the parts> <out.glb> (T676). PLACE is where each part goes in the metre frame of the lizard; the light model uses the same."""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
BIG = .84; SEAT = Vector((0, -.395, .725)); GRIP = SEAT + Vector((0, -.408, .330)) * BIG                                          # 0 of seated-high; the bar in his fists
LEAN = 12; STANDARD = Matrix.Translation((0, -.140, .985)) @ Matrix.Rotation(math.radians(-LEAN), 4, 'X') @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Scale(1.9, 4)
PLACE = {'mount-metres': Matrix(), 'harness-high': Matrix(), 'seated-high': Matrix.Translation(SEAT) @ Matrix.Scale(BIG, 4), 'grip-high': Matrix.Translation(GRIP) @ Matrix.Scale(BIG, 4), 'standard-high': STANDARD}
if __name__ == '__main__':
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True)
    for n, m in PLACE.items():
        f = os.path.join(src, n + '.glb')
        if not os.path.exists(f): print('NONE', f); continue
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f)
        for o in [o for o in bpy.data.objects if o not in old and o.parent is None]: o.matrix_world = m @ o.matrix_world
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB'); print('PUT', out)
