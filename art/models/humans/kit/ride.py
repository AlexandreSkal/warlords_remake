"""Put a rider of the Humans on his horse: one mesh, one texture set, one skeleton (T607).

blender -b --factory-startup --python-exit-code 1 -P ride.py -- <unit> <dir of the rider on foot: join.py --foot, rig.py> <horse body-light.glb> <out dir> [--draft]
Measures: RIDE in ../<unit>/rig/unit.py. seat: how far back and up he goes; knee, shin: where thigh and shin point (out, ahead, up); cape: a long cloak laid over the
croup. The horse has the bones of horse.py; the rider hangs on `spine_01` with his own: r_pelvis, r_leg of each side (thigh to foot, bent as he
sits: he can leave the saddle, T649), r_spine, r_chest, r_head, r_upperarm, r_lowerarm, r_hand of each side, weapon_r and r_cape for a long cloak. 35 bones are the limit: the
tail of the horse ends in tail_02, and `drop` names bones of the rider whose skin goes with the bone above. `wing`, `without`: a winged horse, and more bones done without (horse.py, T651).
`tall`: metres to the ears, 2 for a horse; `level`: degrees it is turned to stand on all four; `face`: way the head looks (ahead, up as y, z); `jaw`: dict(at=joint, is_=which skin) gives a beast of prey a lower jaw; `elbow` True: its forelegs bend back at the elbow; `skin`: the light animal without its tack, a file
beside the horse: the tack takes the weights of the skin under it (T677); `tall` then counts the ears of the skin, not a crest on its mask. `tack`: {number: bone} for pieces that go
whole with one bone, by the number each point has in the attribute `_TACK` of the light animal; `hang`: below this height cloth and mail move as the skin above, not as the legs beside them (T703).
`tail` 3: a long tail keeps its third bone; `thick`: metres from the axis of a leg to its skin, .125 for a horse; `paw`: way (y, z) a flat foot leaves its last joint; `weapon_r` in `without`: bare hands, the weapon is `worn` (T703).
Other races: KIT_UNITS, as join.py. The attribute `part` marks 0 rider, 1 horse; `piece` 1 sword, 2 shield. Writes <unit>-joined.blend/.glb, <unit>.blend/.glb, SK_<Name>.fbx.
"""
import json, os, runpy, shutil, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
import horse, join_unit as ju

unit, src, mount, out = sys.argv[sys.argv.index('--') + 1:][:4]; M_ = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py')); U, D = M_['U'], M_['RIDE']; J = D['J']; os.makedirs(out, exist_ok=True)
SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '.blend')); rig0, o = bpy.data.objects['Armature'], bpy.data.objects[U['name']]
H = {b.name: b.head_local.copy() for b in rig0.data.bones}; AX = {b.name: b.matrix_local.to_3x3() for b in rig0.data.bones}; S = Vector((0, *D['seat'])); me = o.data; n = len(me.vertices)
names = {g.index: g.name for g in o.vertex_groups}; W = {k: np.zeros(n) for k in names.values()}
for v in me.vertices:
    for g in v.groups: W[names[g.group]][v.index] = g.weight
co = np.array([v.co for v in me.vertices]); piece = np.array([d.value for d in me.attributes['part'].data])

# --- he sits: thighs over the saddle, feet in the stirrups ----------------------------------------------------------------
X = {k: Matrix() for k in W}
for s, q in (('_l', 1), ('_r', -1)):
    at = H['thigh' + s]; last = Matrix()
    for a, b, d in (('thigh', 'calf', D['knee']), ('calf', 'foot', D['shin'])):
        r = (H[b + s] - H[a + s]).rotation_difference(Vector((q * d[0], -d[1], d[2]))).to_matrix().to_4x4(); X[a + s] = Matrix.Translation(at) @ r @ Matrix.Translation(-H[a + s]); at = X[a + s] @ H[b + s]
    f = Matrix.Rotation(-q * .08, 4, 'Z') @ Matrix.Rotation(-.12, 4, 'X')
    for b in ('foot', 'ball'): X[b + s] = Matrix.Translation(at) @ f @ Matrix.Translation(-H['foot' + s])
total = sum(W.values()); h4 = np.c_[co, np.ones(n)]; new = sum((W[k] / total)[:, None] * (h4 @ np.array(X[k]).T)[:, :3] for k in W) + np.array(S)
cape = D.get('cape'); hang = cape['is_'](*co.T) & (piece == 0) & (co[:, 2] < cape['top']) if cape else np.zeros(n, bool)

old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=mount); fresh = [x for x in bpy.data.objects if x not in old]; m = next(x for x in fresh if x.type == 'MESH'); t = m.matrix_world.copy(); m.parent = None; m.data.transform(t); m.matrix_world = Matrix(); m.name = 'horse'
for x in fresh:
    if x != m: bpy.data.objects.remove(x)
ju.weld(m); p = ju.points(m); bare = m
if D.get('skin'):                                                                # what it wears, and the hole under it, move as the skin of the bare animal (T677)
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(mount), D['skin'])); fresh = [x for x in bpy.data.objects if x not in old]; bare = next(x for x in fresh if x.type == 'MESH'); t = bare.matrix_world.copy(); bare.parent = None; bare.data.transform(t); bare.matrix_world = Matrix(); ju.weld(bare)
    for x in fresh:
        if x != bare: bpy.data.objects.remove(x)
p = ju.points(bare) if 'tack' in D else p; t = ju.rot(D.get('level', 0), 'X') @ Matrix.Scale(D.get('tall', 2) / np.ptp(p[:, 2]), 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -p[:, 2].min())); t = Matrix.Translation((0, 0, -min((t @ v.co).z for v in m.data.vertices))) @ t
for x in {m, bare}: x.data.transform(t)
worn, m = m, bare; hc = np.array([v.co for v in m.data.vertices])
names_, HM = horse.weights(hc, np.array([e.vertices[:] for e in m.data.edges]), J, D.get('cloth'), look=D.get('face', (-.8, .35)), low=D.get('elbow'), brush=D.get('brush', .15), thick=D.get('thick', .125), paw=D.get('paw'))
if D.get('tail') != 3: i, j = names_.index('tail_02'), names_.index('tail_03'); HM[:, i] += HM[:, j]; HM = np.delete(HM, j, 1); names_ = [k for k in names_ if k != 'tail_03']
if D.get('jaw'): w = D['jaw']['is_'](*hc.T).astype(float); HM = np.c_[HM * (1 - w[:, None]), w]; names_.append('jaw')      # a wolf bites (T677)
if worn != m:
    F = [tuple(f.vertices) for f in m.data.polygons]; skin = BVHTree.FromPolygons([Vector(c) for c in hc], F); new_ = []
    tack = np.array([round(d.value) for d in worn.data.attributes['_TACK'].data]) if 'tack' in D else np.zeros(len(worn.data.vertices), int); low_ = D.get('hang', 0)
    for v in worn.data.vertices:
        if tack[v.index] in D.get('tack', {}): new_.append(np.array([k == D['tack'][tack[v.index]] for k in names_], float)); continue
        q = v.co.copy()
        if tack[v.index] and q.z < low_: q.z = low_ - (low_ - q.z) * .2; q.x *= .85
        at, _, f, _ = skin.find_nearest(q); w = np.array(poly_3d_calc([Vector(hc[i]) for i in F[f]], at)); new_.append(w @ HM[list(F[f])] / w.sum())
    bpy.data.objects.remove(m); m = worn; HM = np.array(new_); hc = np.array([v.co for v in m.data.vertices])
horse.paint(m, names_, HM)
more = [horse.wing(os.path.join(os.path.dirname(mount), 'wing-light.glb'), D.get('tall', 2) / np.ptp(p[:, 2]), D['wing'])] if D.get('wing') else []      # a winged horse (T651)

# --- the weights of the rider: neck and collar bones go with the chest or the head -----------------
TO = {'pelvis': 'r_pelvis', 'spine_01': 'r_spine', 'spine_02': 'r_spine', 'spine_03': 'r_chest', 'neck_01': 'r_head', 'head': 'r_head', 'weapon_r': 'weapon_r', 'weapon_l': 'r_lowerarm_l'}
for s in ('_l', '_r'): TO.update({'clavicle' + s: 'r_chest', **{b + s: 'r_leg' + s for b in ('thigh', 'calf', 'foot', 'ball')}, **{b + s: 'r_' + b + s for b in ('upperarm', 'lowerarm', 'hand')}})
for k in D.get('drop', ()): TO = {a: k.replace('hand', 'lowerarm') if b == k else b for a, b in TO.items()}
R = {}
for k, w in W.items():
    if w.any(): R[TO[k]] = R.get(TO[k], 0) + w / total
if cape:                                                                         # the cloak leaves his back and lies on the croup
    tree = BVHTree.FromPolygons([Vector(c) for c in hc], [tuple(f.vertices) for f in m.data.polygons]); path = np.array(cape['path']); L = np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]; low = co[hang, 2].min(); mid = co[hang, 1].mean()
    def over(x, y): h = tree.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))[0]; return h.z if h else 1.0
    for i in np.flatnonzero(hang):
        s = (cape['top'] - co[i, 2]) / (cape['top'] - low) * cape['length']; fold = co[i, 1] - mid; back = path[-1, 0] + max(0, s - L[-1]) * .97; y, z = (np.interp(s, L, path[:, 0]), np.interp(s, L, path[:, 1])) if s < L[-1] else (back, 0)
        near = horse.ramp(s, 0, .30); x = co[i, 0] * (1 - .22 * near); lie = max(over(x * .9 + a, y + b) for a in (-.05, 0, .05) for b in (-.05, 0, .05)) + .030 + .30 * max(fold + .06, 0); z = max(z, lie) if s < L[-1] else lie; there = np.array([x, y + fold * .6 * (1 - near), z]); start = co[i] + np.array(S); g = horse.ramp(s, 0, .10); new[i] = start * (1 - g) + there * g
        w = horse.ramp(s, .05, .42); j = {k: float(R[k][i]) for k in R}
        for k in R: R[k][i] = j[k] * (1 - w)
        R.setdefault('r_cape', np.zeros(n))[i] += w
for v, c in zip(me.vertices, new): v.co = c
o.modifiers.clear(); o.parent = None; horse.paint(o, list(R), np.stack(list(R.values()), 1)); bpy.data.objects.remove(rig0)
for a in ('cloth',): me.attributes.remove(me.attributes[a]) if a in me.attributes else None
me.attributes['part'].name = 'piece'; o = ju.join([o, m] + more, D['name']); print('TRIANGLES', ju.count(o))
f, w_ = U['face']; ju.one_texture(o, unit.replace('-', '_'), SIZE, SMALL, lambda c, part: 1.6 if part == 0 and f + S.z < c.z < f + S.z + .22 and abs(c.x) < w_ and c.y < S.y else 1.25 if part == 0 else 1.2 if c.y < -.85 and c.z > 1.4 else 1.0, layout=lambda x: ju.charts(x, bend=.6))
if more: horse.mirror(o, 2)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-joined.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '-joined.glb'), export_format='GLB', export_tangents=True)

g = json.load(open(os.path.join(src, 'grip.json'))); staff = g['staff']; up, front = Vector(staff['up']), Vector(staff['front']); B = [b for b in horse.bones(J) if b[0] != 'tail_03' or D.get('tail') == 3] + ([('jaw', 'head', Vector(D['jaw']['at']), horse.LEVEL)] if D.get('jaw') else [])
def add(name, parent, of): B.append((name, parent, H[of] + S, AX[of]))
add('r_pelvis', 'spine_01', 'pelvis'); add('r_spine', 'r_pelvis', 'spine_01'); add('r_chest', 'r_spine', 'spine_03'); add('r_head', 'r_chest', 'neck_01')
for s in ('_l', '_r'): add('r_leg' + s, 'r_pelvis', 'thigh' + s); add('r_upperarm' + s, 'r_chest', 'upperarm' + s); add('r_lowerarm' + s, 'r_upperarm' + s, 'lowerarm' + s); 'r_hand' + s in D.get('drop', ()) or add('r_hand' + s, 'r_lowerarm' + s, 'hand' + s)
if cape: B.append(('r_cape', 'r_chest', Vector((0, *cape['path'][0])), horse.LEVEL))
B.append(('weapon_r', 'r_hand_r', Vector(staff['at']) + S, Matrix((up.cross(front), up, front)).transposed()))      # +Y to its point, +Z to where the fingers look
B = horse.drop(o, B + (horse.wing_bones(D['wing']) if more else []), D.get('without', ()))                                          # `without`: more bones this unit does without (T651)
used = {v.name for v in o.vertex_groups}; assert used <= {b[0] for b in B}, used - {b[0] for b in B}
rig = horse.armature(B); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
g['drop'] = {k: list(H[k[2:]] + S) for k in D.get('drop', ())}; g['drop'].update({k: list(H[dict(r_leg_l='thigh_l', r_leg_r='thigh_r', r_spine='spine_01', r_head='neck_01').get(k, k[2:])] + S) for k in D.get('without', ()) if k.startswith('r_')}); 'weapon_r' in D.get('without', ()) and g['drop'].update(weapon_r=list(Vector(staff['at']) + S))
for k in ('at',):
    for q in ('staff', 'l', 'r', 'second'):
        if q in g: g[q][k] = list(Vector(g[q][k]) + S) if k in g[q] else None
json.dump(g, open(os.path.join(out, 'grip.json'), 'w'), indent=1); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"SK_{D['name']}.fbx"), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
c = ju.points(o); print('RIDDEN', len(B), 'bones', ju.count(o), 'triangles', c.min(0).round(2), c.max(0).round(2))
