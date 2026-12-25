"""Join the light parts of the Ballista in one mesh with one texture set (T314).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <dir with the *-light.glb of model/light> <out dir> [--draft]
--draft bakes small pictures. Metres, wheels 0.75 m, facing -Y, ground 0.
One wheel is baked and copied after that: the four share their part of the picture, which leaves
more pixels for everything. The right wheels are the left one turned half round, never mirrored.
Writes ballista-joined.blend and .glb. Vertex attribute `part`: the index in PARTS.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from machine import PARTS, SCALE, HUBS

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(Matrix.Scale(SCALE, 4) @ m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


o = ju.join([load({'wheel_fl': 'wheel'}.get(p, p)) for p in PARTS if p not in ('wheel_fr', 'wheel_rl', 'wheel_rr')], 'Ballista')
WHEEL = PARTS.index('wheel_fl')
# the underside of the carriage and what lies deep inside is hardly seen: the rest gets more of the picture
ju.one_texture(o, 'ballista', SIZE, SMALL, lambda c, part: part != 0 or c.z > .60 * SCALE, gain=1.3)

bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; own = [f for f in bm.faces if f.verts[0][lay] == WHEEL]
at = Matrix.Translation(HUBS['wheel_fl'])
for name in ('wheel_fr', 'wheel_rl', 'wheel_rr'):
    new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']; vs = [g for g in new if isinstance(g, bmesh.types.BMVert)]
    turn = Matrix.Rotation(math.pi, 4, 'Z') if name[-1] == 'r' else Matrix()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(HUBS[name]) @ turn @ at.inverted(), verts=vs)
    for v in vs: v[lay] = PARTS.index(name)
bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'ballista-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'ballista-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
