"""Join the light parts of the Gobshooter and its goblin in one mesh with one texture set, on their own skeleton (T675).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <dir with the *-light.glb and goblin-seated.blend> <out dir> [--draft]
One wheel is baked and copied after that; the right one is the left one turned half round, never mirrored.
Writes gobshooter.blend, gobshooter.glb and SK_Gobshooter.fbx. Vertex attribute `part`: the index in PARTS.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from machine import *

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024); os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); return o


with bpy.data.libraries.load(os.path.join(src, 'goblin-seated.blend')) as (a, b): b.objects = [n for n in a.objects if n in ('goblin_light', 'Armature')]
man, bones = (next(o for o in b.objects if o.type == t) for t in ('MESH', 'ARMATURE'))
bpy.context.scene.collection.objects.link(man); bpy.context.scene.collection.objects.link(bones); bpy.context.view_layer.update(); man.data.uv_layers[0].name = 'src'; man.modifiers.clear(); man.parent = None; man.matrix_world = Matrix()
his = lambda k: 'goblin' if k == 'pelvis' else k
rest = {his(q.name): (q.head_local.copy(), q.tail_local.copy(), q.matrix_local.col[2].to_3d()) for q in bones.data.bones}; above = {q.name: his(q.parent.name) if q.parent else None for q in bones.data.bones}; bpy.data.objects.remove(bones)
o = ju.join([man if p == 'goblin' else load('wheel' if p == 'wheel_fl' else p) for p in PARTS if p != 'wheel_fr'], 'Gobshooter')
SHARE = {'goblin': 2.0, 'seat': 1.25, 'body': .85, 'wheel_fl': .95, 'winch': .8, 'bow': 1.1}
ju.one_texture(o, 'gobshooter', SIZE, SMALL, lambda c, part: SHARE[PARTS[part]] * (.45 if PARTS[part] != 'goblin' and c.z < LOW and abs(c.x) < .4 else 1.0))
bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; own = [f for f in bm.faces if f.verts[0][lay] == PARTS.index('wheel_fl')]
new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']; vs = [g for g in new if isinstance(g, bmesh.types.BMVert)]
bmesh.ops.transform(bm, matrix=Matrix.Translation(HUBS['wheel_fr']) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation(-HUBS['wheel_fl']), verts=vs)
for v in vs: v[lay] = PARTS.index('wheel_fr')
bm.to_mesh(o.data); bm.free(); o.data.update()

# skeleton
data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + ((CORD[name[-1]][1] - at).normalized() if name.startswith('cord') else V((0, 1, 0))) * .15; e.align_roll(V((0, 0, 1)))
    if parent: e.parent = data.edit_bones[parent]
for name in GOBLIN: head, tail, z = rest[name]; e = data.edit_bones.new(name); e.head = head; e.tail = tail; e.align_roll(z); e.parent = data.edit_bones['seat' if name == 'goblin' else above[name]]
bpy.ops.object.mode_set(mode='OBJECT')

# weights: every part stiff on its bone, but for the limbs of the bow, the string, the tow rope and the goblin
me = o.data; n = len(me.vertices); co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); names = [b[0] for b in BONES] + GOBLIN; ix = {k: i for i, k in enumerate(names)}; W = np.zeros((n, len(names))); of = lambda k: part == PARTS.index(k)
took = {'ball_l': 'foot_l', 'ball_r': 'foot_r', 'weapon_r': 'hand_r', 'root': 'goblin', 'pelvis': 'goblin'}; g = {x.index: x.name for x in o.vertex_groups}
for i in np.flatnonzero(of('goblin')):
    for q in me.vertices[i].groups: W[i, ix[took.get(g[q.group], g[q.group])]] += q.weight
    keep = np.argsort(W[i])[:-4]; W[i, keep] = 0
for k in PARTS:
    if k not in ('bow', 'goblin'): W[of(k), ix[k]] = 1
near = [[] for _ in range(n)]
for e in me.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)


def shell(i):
    """All points joined to this one, over the seams that the picture cut too."""
    seen, todo = {i}, [i]
    while todo:
        for j in near[todo.pop()]:
            if j not in seen: seen.add(j); todo.append(j)
    return seen


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
bow = np.flatnonzero(of('bow')); cord = set()
for s in (1, -1): cord |= shell(int(min(bow, key=lambda i: (V(co[i]) - V((s * RING.x, RING.y, RING.z))).length)))
for i in bow:
    x, y, z = co[i]; s = 'l' if x > 0 else 'r'; x = abs(x)
    if i in cord: W[i, ix['cord_' + s]] = 1; continue
    a, b, c = ramp(x, .236, .25), ramp(x, .76, .92), ramp(x, .99, 1.12)
    for k, w in (('body', 1 - a), (f'bow_{s}_01', a * (1 - b)), (f'bow_{s}_02', b * (1 - c)), (f'bow_{s}_03', b * c)): W[i, ix[k]] = w
tow = shell(int(min(np.flatnonzero(of('seat')), key=lambda i: (V(co[i]) - V((0, WINCH[0] - .07, WINCH[1] - .085))).length)))
for i in tow:
    if co[i][1] > WINCH[0] - .16: W[i] = 0; W[i, ix['body']] = 1
W[W < .01] = 0; W /= W.sum(1, keepdims=True); o.vertex_groups.clear()
for i, k in enumerate(names):
    v = o.vertex_groups.new(name=k)
    for j in np.flatnonzero(W[:, i]): v.add([int(j)], float(W[j, i]), 'REPLACE')
at = me.attributes.new('cord', 'INT', 'POINT')
for i in cord: at.data[i].value = 1
for i in tow: at.data[i].value = 2
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'gobshooter.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'gobshooter.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Gobshooter.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones,', ju.count(o), 'triangles,', len(cord), 'points of string,', len(tow), 'of the tow rope', co.min(0).round(2), co.max(0).round(2))
