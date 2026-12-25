"""Check the rigged Human Peasant against the unit standard and the shared skeleton (T303).

blender -b --python-exit-code 1 -P verify.py -- <dir with peasant.blend, SK_Peasant.fbx and grip.json>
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
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {b['name']: b['parent'] for b in shared['bones']} and len(bones) <= limit['bones'], f'{where}: the {len(bones)} shared bones and parents')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'peasant.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
rig, o = common('blend'); me = o.data; co = np.array([v.co for v in me.vertices]); num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, cloth = num('part'), num('cloth'); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
check(abs(co[:, 2].min()) < .003 and abs(co[:, 2].max() - 1.70) < .01, f'feet on the floor, {co[:, 2].max():.2f} m tall')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
check((part == 1).any() and all([names[g.group] for g in v.groups if g.weight > 0] == ['hand_r'] for v in me.vertices if part[v.index] == 1), 'hammer fixed to hand_r')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {'peasant_color': limit['colorTexture'], 'peasant_normal': limit['otherTexture'], 'peasant_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
bm = bmesh.new(); bm.from_mesh(me); rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(part[v.index] == 0 for v in e.verts)]
other = [e for e in rim if not all(.65 < v.co.z < .97 for v in e.verts)]; check(not other, f'no holes outside the hollow under the tunic ({len(rim)} open edges there, {len(other)} outside)'); bm.free()

faces = [tuple(p.vertices) for p in me.polygons]
arms = np.array([sum(g.weight for g in v.groups if names[g.group][:4] in ('hand', 'lowe', 'uppe')) for v in me.vertices]) > .3
trunk = [f for f in faces if skin[f[0]] and not any(arms[i] or cloth[i] == 1 for i in f)]
edges = np.array([e.vertices[:] for e in me.edges]); edges = edges[skin[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1); rest = length(co)
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
def inside(q, tree):
    """Share of the points more than 1.5 cm inside a surface, and the deepest in cm; crossings on the way out are counted, as for the Smith."""
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    deep = np.array([tree.find_nearest(x)[3] if sum(odd(x, d) for d in WAYS) >= 4 else 0 for x in map(Vector, q)]); return np.mean(deep > .015), deep.max() * 100
def seen_through(p):
    """Trousers in front of the tunic: share of a grid of rays from front, back and sides, above the hem, that meets them first. Only what the tunic covers at rest
    counts: a raised thigh or knee may stand in front of the hem."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces); a = p[cloth == 3]; hit = through = 0
    for way, axis in ((Vector((0, 1, 0)), 0), (Vector((0, -1, 0)), 0), (Vector((1, 0, 0)), 1), (Vector((-1, 0, 0)), 1)):
        other = 1 - axis; mid = np.median(a[:, other]); front = a[(a[:, other] - mid) * way[other] < 0]
        for t in np.linspace(a[:, axis].min() + .02, a[:, axis].max() - .02, 30):
            near = front[abs(front[:, axis] - t) < .05]
            if len(near) < 3: continue
            for z in np.linspace(near[:, 2].min() + .04, near[:, 2].max() - .02, 15):
                q = Vector((0, 0, z)); q[axis] = t; q[other] = -way[other] * 3; _, _, i, _ = tree.ray_cast(q, way)
                if i is None or not skin[faces[i][0]]: continue
                hit += 1; through += all(cloth[v] == 2 and co[v, 2] > .65 for v in faces[i])
    return through / max(hit, 1)
def along(p): e = np.array([e.vertices[:] for e in me.edges if part[e.vertices[0]] == 1]); t = np.linspace(0, 1, 8)[:, None, None]; return (p[e[:, 0]] * (1 - t) + p[e[:, 1]] * t).reshape(-1, 3)
check(seen_through(co) < .01, 'rest: the tunic covers the legs')
for name in poses.POSES:
    turns, info = poses.make(rig, grip, name, shared['bones'])
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); print('    ', name, info); tree = BVHTree.FromPolygons([Vector(x) for x in p], trunk)
    grow = length(p) - rest; check(np.percentile(grow, 99) < .05 and grow.max() < .12, f'{name}: skin stretches at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm')
    s, d = inside(along(p), tree); check(s <= .01, f'{name}: {s:.0%} of the hammer is inside the body (deepest {d:.1f} cm)')
    hem = (cloth == 1) & (abs(co[:, 0]) > .30); s, d = inside(p[hem], tree); check(s <= .08, f'{name}: {s:.0%} of the open sleeves is inside the chest (deepest {d:.1f} cm)')
    limb = arms & skin & (abs(co[:, 0]) > .46); s, d = inside(p[limb], tree); check(s <= .02, f'{name}: {s:.0%} of forearms and hands is inside the body (deepest {d:.1f} cm)')
    s = seen_through(p); check(s < .05, f'{name}: legs come through {s:.1%} of the tunic')
    check(abs(p[:, 2].min()) < .035, f'{name}: stands on the floor ({p[:, 2].min() * 100:.1f} cm)')
    check(all(abs(i['reach missing']) < .02 for i in info.values()), f'{name}: the hands reach')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Peasant.fbx'))
rig, o = common('fbx'); check(1.68 < o.dimensions.z < 1.72, f'fbx: {o.dimensions.z:.2f} m tall')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
