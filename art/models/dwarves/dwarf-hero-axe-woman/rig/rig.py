"""Put the shared humanoid skeleton in the joined Axe Woman and weight it (T606, method of T583).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with axe-woman-joined.blend and grip.json> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are her own. Eleven bones more:
`weapon_r` under `hand_r` for the axe and `weapon_l` under `hand_l` for the standard, as the Dwarf Hero; the six of the banner
(banner.py, T588); `cape_01` to `cape_03`, a chain under `spine_03` down her half cape, +Y down the cloth, +Z out of her back.
The axe is an object of its own, without weights, on the empty `socket_weapon_r`; it is exported apart, as SM_WarAxe.fbx.
"""
import json, math, os, shutil, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../dwarf-infantry/light'), os.path.join(HERE, '../../dwarf-hero/rig')]
from humanoid_rig import build_armature, BONES
from bake import _pixels
from banner import add_cloth, PLACE

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'axe-woman-joined.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
o, axe = bpy.data.objects['AxeWoman'], bpy.data.objects['WarAxe']; me = o.data
bm = bmesh.new(); bm.from_mesh(me); uvs = bm.loops.layers.uv.active; was = {v: v.link_loops[0][uvs].uv.copy() for v in bm.verts if v.link_loops}      # small holes left where hair and cape were cut free
for f in bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and max(v.co.x for v in e.verts) < 0], sides=8)['faces']:
    for l in f.loops: l[uvs].uv = was[l.vert]
bmesh.ops.dissolve_degenerate(bm, edges=[e for e in bm.edges if e.verts[0].co.x * e.verts[1].co.x > 0], dist=.0012)
while (loose := [f for f in bm.faces if sum(e.is_boundary for e in f.edges) > 1 and max(v.co.x for v in f.verts) < 0]): bmesh.ops.delete(bm, geom=loose, context='FACES')      # splinters between braid and cap
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free(); n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0

J = {'pelvis': (0, .000, .720), 'spine_01': (0, .000, .800), 'spine_02': (0, .004, .905), 'spine_03': (0, .015, 1.020), 'neck_01': (0, .034, 1.215), 'head': (0, .024, 1.285),
     'clavicle_l': (.050, .034, 1.165), 'upperarm_l': (.215, .036, 1.115), 'lowerarm_l': (.430, .036, 1.106), 'hand_l': (.630, .032, 1.110),
     'thigh_l': (.125, .000, .640), 'calf_l': (.150, -.004, .360), 'foot_l': (.168, .012, .105), 'ball_l': (.173, -.112, .031)}
CAPE = [(.190, .150, 1.060), (.215, .160, .860), (.240, .170, .660), (.262, .178, .460)]
rig = build_armature(J)
bpy.ops.object.mode_set(mode='EDIT'); E = rig.data.edit_bones
for name, hand, piece in (('weapon_r', 'hand_r', 'axe'), ('weapon_l', 'hand_l', 'standard')):
    g = grip[piece]; e = E.new(name); e.head = Vector(g['at']); e.tail = e.head + Vector(g['front']) * .08; e.align_roll(Vector(g['edge'])); e.parent = E[hand]; e.use_connect = False
for i in range(3):
    e = E.new(f'cape_0{i + 1}'); e.head, e.tail = CAPE[i], CAPE[i + 1]; e.align_roll(Vector((0, 1, 0))); e.parent = E[f'cape_0{i}' if i else 'spine_03']; e.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

names = [b['name'] for b in BONES] + ['weapon_r', 'weapon_l', 'cape_01', 'cape_02', 'cape_03']; ix = {k: i for i, k in enumerate(names)}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(t, keys):
    r = np.zeros((n, len(names)))
    for k, a, b in keys: r[:, ix[k]] += (ramp(t, *a) if a else 1.) * (1 - ramp(t, *b) if b else 1.)
    return r
def only(**k):
    r = np.zeros((n, len(names)))
    for b, w in k.items(): r[:, ix[b]] = w
    return r


# colour of every point, to tell hair, skin and cape from the coat
px = _pixels(bpy.data.images['axewoman_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
for p in me.polygons:
    c = np.mean([uv[l].uv for l in p.loop_indices], axis=0)
    for l in p.loop_indices:
        u = np.array(uv[l].uv) * .6 + c * .4; i = me.loops[l].vertex_index; rgb[i] += px[int(u[1] * size) % size, int(u[0] * size) % size, :3]; cnt[i] += 1
rgb /= np.maximum(cnt, 1)[:, None]; edges = np.array([e.vertices[:] for e in me.edges]); r_, g_, b_ = rgb.T
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
def even(k, where, times):
    for _ in range(times): a = around(k * 1.); k = where & ((k & (a > .3)) | (a > .7))
    return k


cape = skin & (np.array([d.value for d in me.attributes['cape'].data]) == 1)

# legs: climb from the boots along the edges, never down again, so that the inner wall of the coat stays out
near = [[] for _ in range(n)]
for a, b in edges: near[a].append(b); near[b].append(a)
legs = skin & ~cape & (Z < .430); todo = list(np.flatnonzero(legs))
while todo:
    i = todo.pop()
    for j in near[i]:
        if not legs[j] and not cape[j] and Z[j] >= Z[i] - .002 and Z[j] < .64 and (abs(abs(X[j]) - .140) < .125 and Y[j] > -.150): legs[j] = True; todo.append(j)

trunk = [('pelvis', None, (.72, .82)), ('spine_01', (.72, .82), (.82, .91)), ('spine_02', (.82, .91), (.91, 1.00)), ('spine_03', (.91, 1.00), (1.20, 1.24)), ('neck_01', (1.20, 1.24), (1.25, 1.285)), ('head', (1.25, 1.285), None)]
W = chain(Z, trunk)
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; w = chain(d, [('spine_03', None, (.12, .19)), ('clavicle_' + q, (.12, .19), (.18, .27)), ('upperarm_' + q, (.18, .27), (.390, .470)), ('lowerarm_' + q, (.390, .470), (.618, .642)), ('hand_' + q, (.618, .642), None)])
    low = ramp(Z, .97, 1.06); on = (ramp(d, .14, .22) * (low + (1 - low) * ramp(d, .24, .32)))[:, None]; free = ((Z > .87) & (Z < 1.27))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)
warm = np.array([d.value for d in me.attributes['hair'].data]) == 1; beside = (X < -.080) & (Z > 1.08) & (Z < 1.31)      # beside the cap join.py says what is hair
# steel cap on her right shoulder: with the shoulder beside the neck, more with the arm at its outer rim
steel = skin & (X < -.105) & (X > -.335) & (Z > 1.120) & (Z < 1.30) & ~warm
k = .15 + .50 * ramp(-X, .15, .32); W = np.where(steel[:, None], only(clavicle_r=1 - k, upperarm_r=k), W)
# hair and face go with the head; the braids lie on the coat, so they leave the head just under the jaw and then go with the chest
hair = skin & (r_ > b_ * 1.6) & (r_ > .10) & (abs(X) < .24) & (Z > .76) & ((Z > 1.262) | (Y < 0))
face = skin & (Z > 1.268) & (abs(X) < .30) & ~cape & ~steel & ~(beside & ~warm)
braid = even(hair & (Y < .03) & (Z < 1.30) & (abs(X) > .045), skin & (Z > .76) & (Z < 1.30) & (Y < .03) & (abs(X) < .20), 1)
h = ramp(Z, 1.16, 1.285)[:, None]; lying = chain(np.minimum(Z, 1.18), trunk)
W = np.where(braid[:, None], only(head=1.) * h + lying * (1 - h), W); W = np.where((face & ~braid)[:, None], only(head=1.), W)

for s, q in ((1, 'l'), (-1, 'r')):                               # legs under the long coat; it follows the thighs only in part
    d = X * s; own = legs & (d > 0)
    w = chain(-Z, [('thigh_' + q, None, (-.415, -.305)), ('calf_' + q, (-.415, -.305), None)]); step = np.maximum(ramp(-Z, -.150, -.085), ramp(-Y, .075, .125) * ramp(-Z, -.215, -.165))[:, None]; w = w * (1 - step) + only(**{'foot_' + q: 1.}) * step
    toe = (ramp(-Y, .080, .145) * ramp(-Z, -.115, -.075))[:, None]; W = np.where(own[:, None], w * (1 - toe) + only(**{'ball_' + q: 1.}) * toe, W)
skirt = skin & (Z < .82) & ~legs & ~cape & ~braid; t = ramp(-Z, -.80, -.54) * .85; r = ramp(X, -.10, .10)
W = np.where(skirt[:, None], W * (1 - t)[:, None] + only(thigh_l=t * r, thigh_r=t * (1 - r)), W)
# half cape: fixed on the shoulder, then down its three bones
top = only(spine_03=.6, clavicle_l=.4); fall = chain(-Z, [('cape_01', None, (-.91, -.81)), ('cape_02', (-.91, -.81), (-.71, -.61)), ('cape_03', (-.71, -.61), None)]); k = (ramp(-Z, -1.13, -1.01) * np.maximum(ramp(Y, .085, .135), ramp(-X, -.30, -.24) * ramp(Y, .02, .08)))[:, None]      # what lies on the arm stays with it
for i in np.flatnonzero(cape):                                   # on the shoulder the cape moves with the coat it was cut from
    twin = np.linalg.norm(co - co[i], axis=1); twin[cape | ~skin] = 9; j = int(twin.argmin()); top[i] = W[j] if twin[j] < .08 else top[i]
W = np.where(cape[:, None], top * (1 - k) + fall * k, W)

hard = legs & (Z < .28) | steel | (face & (Z > 1.30)) | (skin & (abs(X) > .650))
for _ in range(5):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(hard[:, None], W, .5 * W + .5 * m)
for i in np.flatnonzero(cape):                                   # its border was cut from the coat: where the cape only lies there, both sides of the cut stay together
    twin = np.linalg.norm(co - co[i], axis=1); twin[cape | ~skin] = 9; j = int(twin.argmin())
    if twin[j] < .002: W[i] = W[j] * (1 - k[i]) + W[i] * k[i]
for s, q in ((1, 'l'), (-1, 'r')): W[skin & (X * s > .645)] = only(**{'hand_' + q: 1.})[0]
W[part == 1] = only(weapon_l=1.)[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('cape', int(cape.sum()), 'legs', int(legs.sum()), 'skirt', int(skirt.sum()), 'braids', int(braid.sum()), 'steel', int(steel.sum()), 'banner', add_cloth(rig, o, grip, 1), 'bones', len(rig.data.bones))
if '--show' in sys.argv: np.savez(os.path.join(out, 'groups.npz'), co=co, ed=edges, rgb=rgb, cape=cape, legs=legs, skirt=skirt, braid=braid, steel=steel, face=face)

# the axe on its socket: haft +Z is +Y of the bone, blade +X is +Z of the bone
def on_bone(ob, bone, world): ob.parent = rig; ob.parent_type = 'BONE'; ob.parent_bone = bone; bpy.context.view_layer.update(); ob.matrix_world = world
world = axe.matrix_world.copy(); socket = bpy.data.objects.new('socket_weapon_r', None); socket.empty_display_size = .05; bpy.context.scene.collection.objects.link(socket)
on_bone(socket, 'weapon_r', world); bpy.context.view_layer.update(); axe.parent = socket; axe.matrix_parent_inverse = Matrix(); axe.matrix_basis = Matrix(); bpy.context.view_layer.update()
gap = max(abs(a - b) for r1, r2 in zip(axe.matrix_world, world) for a, b in zip(r1, r2)); assert gap < 1e-4, gap

if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'axe-woman.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'axe-woman.glb'), export_format='GLB', export_animations=False, export_tangents=True)
FBX = dict(use_selection=True, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); o.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_AxeWoman.fbx'), object_types={'ARMATURE', 'MESH'}, **FBX)
axe.parent = None; axe.matrix_world = Matrix(); bpy.ops.object.select_all(action='DESELECT'); axe.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SM_WarAxe.fbx'), object_types={'MESH'}, **FBX)
print('RIGGED', len(rig.data.bones), 'bones')
