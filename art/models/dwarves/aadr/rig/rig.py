"""Give the joined Dragon its own skeleton and weights (T506; method of the Eagle, T351).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with aadr-joined.blend> <out dir>
Its bones are in dragon.py, `root` on top as in every unit. Every point of a wing follows the painted bones beside it: on a
bone only that one, on the skin the two it hangs between. The wing roots stay on the trunk inside the body.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from dragon import ARM, BONES, ENDS, FINGERS, FORE, HIND, HINGE, KNEE, PARTS

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'aadr-joined.blend'))
o = bpy.data.objects['Dragon']; me = o.data; co = np.array([v.co for v in me.vertices]); n = len(co); X, Y, Z = co.T
part, below = (np.array([d.value for d in me.attributes[k].data]) for k in ('part', 'jaw'))

data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at, axes in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + axes.col[1] * .16; e.align_roll(axes.col[2])
    if parent: e.parent = data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

names = [b[0] for b in BONES]; W = {k: np.zeros(n) for k in names}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(share, along, first, keys):
    """keys: (bone, from, to): the weight moves on to this bone between the two places."""
    left = share.copy(); rest = first
    for bone, a, b in keys: t = ramp(along, a, b); W[rest] += left * (1 - t); left = left * t; rest = bone
    W[rest] += left
def near(p, line, flat=False):
    """Distance of each point to a line of joints, and how far along the line its nearest place is."""
    q = np.array(line, float); best = np.full(len(p), 9.); at = np.zeros(len(p)); gone = 0; dims = 2 if flat else 3
    for a, b in zip(q, q[1:]):
        d = b - a; long = np.linalg.norm(d); t = np.clip(((p - a)[:, :dims] @ d[:dims]) / (d[:dims] @ d[:dims]), 0, 1); far = np.linalg.norm((p - a - t[:, None] * d)[:, :dims], axis=1)
        at = np.where(far < best, gone + t * long, at); best = np.minimum(best, far); gone += long
    return best, at
length = lambda line, upto=None: float(np.linalg.norm(np.diff(np.array(line, float)[:None if upto is None else upto + 1], axis=0), axis=1).sum())
def trunk(share): chain(np.where(Y < .55, share, 0.), -Y, 'pelvis', [('spine_01', -.26, .10), ('neck_01', .40, .60), ('neck_02', .64, .80), ('head', .88, 1.0)]); chain(np.where(Y >= .55, share, 0.), Y, 'pelvis', [('tail_01', .56, .80), ('tail_02', 1.03, 1.27), ('tail_03', 1.50, 1.74)])

skin = part == 0; legs = np.zeros(n)
for s, k in (('l', 1), ('r', -1)):
    p = co * (k, 1, 1); mine = skin & (p[:, 0] > 0)
    for leg, low, top, room in ((FORE, .49, .70, (.10, .17)), (HIND, .50, .74, (.13, .21))):
        root = leg[0][1]; line = [q for _, q in leg] + [ENDS[leg[-1][0]]]; _, at = near(p, line)
        beside = 1 - ramp(np.hypot((p[:, 0] - root[0] - .03) * 1.4, Y - root[1]), *room)          # the thigh, not the belly between and before the legs
        amount = np.where(mine & (abs(Y - root[1]) < .35), np.where(Z < low - .04, 1, (1 - ramp(Z, low, top)) * np.maximum(beside, 1 - ramp(Z, low - .04, low))), 0); legs += amount
        a, b = length(line, 1), length(line, 2); chain(amount, at, f'{leg[0][0]}_{s}', [(f'{leg[1][0]}_{s}', a - .06, a + .05), (f'{leg[2][0]}_{s}', b - .05, b + .05)])
    # Wing: how much each painted bone holds a point; the arm is the fifth finger of the fan.
    wing = part == PARTS.index(f'wing_{s}'); q = p[wing]; got = [near(q, line, True) for line in [*FINGERS, ARM]]; far = np.stack([np.maximum(d - .018, 0) for d, _ in got], 1); order = far.argsort(1)
    held = np.zeros_like(far); rows = np.arange(len(q)); a, b = order[:, 0], order[:, 1]; t = far[rows, a] / np.maximum(far[rows, a] + far[rows, b], 1e-9); held[rows, a] = 1 - t; held[rows, b] = t
    past = 1 - ramp(np.hypot(q[:, 0] - FINGERS[0][0][0], q[:, 1] - FINGERS[0][0][1]), .03, .16)       # round the wrist everything is one hand
    hand = held[:, :4].sum(1); arm = held[:, 4]; turn = np.where(q[:, 0] > FINGERS[0][0][0], 1, ramp(q[:, 0], .74, .86)); arm, hand = np.where(past > 0, arm + hand * past * (1 - turn), arm), hand
    share = {f'wing_{s}_01': arm, f'wing_{s}_02': past * hand * turn}; knee = length(FINGERS[0], KNEE)
    outer = ramp(got[0][1], knee - .16, knee + .16); one = held[:, 0] * (1 - past); share[f'wing_{s}_02'] = share[f'wing_{s}_02'] + one * (1 - outer); share[f'wing_{s}_03'] = one * outer
    for i in (1, 2, 3): share[f'wing_{s}_0{i + 3}'] = held[:, i] * (1 - past)
    free = np.maximum(ramp(q[:, 0], .19, .34 + .08 * ramp(q[:, 1], .05, .25)), ramp(q[:, 0], .19, .34) * ramp(held[:, 3], .5, .9))      # the root stays on the trunk; the skin behind the arm gives way more slowly, the last finger does not bend
    for name, w in share.items(): W[name][wing] += w * free
    rest = np.zeros(n); rest[wing] = 1 - free; trunk(rest)
trunk(np.where(skin, 1 - legs, 0))
jaw = below * (1 - ramp(Y, HINGE[1] - .06, HINGE[1])); W['jaw'] += W['head'] * jaw; W['head'] *= 1 - jaw
M = np.stack([W[k] for k in names], 1); M[M < .01] = 0; rest = np.argsort(M, 1)[:, :-4]; np.put_along_axis(M, rest, 0, 1); M /= M.sum(1, keepdims=True)
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(M[:, i]): g.add([int(v)], float(M[v, i]), 'REPLACE')
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'aadr.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'aadr.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Dragon.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones; points without weight', int((M.sum(1) < .99).sum()))
