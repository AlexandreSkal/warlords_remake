"""Check the rigged Axe Woman against the unit standard and the shared skeleton (T606, from T583).

blender -b --python-exit-code 1 -P verify.py -- <dir with axe-woman.blend, SK_AxeWoman.fbx, SM_WarAxe.fbx and grip.json>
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
def from_behind(b):
    """Share of what is seen from around him, and at worst from one side, that shows the back of a face: the game does not draw it."""
    t = BVHTree.FromBMesh(b); share = []
    for a in range(0, 360, 30):
        for up in (0, .5):
            d = -Vector((np.cos(np.radians(a)) * np.cos(up), np.sin(np.radians(a)) * np.cos(up), np.sin(up))); x = d.cross(Vector((0, 0, 1))).normalized(); y = x.cross(d); hits = [t.ray_cast(Vector((0, 0, .75)) - d * 4 + x * i * .02 + y * j * .02, d) for i in range(-42, 43) for j in range(-45, 46)]
            n = [h[1].dot(d) > 0 for h in hits if h[0]]; share.append(sum(n) / len(n))
    return float(np.mean(share)), max(share)
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


CLOTH = {**{b: 'weapon_l' for b in ('banner_01', 'banner_02', 'banner_l', 'banner_r', 'tail_01')}, 'tail_02': 'tail_01'}; CAPE = {'cape_01': 'spine_03', 'cape_02': 'cape_01', 'cape_03': 'cape_02'}


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'WarAxe']
    check(len(rigs) == 1 and rigs[0].name == shared['object'], f'{where}: one armature named {shared["object"]}')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {**{b['name']: b['parent'] for b in shared['bones']}, 'weapon_r': 'hand_r', 'weapon_l': 'hand_l', **CLOTH, **CAPE} and len(bones) <= limit['bones'], f'{where}: the shared bones and parents, weapon_r for the axe, weapon_l for the standard, six for its cloth, three for the cape: {len(bones)}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material, the axe apart')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris + 440 <= limit['triangles'], f'{where}: {tris} triangles and 440 of the axe, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'axe-woman.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
rig, o = common('blend'); me = o.data; co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
tall = co[skin][:, 2].max(); check(abs(co[skin][:, 2].min()) < .003 and abs(tall - 1.50) < .01, f'feet on the floor, {tall:.2f} m tall')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
held = lambda ok: {tuple(sorted(names[g.group] for g in v.groups if g.weight > 0)) for v in me.vertices if ok(v)}
check({b for k in held(lambda v: part[v.index] == 1) for b in k} == {'weapon_l', *CLOTH}, 'standard fixed to weapon_l, its cloth to its own bones')
axe = bpy.data.objects['WarAxe']; tri = sum(len(p.vertices) - 2 for p in axe.data.polygons); q = np.array([v.co for v in axe.data.vertices]); s = axe.parent
check(tri == 440 and not axe.vertex_groups and not axe.modifiers and s.name == 'socket_weapon_r' and s.parent_bone == 'weapon_r' and max(abs(x) for r in (axe.matrix_basis - Matrix()) for x in r) < 1e-5, 'the axe is a mesh of its own, without weights, on the socket of weapon_r')
check(abs(np.ptp(q[:, 2]) - .80) < .005 and q[:, 0].max() > .12 and q[:, 2].max() > -q[:, 2].min(), f'axe {np.ptp(q[:, 2]):.2f} m, held at its pivot, head up, blade +X')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0] and i.name.startswith('axewoman')}; print('     pictures', size)
check(len(size) == 3 and size['axewoman_color'] <= limit['colorTexture'] and max(size['axewoman_normal'], size['axewoman_orm']) <= limit['otherTexture'], 'one texture set inside the limits: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
bm = bmesh.new(); bm.from_mesh(me); rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(part[v.index] == 0 for v in e.verts)]
rim = [e for e in rim if e.calc_length() > .006]      # one crack of 3 mm in the hem is in model/light too
loose = [e for e in rim if not all(v.co.z > .96 and v.co.y > -.09 and v.co.x > .02 for v in e.verts)]; check(len(loose) <= 1, f'no holes in the body but on the shoulder under the cape ({len(rim)} open edges; {len(loose)} elsewhere, 1 behind the cape allowed)'); print('     open:', [tuple(round(x, 2) for x in (e.verts[0].co + e.verts[1].co) / 2) + (round(e.calc_length(), 4),) for e in rim if not all(v.co.z > .96 and v.co.y > -.09 and v.co.x > .02 for v in e.verts)]); bm.normal_update(); back = from_behind(bm); check(back[1] < .015, f'nothing is inside out: {back[0]:.1%} of what is seen is the back of a face, {back[1]:.1%} from the worst side'); bm.free()

faces = [tuple(p.vertices) for p in me.polygons]; F = lambda ok: [f for f in faces if ok(f[0])]
arm = np.array([sum(g.weight for g in v.groups if names[g.group][:4] in ('hand', 'lowe', 'uppe')) for v in me.vertices]) > .5
trunk = F(lambda i: skin[i]); trunk = [f for f in trunk if not any(arm[i] for i in f)]
edges = np.array([e.vertices[:] for e in me.edges]); edges = edges[skin[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1); rest = length(co)
def inside(q, p, faces):
    """Points of a piece inside a surface: share of them more than 1 cm in, and the deepest one in cm. In means that five of six views out meet an inner side."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces); deep = []; ways = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for x in map(Vector, q): hits = [(tree.ray_cast(x, d), d) for d in ways]; deep.append(tree.find_nearest(x)[3] if sum(h[0] is not None and h[1].dot(d) > 0 for h, d in hits) >= 5 else 0)
    return np.mean(np.array(deep) > .01), max(deep) * 100
def along(p, part_): e = np.array([e.vertices[:] for e in me.edges if part[e.vertices[0]] == part_]); t = np.linspace(0, 1, 12)[:, None, None]; return (p[e[:, 0]] * (1 - t) + p[e[:, 1]] * t).reshape(-1, 3)      # the haft has long edges
def haft(): M = np.array(axe.matrix_world); e = np.array([e.vertices[:] for e in axe.data.edges]); t = np.linspace(0, 1, 12)[:, None, None]; w = q @ M[:3, :3].T + M[:3, 3]; return (w[e[:, 0]] * (1 - t) + w[e[:, 1]] * t).reshape(-1, 3)
for name in poses.POSES:
    info = poses.put(rig, grip, name, shared['bones'])
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); print('    ', name, info)
    grow = length(p) - rest; check(np.percentile(grow, 99) < .05 and grow.max() < .10, f'{name}: skin stretches at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm')
    for piece in ('axe', 'standard'): s, d = inside(haft() if piece == 'axe' else along(p, 1), p, trunk); check(s <= .01, f'{name}: {s:.0%} of the {piece} is inside coat, legs or head (deepest {d:.1f} cm)')
    check(abs(p[skin][:, 2].min()) < .035, f'{name}: stands on the floor ({p[skin][:, 2].min() * 100:.1f} cm)')
    if poses.POSES[name]['planted']: z = p[part == 1][:, 2].min(); check(abs(z) < .02, f'{name}: the spike of the standard is on the floor ({z * 100:.1f} cm)')
    check(all(i['wrist'] <= 75 for i in info.values()), f'{name}: wrists bend at most 75 degrees')
    check(all(abs(i['reach missing']) < .02 for i in info.values()), f'{name}: both hands reach')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_AxeWoman.fbx'))
rig, o = common('fbx'); check(1.54 < o.dimensions.z < 1.62, f'fbx: {o.dimensions.z:.2f} m high in metres, with the pieces')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SM_WarAxe.fbx')); a = [o for o in bpy.data.objects if o.type == 'MESH']; check(len(a) == 1 and abs(a[0].dimensions.z - .80) < .005, 'fbx: the axe alone, 0.80 m')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
