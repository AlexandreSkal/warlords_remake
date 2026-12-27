"""Check the rigged Harpy against the unit standard, the shared skeleton and the accepted light set (T561; from the Daemon and the Firebat).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir with aaha.blend and SK_Harpy.fbx> <light-set.glb>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE]
import poses
from harpy import J, LIGHT, PARTS, TURN, TWIST, WINGS
src, light = sys.argv[sys.argv.index('--') + 1:][:2]; bad = []
limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; shared = json.load(open(ROOT + '/art/pipeline/skeletons/humanoid.json'))
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == shared['object'], f'{where}: one armature named {shared["object"]}')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}; own = {k: v for w in WINGS.values() for k, v in zip(w, ['spine_03'] + w)}
    check(bones == {**{b['name']: b['parent'] for b in shared['bones']}, **own} and len(bones) <= limit['bones'], f'{where}: the shared bones and parents and 8 of the wings: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'aaha.blend')); rig, o = common('blend'); me = o.data
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
check(abs(co[skin, 2].min()) < .003 and abs(co[skin, 2].max() - 1.55) < .01, f'claws on the floor, {co[skin, 2].max():.2f} m high')
a, b = co[part == 1], co[part == 2] * (-1, 1, 1); check(len(a) == len(b) and np.abs(a[np.lexsort(a.round(4).T)] - b[np.lexsort(b.round(4).T)]).max() < .001, f'right wing mirrors the left, span {co[:, 0].max() * 2:.2f} m')
ws = [{g.group: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
may = {0: {b['name'] for b in shared['bones']}, 1: {'spine_03', *WINGS['l']}, 2: {'spine_03', *WINGS['r']}}
check(all({names[g] for g in w} <= may[part[i]] for i, w in enumerate(ws)), 'body and wings only follow their own bones')
used = {names[g] for w in ws for g, v in w.items() if v > .5}; check(used >= {b.name for b in rig.data.bones} - {'root'}, f'every bone but root moves something: {sorted({b.name for b in rig.data.bones} - used)}')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}
check(size == {'aaha_color': limit['colorTexture'], 'aaha_normal': limit['otherTexture'], 'aaha_orm': limit['otherTexture']}, f'one texture set at the sizes of the standard {size}')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')

E = np.array([e.vertices[:] for e in me.edges]); length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); rest = length(co, E)
heavy = lambda *k: np.array([sum(q for g, q in w.items() if names[g].startswith(k)) for w in ws])
faces = [tuple(f.vertices) for f in me.polygons]; tri = [f for f in faces if skin[f[0]]]; limbs = heavy('hand', 'lower') > .3; head = heavy('head') > .5
trunk = [f for f in tri if not any(limbs[i] for i in f)]; bare = [f for f in tri if not any(head[i] for i in f)]          # the hair may brush the wings
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
def depth(q, p, skins):
    """How deep each point lies inside a surface in cm, 0 outside: most rays from it cross the skin an odd number of times."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], skins)
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    return np.array([tree.find_nearest(x)[3] * 100 if sum(odd(x, d) for d in WAYS) >= 3 else 0 for x in map(Vector, q)])
roots = (part > 0) & (abs(co[:, 0]) < .13); free = (part > 0) & (abs(co[:, 0]) > .22); was = depth(co[roots], co, tri) > 0; print('     root points inside the body at rest', was.sum(), 'of', roots.sum())
for name in poses.POSES:
    poses.make(rig, name); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); lift = poses.POSES[name]['lift']
    for what, k, most in (('skin', skin, .10), ('wing', ~skin, .10)):
        e = E[k[E[:, 0]]]; grow = length(p, e) - length(co, e); w = e[grow.argmax()]
        check(np.percentile(grow, 99) < .04 and grow.max() < most, f'{name}: {what} stretches at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm; most at {co[w[0]].round(2)}')
    d = depth(p[roots][was], p, tri); check(np.mean(d > 0) > .6, f'{name}: {np.mean(d > 0):.0%} of the wing root still inside the back')
    d = depth(p[free], p, bare); check(np.mean(d > 1) < .01, f'{name}: {np.mean(d > 1):.1%} of the wings inside body or arms, deepest {d.max():.1f} cm')
    d = depth(p[limbs & (abs(co[:, 0]) > .48)], p, trunk); check(np.mean(d > 1) < .02, f'{name}: {np.mean(d > 1):.1%} of forearms and hands inside the body, deepest {d.max():.1f} cm')
    check(abs(p[skin, 2].min() - lift) < .005 and p[~skin, 2].min() > -.01, f'{name}: lowest claw {p[skin, 2].min():.2f} m, wings {p[~skin, 2].min():.2f} m above the floor')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Harpy.fbx')); _, x = common('fbx')
got = np.array([x.matrix_world @ v.co for v in x.data.vertices]); check(max(np.abs(got.min(0) - co.min(0)).max(), np.abs(got.max(0) - co.max(0)).max()) < .005, 'fbx: same size and place as the blend')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=light); bpy.context.view_layer.update(); worst = 0
for i, k in enumerate(PARTS):
    x = bpy.data.objects[LIGHT[k]]; q = np.array([TURN @ x.matrix_world @ v.co for v in x.data.vertices]); mine = co[part == i]
    if i == 0: q, mine = (v[abs(v[:, 0]) < TWIST[0]] for v in (q, mine))                         # the forearms turned and the hands closed a little
    worst = max(worst, max(np.linalg.norm(mine - v, axis=1).min() for v in q))
check(worst < .001, f'every point where model/light has it, but for forearms and hands ({worst * 1000:.2f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
