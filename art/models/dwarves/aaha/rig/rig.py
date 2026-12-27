"""Put the shared humanoid skeleton in the joined Harpy, give her wings bones and weight all of it (T561; from the Daemon, T309).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with aaha-joined.blend> <out dir> [--show]
Joints and wing bones are in harpy.py. At a joint of the legs the weight changes across the plane that halves the bend, for
the knee is folded and the calf lies close behind the thigh. Head and hair are stiff, claws and hind toes too.
--show paints the weights and stops.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
from humanoid_rig import BONES, build_armature
from harpy import J, PARTS, TIP, WING, WINGS

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'aaha-joined.blend'))
o = bpy.data.objects['Harpy']; me = o.data; co = np.array([v.co for v in me.vertices]); n = len(co); X, Y, Z = co.T
part = np.array([d.value for d in me.attributes['part'].data]); skin = part == 0; rig = build_armature(J)
bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for s, k in (('l', 1), ('r', -1)):
    parent = eb['spine_03']; line = [Vector((k * x, y, z)) for x, y, z in (*WING, TIP)]
    for name, a, b in zip(WINGS[s], line, line[1:]):
        e = eb.new(name); e.head = a; e.tail = a + (b - a).normalized() * .08; e.align_roll(Vector((0, 1, 0))); e.parent = parent; e.use_connect = False; parent = e
bpy.ops.object.mode_set(mode='OBJECT')

names = [b['name'] for b in BONES] + WINGS['l'] + WINGS['r']; ix = {k: i for i, k in enumerate(names)}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(first, keys):
    """keys: (bone, share): this share of the weight goes on from the bone before."""
    r = np.zeros((n, len(names))); left = np.ones(n); at = first
    for bone, t in keys: r[:, ix[at]] += left * (1 - t); left = left * t; at = bone
    r[:, ix[at]] += left; return r
def mix(a, b, t): return a * (1 - t)[:, None] + b * t[:, None]

# --- trunk, neck, head and hair
hair = ramp(np.hypot(X / 1.0, (Y - .005) / 1.0), .062, .085) * ramp(Z, 1.235, 1.262)             # what hangs round the neck
W = chain('pelvis', [('spine_01', ramp(Z, .82, .92)), ('spine_02', ramp(Z, .90, 1.02)), ('spine_03', ramp(Z, .99, 1.12)), ('neck_01', ramp(Z, 1.195, 1.255) * (1 - ramp(abs(X), .06, .12))), ('head', ramp(Z, 1.265, 1.325))])
only = lambda k: chain(k, []); W = mix(W, only('head'), hair)
# --- arms and legs
for s, k in (('l', 1), ('r', -1)):
    d = X * k; q = co * (k, 1, 1); under = np.maximum(ramp(Z, 1.07, 1.15), ramp(d, .19, .23))
    on = np.where(skin, ramp(d, .05, .13) * under * (1 - W[:, ix['head']] - W[:, ix['neck_01']]), 0)
    w = chain('clavicle_' + s, [('upperarm_' + s, ramp(d, .115, .215)), ('lowerarm_' + s, ramp(d, .345, .455)), ('hand_' + s, ramp(d, .550, .600))]); W = mix(W, w, on)
    hip, knee, heel, toes = (np.array(J[b + '_l']) for b in ('thigh', 'calf', 'foot', 'ball')); unit = lambda v: v / np.linalg.norm(v)
    across = lambda a, b, c: (q - b) @ unit(unit(b - a) + unit(c - b))
    calf = ramp(across(hip, knee, heel), -.045, .045) * ramp(-Z, -.610, -.570); foot = ramp(across(knee, heel, toes), -.035, .035) * calf
    front = ramp(-(Y - .002 - (Z - .065) * .6), -.008, .010); ball = ramp(-Z, -.165, -.115) * front
    leg = chain('thigh_' + s, [('calf_' + s, calf), ('foot_' + s, foot), ('ball_' + s, ball)])
    W = mix(W, leg, np.where(skin & (Z < .84), ramp(-Z, -.835, -.665) * ramp(d, -.025, .025), 0))
W /= W.sum(1, keepdims=True)
# --- a little smoother over the skin; stiff parts stay as they are
E = np.array([e.vertices[:] for e in me.edges]); stiff = ~skin | (hair > .5) | (Z > 1.33) | (abs(X) > .60) | (Z < .30)
for _ in range(2):
    s, c = np.zeros_like(W), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, E[:, a], W[E[:, b]]); np.add.at(c, E[:, a], 1)
    W = np.where(stiff[:, None], W, .5 * W + .5 * s / np.maximum(c, 1)[:, None])
# --- wings: the root stays on the back, inside it
for s, k in (('l', 1), ('r', -1)):
    d = X * k; a, b, c, e = WINGS[s]
    w = chain('spine_03', [(a, ramp(d, .09, .22)), (b, ramp(d, .27, .50)), (c, ramp(d, .59, .85)), (e, ramp(d, .89, 1.12))]); own = part == PARTS.index('wing_' + s); W[own] = w[own]
W[W < .01] = 0; np.put_along_axis(W, np.argsort(-W, 1)[:, 4:], 0, 1); W /= W.sum(1, keepdims=True)
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
if '--show' in sys.argv:
    vc = me.color_attributes.new('groups', 'FLOAT_COLOR', 'POINT'); c = W @ np.random.default_rng(5).random((len(names), 3)); nt = me.materials[0].node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'groups'
    for i in range(n): vc.data[i].color = (*c[i], 1)
    nt.links.new(a.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'show.blend')); sys.exit()

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'aaha.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'aaha.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Harpy.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
