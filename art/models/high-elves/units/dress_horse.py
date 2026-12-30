"""The shared horse in the armour of the Dragon Knight: cloth, mail, mask and saddle laid on it (T703).

    blender -b --factory-startup --python-exit-code 1 -P dress_horse.py -- <light dir of the unit> <out dir>

Everything in the space of the horse: 1 long, nose to +X. Each piece is scaled and turned to its place (PLACE), then no point of it stays inside the horse
or further off than it should hang; skin nobody sees under cloth and mail is taken away. Writes horse-light.glb (dressed) and skin-light.glb (bare: ride.py
takes the weights of the pieces from it, `skin` in RIDE).
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
# scale x, y, z; where its origin goes; degrees its front turns up; gap it keeps from what is under it
PLACE = {
    'horse-cloth': ((.64, .57, .44), (-.10, 0, -.208), 0, .016),
    'horse-mail': ((.52, .57, .50), (.205, 0, -.155), 0, .012),
    'horse-mask': ((.54, .54, .54), (.44, 0, -.019), 12, .004),
    'saddle': ((.36, .82, .36), (-.02, 0, -.080), 0, .005),
}
CREST = ((.08, .12, .16, .20, .24, .28, .32), (.212, .256, .296, .329, .352, .374, .387))      # the mane falls over the mail: skin above this line, less 6 cm of it, stays


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{src}/{name}-light.glb'); new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    t = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(t); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    return o


def tree(o): return BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
def inside(t, p):
    n = 0; at = Vector(p); way = Vector((.013, 1, .021)).normalized()
    while (h := t.ray_cast(at, way))[0] is not None: n += 1; at = h[0] + way * 1e-5
    return n % 2 == 1


horse = load('horse'); skin = tree(horse); bpy.ops.object.select_all(action='DESELECT'); horse.select_set(True); bpy.ops.export_scene.gltf(filepath=f'{out}/skin-light.glb', export_format='GLB', use_selection=True, export_tangents=True)
worn = []
for name, (scale, at, up, gap) in PLACE.items():
    o = load(name)
    if name == 'saddle':                                                         # a third stirrup hangs at its back, on one side only
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (c := f.calc_center_median()).x < -.12 and c.z < .60], context='FACES')
        for v in bm.verts: v.co.y *= 1 - .30 * min(max((.55 - v.co.z) / .2, 0), 1)      # the stirrups hang close to the belly, or the fallen horse lies on one
        bm.to_mesh(o.data); bm.free()
    if name == 'horse-cloth':                                                    # nor on the tips of the cloth
        for v in o.data.vertices: v.co.y *= 1 - .16 * min(max((.45 - v.co.z) / .2, 0), 1)
    o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(math.radians(-up), 4, 'Y') @ Matrix.Diagonal((*scale, 1)))
    moved = 0; under = tree(worn[0]) if name == 'saddle' else skin
    for _ in range(3):
        for v in o.data.vertices:
            if name == 'saddle' and v.co.z < .02: continue                       # the stirrups hang free
            p, n, _, d = under.find_nearest(v.co); within = inside(under, v.co) or (name == 'saddle' and inside(skin, v.co))
            if within or d < gap: w = (p - v.co).normalized() if within else (v.co - p).normalized(); v.co = p + w * gap; moved += 1
    print(name, 'triangles', len(o.data.polygons), 'moved', moved); worn.append(o)
cover = [(o.name, tree(o)) for o in worn if o.name != 'saddle']; tucked = np.zeros(len(horse.data.vertices), bool); bm = bmesh.new(); bm.from_mesh(horse.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.co.z > .392 for v in f.verts)], context='FACES'); bm.to_mesh(horse.data); bm.free(); tucked = np.zeros(len(horse.data.vertices), bool)      # its ears: the wings of the mask stand there
normals = [v.normal.copy() for v in horse.data.vertices]
for v, n in zip(horse.data.vertices, normals):                                   # skin that would come through a piece goes under it
    x, y, z = v.co; mane = x > .08 and z > np.interp(x, *CREST) - .06
    for name, t in cover:
        if mane and name != 'horse-mask': continue
        over = t.ray_cast(v.co - n * .001, n); back = t.ray_cast(v.co + n * .001, -n)
        if back[0] is not None and back[3] < (.07 if name == 'horse-cloth' else .045): v.co = back[0] - n * .008; tucked[v.index] = True
        elif over[0] is not None and over[3] < .06: tucked[v.index] = True; v.co = v.co - n * max(.008 - over[3], 0)
print('tucked', tucked.sum()); near = np.ones(len(tucked), bool)
for e in horse.data.edges: a, b = e.vertices; near[a] &= tucked[b]; near[b] &= tucked[a]
bm = bmesh.new(); bm.from_mesh(horse.data); gone = [f for f in bm.faces if all(tucked[v.index] and near[v.index] for v in f.verts)]; print('skin under them', len(gone)); bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(horse.data); bm.free()
for i, o in enumerate([horse] + worn):                                            # ride.py knows them by this number: 0 skin, 1 cloth, 2 mail, 3 mask, 4 saddle
    for d in o.data.attributes.new('_TACK', 'FLOAT', 'POINT').data: d.value = i
bpy.ops.object.select_all(action='DESELECT')
for o in [horse] + worn: o.select_set(True)
bpy.context.view_layer.objects.active = horse; bpy.ops.object.join(); print('DRESSED', len(horse.data.polygons)); bpy.ops.export_scene.gltf(filepath=f'{out}/horse-light.glb', export_format='GLB', use_selection=True, export_attributes=True, export_tangents=True)
