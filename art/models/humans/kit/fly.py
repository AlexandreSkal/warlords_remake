"""A beast that flies: body and wings in one mesh, one texture set, one skeleton (T703, first the Wyvern and the Phoenix; method of the Eagle and the Dragon, T351 and T506).

blender -b --factory-startup --python-exit-code 1 -P fly.py -- <unit> <dir with body-light.glb and wing-light.glb> <out dir> [--draft]
FLY in ../<unit>/rig/unit.py (KIT_UNITS as join.py), metres, facing -Y, claws on the floor:
  name, long     metres from snout to the end of the tail; back: metres the light body is moved back, so that its trunk is over the middle
  line           [(bone, (y, z))] of the trunk from the last tail bone to the head: tail_0N .. tail_01, pelvis, spine_01, spine_02 (the wings hang on it), neck_01 .., head; ends: (y, z) of tail tip and snout
  leg            [(bone, (x, y, z))] of the left one, from the thigh down; foot: where it ends; thigh=(low, top, near, far): below `low` all is leg, over `top` nothing; metres from the leg where it lets go
  wing           as `wing` in RIDE of ride.py (horse.py): root, spread in metres, joints, lead, in_, soft. The light wing is 1 long along +Y, front edge +Z
  crest          function (x, y, z) of points that go whole with the head; fan: x from which feathers of the tail go with tail_l and tail_r
At rest all axes are those of the world; wing bones have +Y to the tip and +Z out of the upper side: + about X raises both. Writes <unit>-joined.blend/.glb, <unit>.blend/.glb, SK_<Name>.fbx.
"""
import os, runpy, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
import horse, join_unit as ju
ramp = horse.ramp


def bones(D):
    at = dict(D['line']); order = [k for k, _ in D['line']]; i = order.index('pelvis'); B = [('root', None, Vector(), horse.LEVEL)]; V = lambda k: Vector((0, *at[k])); up = 'root'
    for k in order[i:]: B.append((k, up, V(k), horse.LEVEL)); up = k
    up = 'pelvis'
    for k in reversed(order[:i]): B.append((k, up, V(k), horse.LEVEL)); up = k
    for s, q in (('l', 1), ('r', -1)):
        if 'fan' in D: B.append((f'tail_{s}', 'tail_01', Vector((q * D['fan'], *at['tail_02'])), horse.LEVEL))
        up = 'pelvis'
        for k, (x, y, z) in D['leg']: B.append((f'{k}_{s}', up, Vector((q * x, y, z)), horse.LEVEL)); up = f'{k}_{s}'
    return B + horse.wing_bones(D['wing'])


def near(p, line):
    """Distance of each point to a line of joints, and how far along it its nearest place is."""
    q = np.array(line, float); best = np.full(len(p), 9.); at = np.zeros(len(p)); gone = 0
    for a, b in zip(q, q[1:]):
        d = b - a; long = np.linalg.norm(d); t = np.clip((p - a) @ d / (d @ d), 0, 1); far = np.linalg.norm(p - a - t[:, None] * d, axis=1); at = np.where(far < best, gone + t * long, at); best = np.minimum(best, far); gone += long
    return best, at


def along(at, line, names, share, W):
    """Weights by the place on a line of joints: bone i holds from its joint to the next."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(line, float), axis=0), axis=1))]; left = share.astype(float)
    for i, k in enumerate(names):
        if i + 1 < len(names): h = .38 * min(s[i + 1] - s[i], s[i + 2] - s[i + 1]); t = ramp(at, s[i + 1] - h, s[i + 1] + h)
        else: t = 0
        W[k] += left * (1 - t); left = left * t


def weights(co, edges, D):
    X, Y, Z = co.T; n = len(co); order = [k for k, _ in D['line']]; names = [b[0] for b in bones(D) if not b[0].startswith('wing')]; W = {k: np.zeros(n) for k in names}; legs = np.zeros(n); low, top, a, b = D['thigh']
    for s, q in (('l', 1), ('r', -1)):
        line = [p for _, p in D['leg']] + [D['foot']]; far, at = near(co * (q, 1, 1), line); amount = np.where(X * q > 0, np.where(Z < low, 1 - ramp(far, 2 * b, 2.6 * b), (1 - ramp(Z, low, top)) * (1 - ramp(far, a, b))), 0); legs += amount; along(at, line, [f'{k}_{s}' for k, _ in D['leg']], amount, W)
    i = order.index('pelvis'); tail, head = D['ends']; line = [tail, *(p for k, p in D['line'] if k != 'pelvis'), head]; hold = [*order[:i], 'pelvis', *order[i + 1:]]      # a tail bone holds from its joint back to the next one, the pelvis between both
    _, at = near(co[:, 1:], line); along(at, line, hold, 1 - legs, W)
    if 'crest' in D:
        k = D['crest'](X, Y, Z)
        for w in W.values(): w[k] = 0
        W['head'][k] = 1
    if 'fan' in D:
        out = ramp(abs(X), D['fan'], D['fan'] * 4)
        for s, q in (('l', 1), ('r', -1)): t = W['tail_02'] * out * (X * q > 0); W[f'tail_{s}'] += t; W['tail_02'] -= t
    M = np.stack([W[k] for k in names], 1); M /= np.maximum(M.sum(1, keepdims=True), 1e-6); e, f = edges.T; many = np.maximum(np.bincount(np.r_[e, f], minlength=n), 1)[:, None]; soft = ((Z > low - .10) & (Z < top + .10) & (abs(Y - D['leg'][0][1][1]) < .5))[:, None] * .5
    for _ in range(4): mean = np.zeros_like(M); np.add.at(mean, e, M[f]); np.add.at(mean, f, M[e]); M = M * (1 - soft) + mean / many * soft
    return names, M


def main():
    unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; D = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py'))['FLY']; os.makedirs(out, exist_ok=True)
    SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(src, 'body-light.glb')); body = next(x for x in bpy.data.objects if x.type == 'MESH'); m = body.matrix_world.copy(); body.parent = None; body.data.transform(m); body.matrix_world = Matrix()
    for x in list(bpy.data.objects):
        if x != body: bpy.data.objects.remove(x)
    ju.weld(body); p = ju.points(body); body.data.transform(Matrix.Translation((0, D['back'], 0)) @ Matrix.Scale(D['long'] / np.ptp(p[:, 0]), 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -p[:, 2].min())))
    co = np.array([v.co for v in body.data.vertices]); horse.paint(body, *weights(co, np.array([e.vertices[:] for e in body.data.edges]), D)); wing = horse.wing(os.path.join(src, 'wing-light.glb'), 1, D['wing']); o = ju.join([body, wing], D['name']); y = dict(D['line'])['head'][0]
    ju.one_texture(o, unit.replace('-', '_'), SIZE, SMALL, lambda c, part: 1.2 if part == 1 or c.y < y else 1.0, layout=lambda x: ju.charts(x, bend=.7)); horse.mirror(o, 1)
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-joined.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '-joined.glb'), export_format='GLB', export_tangents=True)
    B = bones(D); rig = horse.armature(B); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '.blend'), compress=True); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '.glb'), export_format='GLB', export_animations=False)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"SK_{D['name']}.fbx"), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
    c = ju.points(o); print('RIGGED', len(B), 'bones', ju.count(o), 'triangles', c.min(0).round(2), c.max(0).round(2))


main()
