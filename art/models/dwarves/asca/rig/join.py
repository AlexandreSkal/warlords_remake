"""Join the light parts of the Catapult in one mesh with one texture set (T502, from the Battering Ram, T426).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <dir with the *-light.glb of model/light> <out dir> [--draft]
--draft bakes small pictures. Metres, wheels 0.70 m, facing -Y, ground 0.
One wheel is baked and copied after that: the four share their part of the picture, which leaves more
pixels for everything. The right wheels are the left one turned half round, never mirrored.
Writes asca-joined.blend and .glb. Vertex attribute `part`: the index in PARTS.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from machine import FILES, HUBS, PARTS, SCALE

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
ONCE = [p for p in PARTS if p[:5] != 'wheel' or p == 'wheel_fl']                                  # the rest are copies


def load(part):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, FILES[part] + '-light.glb')); bpy.context.view_layer.update()
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(Matrix.Scale(SCALE, 4) @ m); o.matrix_world = Matrix(); o.name = part
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


o = ju.join([load(p) for p in ONCE], 'Catapult')
bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']                          # join() counts the pieces it was given
for v in bm.verts: v[lay] = PARTS.index(ONCE[v[lay]])
bm.to_mesh(o.data); bm.free()
BODY = PARTS.index('body')
# the underside of the chassis is hardly seen; the game camera looks at caps, arm, stones and sling
ju.one_texture(o, 'asca', SIZE, SMALL, lambda c, part: part != BODY or c.z > 1.0 * SCALE, gain=1.3)

bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']
def copy(one, other, m):
    own = [f for f in bm.faces if f.verts[0][lay] == PARTS.index(one)]
    new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']; vs = [g for g in new if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.transform(bm, matrix=m, verts=vs)
    for v in vs: v[lay] = PARTS.index(other)
for name in HUBS:
    turn = Matrix.Rotation(math.pi, 4, 'Z') if name[-1] == 'r' else Matrix()
    if name != 'wheel_fl': copy('wheel_fl', name, Matrix.Translation(HUBS[name]) @ turn @ Matrix.Translation(-HUBS['wheel_fl']))
bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'asca-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'asca-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
