"""The golden dragon of the Titan with the saddle of the Dragon Knight on it, and its wing as the kit wants it (T703).

    blender -b --factory-startup --python-exit-code 1 -P dress_dragon.py -- <light dir of the unit> <saddle-light.glb> <out dir>

In the space of the light dragon: 1 long, nose to +X, moved back by BACK so that its feet stand round the middle. Writes horse-light.glb (with the saddle, `_TACK` 4),
skin-light.glb (bare) and wing-light.glb: the light wing is a right one, tip to -Y; the kit (humans/kit/horse.py, wing) wants a left one, tip +Y, leading edge +Z.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
src, saddle, out = sys.argv[sys.argv.index('--') + 1:][:3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
BACK = .80 / 5.6; SCALE, AT, GAP = (.145, .250, .110), (.190, 0, .197), .004   # saddle: metres of the light dragon


def load(f):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    t = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(t)
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    return o
def save(name, *o):
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[0]
    if len(o) > 1: bpy.ops.object.join()
    bpy.ops.export_scene.gltf(filepath=f'{out}/{name}', export_format='GLB', use_selection=True, export_attributes=True, export_tangents=True)


d = load(src + '/dragon-light.glb'); s = load(saddle)
bm = bmesh.new(); bm.from_mesh(s.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < .42], context='FACES'); bm.to_mesh(s.data); bm.free()      # no stirrups: his feet hang free beside the dragon
s.data.transform(Matrix.Translation(AT) @ Matrix.Diagonal((*SCALE, 1))); t = BVHTree.FromPolygons([v.co for v in d.data.vertices], [tuple(p.vertices) for p in d.data.polygons]); moved = 0
for _ in range(3):
    for v in s.data.vertices:
        p, n, _, far = t.find_nearest(v.co); within = (v.co - p).dot(n) < 0
        if within or far < GAP: v.co = p + n * GAP; moved += 1
print('SADDLE', len(s.data.polygons), 'moved', moved, 'dragon', len(d.data.polygons))
for o, k in ((d, 0), (s, 4)):
    o.data.transform(Matrix.Translation((-BACK, 0, 0)))
    for a in o.data.attributes.new('_TACK', 'FLOAT', 'POINT').data: a.value = k
save('skin-light.glb', d); save('horse-light.glb', d, s)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); w = load(src + '/wing-light.glb'); w.data.transform(Matrix(((0, 0, -1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))); w.data.flip_normals(); save('wing-light.glb', w)
c = np.array([v.co for v in w.data.vertices]); print('WING', c.min(0).round(3), c.max(0).round(3))
