"""Check the rigged Firebat against the unit standard, its own skeleton and the accepted light set (T527; from the Dragon, T506).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir with aafb.blend and SK_Firebat.fbx> <light-set.glb> [<unit> <FBX name>]
The last two are for a bat made from this one, as `giant-bat GiantBat` (T671): its slimmer body does not reach the floor at rest.
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE]
import poses
from firebat import BONES, FLOOR, LIGHT, PARTS, SPAN, TURN
src, light, *own = sys.argv[sys.argv.index('--') + 1:]; UNIT, NAME = own or ('aafb', 'Firebat'); limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {n: p for n, p, *_ in BONES} and len(bones) <= limit['bones'], f'{where}: the bones of firebat.py, root on top: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return meshes[0], rigs[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, UNIT + '.blend')); o, rig = common('blend'); me = o.data
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
for name, _, at, axes in BONES:
    m = rig.data.bones[name].matrix_local
    if max(abs(x) for r in (m.to_3x3() - axes) for x in r) > .001 or (m.translation - at).length > .001: check(False, f'{name}: place and axes as in firebat.py')
check((abs(co[of('body'), 2].min()) < .003 or own and 0 < co[of('body'), 2].min() < .06) and abs(np.ptp(co[:, 0]) - SPAN) < .01, f'belly {co[of("body"), 2].min() * 100:.1f} cm over the floor, span {np.ptp(co[:, 0]):.2f} m, {np.ptp(co[:, 1]):.2f} m long')
ws = [{g.group: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
trunk = {n for n, *_ in BONES if not n.startswith('wing')}; core = {'pelvis', 'spine_01', 'neck_01'}
may = {'body': trunk, **{f'wing_{s}': core | {f'wing_{s}_0{i}' for i in range(1, 6)} for s in 'lr'}}
check(all({names[g] for g in w} <= may[PARTS[part[i]]] for i, w in enumerate(ws)), 'body and wings only follow their own bones')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {UNIT + '_color': limit['colorTexture'], UNIT + '_normal': limit['otherTexture'], UNIT + '_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')

E = np.array([e.vertices[:] for e in me.edges]); length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); rest = length(co, E); faces = [tuple(f.vertices) for f in me.polygons if part[f.vertices[0]] == 0]; outer = [tuple(f.vertices) for f in me.polygons if part[f.vertices[0]] and min(abs(co[v][0]) for v in f.vertices) > .24]
roots = {k: of(w) & (abs(co[:, 0]) < .165) for k, w in (('left wing', 'wing_l'), ('right wing', 'wing_r'))}
touch = lambda p: len(BVHTree.FromPolygons([Vector(x) for x in p], faces).overlap(BVHTree.FromPolygons([Vector(x) for x in p], outer)))      # wing outside its root against the body
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
def outside(p):
    """How far each root point stands out of the body in cm, 0 inside: most rays that leave an inner point cross the skin an odd number of times."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces)
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    return {k: np.array([0 if sum(odd(x, d) for d in WAYS) >= 3 else tree.find_nearest(x)[3] * 100 for x in map(Vector, p[who])]) for k, who in roots.items()}
was = outside(co); print('     root points inside the body at rest', {k: f'{(v == 0).sum()} of {len(v)}' for k, v in was.items()}, 'wing through the body', touch(co))
jaw = np.array([d.value for d in me.attributes['jaw'].data]) == 1; hold = np.array([sum(q for g, q in w.items() if names[g] == 'jaw') for w in ws]); check(jaw.sum() > 12 and not hold[~jaw].any() and hold[jaw].max() > .99, f'the jaw turns {jaw.sum()} points of the lower jaw and nothing else')
for name, pose in poses.POSES.items():
    poses.make(rig, name); bpy.context.view_layer.update(); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices])
    grow = length(p, E) - rest; e = E[grow.argmax()]
    check(np.percentile(grow, 99) < .03 and grow.max() < .08, f'{name}: edges grow at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm; most in {PARTS[part[e[0]]]} at {co[e[0]].round(2)}')
    now = outside(p); out = {k: round(float(now[k][was[k] == 0].max()), 1) for k in now}; check(max(out.values()) < 1.5, f'{name}: wings stay rooted in the body, farthest out {out} cm')
    hit = touch(p); check(hit == 0, f'{name}: no wing through body ({hit})')
    low = {k: p[of(k), 2].min() * 100 for k in PARTS}
    if name == 'fallen': check(-3 < min(low.values()) and low["body"] < (6 if own else 3), f'{name}: lies on the floor {({k: round(float(v), 1) for k, v in low.items()})} cm')
    else: check(min(low.values()) > 50, f'{name}: in the air, lowest point {min(low.values()):.0f} cm')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, f'SK_{NAME}.fbx')); o, _ = common('fbx')
got = np.array([o.matrix_world @ v.co for v in o.data.vertices]); check(max(np.abs(got.min(0) - co.min(0)).max(), np.abs(got.max(0) - co.max(0)).max()) < .005, 'fbx: same size and place as the blend')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=light); bpy.context.view_layer.update(); worst, drop, moved = 0, None, 0
for k, mesh in LIGHT.items():
    x = bpy.data.objects[mesh]; q = np.array([TURN @ x.matrix_world @ v.co for v in x.data.vertices]); drop = (FLOOR[2] if own else -q[:, 2].min()) if drop is None else drop; q[:, 2] += drop; mine = co[of(k)]
    worst = max(worst, np.abs(q.min(0) - mine.min(0)).max(), np.abs(q.max(0) - mine.max(0)).max())
    if k != 'body':                                                                            # only the skin beside the body was moved, by `reach` in join.py
        far = mine[abs(mine[:, 0]) > .42]; moved = max(moved, max(np.linalg.norm(q - v, axis=1).min() for v in far))
check(moved < .001, f'wings beyond the inner skin as in model/light ({moved * 1000:.2f} mm)')
check(worst < .001, f'every part where model/light has it ({worst * 1000:.2f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
