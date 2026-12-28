"""Put the shared humanoid skeleton in the joined Dwarf Hero and weight it (T583, method of T212 and T219).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with hero-joined.blend and grip.json> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own. Two bones more:
`weapon_r` under `hand_r` for the hammer, `weapon_l` under `hand_l` for the standard, origin where the hand closes,
+Y to the head of the piece, +Z to its front. Left alone they follow the hands; with keys the piece slides or falls.
"""
import json, os, shutil, sys
import bpy
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../dwarf-infantry/light')]
from humanoid_rig import build_armature, BONES
from bake import _pixels

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'hero-joined.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
o = bpy.data.objects['DwarfHero']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.03):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .02) & (X < .3))), (lambda x: middle(0, x, Z > .98))
knee, ankle, el, wr = leg(.36), leg(.18), arm(.45), arm(.62)
J = {'pelvis': (0, .000, .720), 'spine_01': (0, .000, .800), 'spine_02': (0, .004, .905), 'spine_03': (0, .015, 1.020), 'neck_01': (0, .034, 1.215), 'head': (0, .024, 1.285),
     'clavicle_l': (.050, .034, 1.165), 'upperarm_l': (.225, .036, 1.130), 'lowerarm_l': (.435, el[1], el[2]), 'hand_l': (.636, wr[1], wr[2]),
     'thigh_l': (.120, .000, .640), 'calf_l': (knee[0], knee[1] - .004, .365), 'foot_l': (ankle[0], ankle[1], .105), 'ball_l': (ankle[0] + .006, -.110, .031)}
print('JOINTS', {k: tuple(round(float(c), 3) for c in v) for k, v in J.items()})
rig = build_armature(J)
bpy.ops.object.mode_set(mode='EDIT')
for name, hand, piece in (('weapon_r', 'hand_r', 'hammer'), ('weapon_l', 'hand_l', 'standard')):
    g = grip[piece]; e = rig.data.edit_bones.new(name); e.head = Vector(g['at']); e.tail = e.head + Vector(g['front']) * .08; e.align_roll(Vector(g['edge'])); e.parent = rig.data.edit_bones[hand]; e.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

names = [b['name'] for b in BONES] + ['weapon_r', 'weapon_l']; ix = {k: i for i, k in enumerate(names)}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(t, keys):
    r = np.zeros((n, len(names)))
    for k, a, b in keys: r[:, ix[k]] += (ramp(t, *a) if a else 1.) * (1 - ramp(t, *b) if b else 1.)
    return r
def only(**k):
    r = np.zeros((n, len(names)))
    for b, w in k.items(): r[:, ix[b]] = w
    return r


W = chain(Z, [('pelvis', None, (.72, .82)), ('spine_01', (.72, .82), (.82, .91)), ('spine_02', (.82, .91), (.91, 1.00)), ('spine_03', (.91, 1.00), (1.22, 1.26)), ('neck_01', (1.22, 1.26), (1.26, 1.30)), ('head', (1.26, 1.30), None)])
# colour of every point, to tell beard, gold and skin apart
px = _pixels(bpy.data.images['hero_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
for p in me.polygons:
    c = np.mean([uv[l].uv for l in p.loop_indices], axis=0)
    for l in p.loop_indices:
        u = np.array(uv[l].uv) * .6 + c * .4; i = me.loops[l].vertex_index; rgb[i] += px[int(u[1] * size) % size, int(u[0] * size) % size, :3]; cnt[i] += 1
rgb /= np.maximum(cnt, 1)[:, None]; edges = np.array([e.vertices[:] for e in me.edges]); r_, g_, b_ = rgb.T
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
box = skin & (abs(X) < .125) & (Y < -.03) & (Z > 1.18) & (Z < 1.40)
hair = box & ((g_ < r_ * .74) & (r_ < .66) | (Z > 1.30))         # the beard is short: it goes with the head, only its tip gives a little
for _ in range(3): a = around(hair * 1.); hair = box & ((hair & (a > .3)) | (a > .7))
tip = .75 + .25 * ramp(Z, 1.20, 1.26); W = np.where(hair[:, None], only(head=tip, spine_03=1 - tip), W)
gold = skin & (r_ > b_ * 1.9) & (g_ > r_ * .60) & ~hair & (Z > .94)
for _ in range(2): a = around(gold * 1.); gold = skin & ~hair & (Z > .94) & ((gold & (a > .3)) | (a > .7))
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; w = chain(d, [('spine_03', None, (.12, .19)), ('clavicle_' + q, (.12, .19), (.19, .28)), ('upperarm_' + q, (.19, .28), (.40, .475)), ('lowerarm_' + q, (.40, .475), (.622, .648)), ('hand_' + q, (.622, .648), None)])
    low = ramp(Z, .96, 1.05); on = (ramp(d, .12, .21) * (low + (1 - low) * ramp(d, .24, .34)))[:, None]; free = (~hair & (Z > .85))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)
    # breast plate stiff on the chest; its shoulder caps go with the arm by a part, or the steel would come through
    plate = gold & (d > 0) & (d < .40); up = ramp(d, .17, .34) * ramp(Z, 1.10, 1.18); w = only(**{'spine_03': 1 - ramp(d, .12, .24) * ramp(Z, 1.10, 1.18), 'clavicle_' + q: ramp(d, .12, .24) * ramp(Z, 1.10, 1.18)}); arm_ = only(**{'upperarm_' + q: 1.})
    W = np.where(plate[:, None], w * (1 - .55 * up[:, None]) + arm_ * .55 * up[:, None], W)
legs = np.zeros(n, bool)
for s, q in ((1, 'l'), (-1, 'r')):                               # legs under the skirt of plates; it follows the thighs only in part
    d = X * s; own = skin & (d > 0) & (Z < .515)
    w = chain(-Z, [('thigh_' + q, None, (-.41, -.32)), ('calf_' + q, (-.41, -.32), (-.150, -.090)), ('foot_' + q, (-.150, -.090), None)])
    toe = (ramp(-Y, .070, .135) * (Z < .12))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W); legs |= own
skirt = skin & (Z < .83) & ~legs; t = ramp(-Z, -.83, -.53) * .80; r = ramp(X, -.12, .12)
W = np.where(skirt[:, None], W * (1 - t)[:, None] + only(thigh_l=t * r, thigh_r=t * (1 - r)), W)
stiff = legs & (Z < .45) | hair | gold
for _ in range(5):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
W[skin & (Z > 1.33)] = only(head=1.)[0]
for s, q in ((1, 'l'), (-1, 'r')): W[skin & (X * s > .645)] = only(**{'hand_' + q: 1.})[0]
W[part == 1] = only(head=1.)[0]; W[part == 2] = only(weapon_r=1.)[0]; W[part == 3] = only(weapon_l=1.)[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('beard', int(hair.sum()), 'gold', int(gold.sum()), 'legs', int(legs.sum()), 'skirt', int(skirt.sum()))
if '--show' in sys.argv: np.savez(os.path.join(out, 'groups.npz'), co=co, hair=hair, gold=gold, legs=legs, skirt=skirt, rgb=rgb)

if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-hero.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarf-hero.glb'), export_format='GLB', export_animations=False, export_tangents=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarfHero.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
