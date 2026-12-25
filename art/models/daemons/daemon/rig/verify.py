"""Check the rigged Daemon against the unit standard and the shared skeleton (T309).

blender -b --python-exit-code 1 -P verify.py -- <dir with daemon.blend, SK_Daemon.fbx and grip.json>
"""
import json, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE, os.path.join(ROOT, 'art/pipeline/tools')]
import poses
src = sys.argv[sys.argv.index('--') + 1]
limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; shared = json.load(open(ROOT + '/art/pipeline/skeletons/humanoid.json')); bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == shared['object'], f'{where}: one armature named {shared["object"]}')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}; own = {}
    for first, chain in (('spine_03', poses.WINGS['l']), ('spine_03', poses.WINGS['r']), ('hand_r', poses.LASH)): own.update(zip(chain, [first] + chain))
    check(bones == {**{b['name']: b['parent'] for b in shared['bones']}, **own} and len(bones) <= limit['bones'], f'{where}: the shared bones and parents, 6 of the wings and 6 of the lash: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'daemon.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
rig, o = common('blend'); me = o.data; co = np.array([v.co for v in me.vertices]); num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, cloth = num('part'), num('cloth'); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
check(abs(co[skin, 2].min()) < .003 and abs(co[skin, 2].max() - 2.60) < .01, f'feet on the floor, {co[skin, 2].max():.2f} m to the skull')
a, b = co[part == 1], co[part == 3] * (-1, 1, 1); check(len(a) == len(b) and np.abs(a[np.lexsort(a.round(4).T)] - b[np.lexsort(b.round(4).T)]).max() < .001, f'right wing mirrors the left, span {co[:, 0].max() * 2:.2f} m, {a[:, 0].min() * 2 * 100:.0f} cm between the roots')
ws = [{g.group: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
may = {0: {b['name'] for b in shared['bones']}, 1: {'spine_03', *poses.WINGS['l']}, 2: {'hand_r', *poses.LASH}, 3: {'spine_03', *poses.WINGS['r']}}
check(all({names[g] for g in w} <= may[part[i]] for i, w in enumerate(ws)), 'body, wings and whip only follow their own bones')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {'daemon_color': limit['colorTexture'], 'daemon_normal': limit['otherTexture'], 'daemon_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
held = np.array(grip['r']['at']); bm = bmesh.new(); bm.from_mesh(me); rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(part[v.index] == 0 for v in e.verts)]
other = [e for e in rim if np.linalg.norm(np.array(e.verts[0].co) - held) > .20]; check(not other, f'body closed but for the palm behind the handle ({len(rim)} open edges there, {len(other)} outside)'); bm.free()

# a smeared texture shows as triangles that stretch the picture far more in one direction than their neighbours do
stretch = []
for t in me.polygons:
    if part[t.vertices[0]] == 2: continue
    P = [np.array(me.vertices[i].co) for i in t.vertices]; U = [np.array(me.uv_layers[0].data[l].uv) for l in t.loop_indices]; e1, e2 = P[1] - P[0], P[2] - P[0]; ax = e1 / max(np.linalg.norm(e1), 1e-9); ay = np.cross(np.cross(e1, e2), ax); ay = ay / max(np.linalg.norm(ay), 1e-9)
    A = np.array([[e1 @ ax, e2 @ ax], [e1 @ ay, e2 @ ay]])
    if abs(np.linalg.det(A)) > 1e-7: k = np.linalg.svd(np.stack([U[1] - U[0], U[2] - U[0]], 1) @ np.linalg.inv(A))[1]; stretch.append((k[1], t.area))
k, area = np.array(stretch).T; s = area[k < np.median(k) * .25].sum() / area.sum(); check(s < .02, f'{s:.1%} of body and wings has a stretched texture')
faces = [tuple(p.vertices) for p in me.polygons]
arms = np.array([sum(w for g, w in ws[i].items() if names[g][:4] in ('hand', 'lowe', 'uppe')) for i in range(len(ws))]) > .3; tri = [f for f in faces if skin[f[0]]]
trunk = [f for f in tri if not any(arms[i] for i in f)]; wings = [f for f in faces if part[f[0]] in (1, 3)]
E = np.array([e.vertices[:] for e in me.edges]); length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1)
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
def inside(q, tree):
    """Share of the points more than 2 cm inside a surface, and the deepest in cm; crossings on the way out are counted, as for the Smith."""
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    deep = np.array([tree.find_nearest(x)[3] if sum(odd(x, d) for d in WAYS) >= 4 else 0 for x in map(Vector, q)]); return np.mean(deep > .02), deep.max() * 100
def along(p, k, keep=None):
    e = E[(part[E[:, 0]] == k) & (True if keep is None else keep[E].all(1))]; t = np.linspace(0, 1, 6)[:, None, None]; return (p[e[:, 0]] * (1 - t) + p[e[:, 1]] * t).reshape(-1, 3)
for name in poses.POSES:
    turns, info = poses.make(rig, grip, name, poses.all_bones(rig)); lift = poses.POSES[name].get('lift', 0)
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); print('    ', name, info); tree = BVHTree.FromPolygons([Vector(x) for x in p], trunk)
    for what, k, most in (('skin', (0,), .20), ('wing', (1, 3), .20)):
        e = E[np.isin(part[E[:, 0]], k)]; grow = length(p, e) - length(co, e); w = e[grow.argmax()]
        check(np.percentile(grow, 99) < .075 and grow.max() < most, f'{name}: {what} stretches at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm; most at {co[w[0]].round(2)}')
    s, d = inside(along(p, 2), tree); check(s <= .01, f'{name}: {s:.0%} of the whip is inside the body (deepest {d:.1f} cm)')
    out = abs(co[:, 0]) > .35
    for k in (1, 3): s, d = inside(along(p, k, out), BVHTree.FromPolygons([Vector(x) for x in p], tri)); check(s <= .003, f'{name}: {s:.1%} of the {"left" if k == 1 else "right"} wing, without its root, is inside the body (deepest {d:.1f} cm)')
    limb = arms & skin & (abs(co[:, 0]) > .85); s, d = inside(p[limb], tree); check(s <= .02, f'{name}: {s:.0%} of forearms and hands is inside the body (deepest {d:.1f} cm)')
    low = p[skin, 2].min(); check(abs(low) < .035 if not lift else low > .5, f'{name}: lowest point of the body {low * 100:.0f} cm above the floor'); kept = ~skin if lift else np.isin(part, (1, 3)); check(p[kept, 2].min() > -.01, f'{name}: wings{" and whip" if lift else ""} {p[kept, 2].min() * 100:.0f} cm above it')      # standing is only a test, and the lash of T332 is longer than he is high
    check(all(abs(i['reach missing']) < .02 for i in info.values()), f'{name}: the hand reaches')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Daemon.fbx'))
rig, o = common('fbx'); check(3.87 < o.dimensions.z < 3.91, f'fbx: {o.dimensions.z:.2f} m to the wing claws')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
