"""The Titan put together from its pieces: metres at the scale of VA02 (5.6 m to the tip), front +X (T522).

blender -b --factory-startup -P make_set.py -- <dir with *-light.glb or *-high.glb> <out.glb> [light|high] [share of the high triangles]

Only a preview, for the size and place of each piece: nothing is joined or rigged. King and bearers come posed (pose.py,
since T524); with `high` they are posed here. Places come from concept/character v001 and pose.py.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pose

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; kind = args[2] if len(args) > 2 else 'light'; share = float(args[3]) if len(args) > 3 else 1
bpy.ops.wm.read_factory_settings(use_empty=True); made = []; T, turned = Matrix.Translation, lambda deg: Matrix.Rotation(deg * 3.14159265 / 180, 4, 'Z')
FACE = turned(90)                                                          # the solid looks to -Y, the set to +X
HELM = .80                                                                 # width over the wings


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{name}-{kind}.glb')); bpy.context.view_layer.update()
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = name
    if kind == 'high' and name in ('body', 'bearer'): pose.apply(o, name)
    if kind == 'high' and name == 'throne': pose.widen_mesh(o.data)
    if share < 1 and len(o.data.polygons) > 50000: bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = share; bpy.ops.object.modifier_apply(modifier='d')
    return o


def put(o, m, name, first):
    c = o if first else o.copy()
    if not first: bpy.context.scene.collection.objects.link(c)
    c.name = name; c.matrix_world = m; made.append(c); return c


# ---------------------------------------------------------------- throne, standard, poles
for name in ('throne', 'standard'): put(load(name), FACE, name, True)
o = load('pole'); put(o, FACE @ T((-pose.WIDE, 0, 0)), 'pole_r', True); put(o, FACE @ T((1.30 + pose.WIDE, 0, 0)), 'pole_l', False)

# ---------------------------------------------------------------- bearers: as drawn on the right of the group, mirrored on the left
def mirrored(o):
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Diagonal((1, -1, 1, 1))); c.data.flip_normals(); return c
o = load('bearer'); twin = mirrored(o); shield = load('shield'); first = True
for n, a in pose.AT.items():
    put(o, T((a, pose.OUT, 0)), f'bearer_{n}l', n == 'f'); put(twin, T((a, -pose.OUT, 0)), f'bearer_{n}r', n == 'f')
    for s, k in ((1, 'l'), (-1, 'r')):
        put(shield, T((a + .02, s * (pose.OUT + .55), .92)) @ turned(0 if s < 0 else 180) @ T((0, 0, -3)), f'shield_{n}{k}', first); first = False

# ---------------------------------------------------------------- king, his helmet, and the hammer in his fist
put(load('body'), Matrix(), 'king', True); put(load('pads'), Matrix(), 'pads', True)
put(load('helmet'), T(Vector(pose.HEAD) + Vector((.01 - .096 * HELM, 0, .070 - .054 * HELM))) @ Matrix.Scale(HELM, 4), 'helmet', True)
z = Vector(pose.HAFT); f = Vector((1, 0, .35)); y = -(f - z * f.dot(z)).normalized()                                  # the badge looks forward and up
put(load('hammer'), T(Vector(pose.GRIP)) @ Matrix((y.cross(z), y, z)).transposed().to_4x4() @ Matrix.Scale(pose.HAMMER, 4) @ T((0, 0, -pose.HELD)), 'hammer', True)

bpy.context.view_layer.update(); count = {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in made}
bpy.ops.object.select_all(action='DESELECT')
for o in made: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_tangents=kind == 'light'); print('SET triangles', sum(count.values()), count)
