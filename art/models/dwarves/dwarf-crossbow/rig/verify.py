"""Check the rigged Dwarf Crossbow against the unit standard and the shared skeleton (T207).

blender -b --python-exit-code 1 -P verify.py -- <dir with dwarf-crossbow.blend, SK_DwarfCrossbow.fbx and grip.json>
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


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-crossbow.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
rig, o = common('blend'); me = o.data; co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
check(abs(co[:, 2].min()) < .003 and 1.42 < co[part == 1][:, 2].max() < 1.52, f'feet on the floor, {co[part == 1][:, 2].max():.2f} m tall with the hat')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
for k, b, t in ((1, 'head', 'hat'), (2, 'spine_03', 'quiver'), (3, 'hand_r', 'crossbow')):
    check(all([names[g.group] for g in v.groups if g.weight > 0] == [b] for v in me.vertices if part[v.index] == k), f'{t} fixed to {b}')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(len(size) == 3 and size['crossbow_color'] <= limit['colorTexture'] and max(size['crossbow_normal'], size['crossbow_orm']) <= limit['otherTexture'], 'one texture set inside the limits: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
bm = bmesh.new(); bm.from_mesh(me); rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(part[v.index] == 0 for v in e.verts)]
check(all(min(v.co.z for v in e.verts) > 1.23 for e in rim), f'no holes in the body below the hat ({len(rim)} open edges under it)'); bm.free()

faces = [tuple(p.vertices) for p in me.polygons]; F = lambda ok: [f for f in faces if ok(f[0])]
arm = np.array([sum(g.weight for g in v.groups if names[g.group][:4] in ('hand', 'lowe', 'uppe')) for v in me.vertices]) > .5
trunk = F(lambda i: skin[i]); trunk = [f for f in trunk if not any(arm[i] for i in f)]
edges = np.array([e.vertices[:] for e in me.edges]); edges = edges[skin[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1); rest = length(co)
def inside(p, who, faces):
    """Deepest points of a piece inside a surface: share of the points more than 1 cm in, depth in cm."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces); deep = []
    for i in who:
        h, nr, _, d = tree.find_nearest(Vector(p[i])); deep.append(d if (Vector(p[i]) - h).dot(nr) < 0 else 0)
    return np.mean(np.array(deep) > .01), max(deep) * 100
hat, quiver, bow = (np.flatnonzero(part == k) for k in (1, 2, 3)); hatF, quiF, bowF = (F(lambda i, k=k: part[i] == k) for k in (1, 2, 3))
def meets(p, a, b): v = [Vector(x) for x in p]; return len(BVHTree.FromPolygons(v, a).overlap(BVHTree.FromPolygons(v, b)))
print('     hat and quiver at rest', meets(co, hatF, quiF), 'crossing faces')
for name in poses.POSES:
    turns, info = poses.make(rig, grip, name, shared['bones']); poses.apply(rig, turns, shared['bones'])
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); print('    ', name, info)
    grow = length(p) - rest; check(np.percentile(grow, 99) < .05 and grow.max() < .10, f'{name}: skin stretches at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm')
    s, d = inside(p, bow, trunk); check(s <= .06, f'{name}: {s:.0%} of the crossbow is inside coat, legs or head (deepest {d:.1f} cm)')
    n = meets(p, hatF, quiF); check(n <= 6, f'{name}: hat and quiver cross in {n} faces')
    check(abs(p[:, 2].min()) < .035, f'{name}: stands on the floor ({p[:, 2].min() * 100:.1f} cm)')
    check(all(abs(i['reach missing']) < .02 for i in info.values()), f'{name}: both hands reach')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_DwarfCrossbow.fbx'))
rig, o = common('fbx'); check(1.42 < o.dimensions.z < 1.52, f'fbx: {o.dimensions.z:.2f} m tall')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
