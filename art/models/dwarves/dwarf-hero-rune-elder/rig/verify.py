"""Check the rigged Rune Elder against the unit standard and the shared skeleton (T604, from the Dwarf Hero, T583).

blender -b --python-exit-code 1 -P verify.py -- <dir with rune-elder.blend, SK_RuneElder.fbx, SM_RuneRod.fbx and grip.json>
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


CLOTH = {**{b: 'weapon_l' for b in ('banner_01', 'banner_02', 'banner_l', 'banner_r', 'tail_01')}, 'tail_02': 'tail_01', 'robe_f': 'pelvis', 'robe_b': 'pelvis'}      # banner.py, T588


def common(where, loose=0):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name != 'RuneElder')
    check(len(rigs) == 1 and rigs[0].name == shared['object'], f'{where}: one armature named {shared["object"]}')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {**{b['name']: b['parent'] for b in shared['bones']}, 'weapon_r': 'hand_r', 'weapon_l': 'hand_l', **CLOTH} and len(bones) <= limit['bones'], f'{where}: the shared bones and parents, weapon_r for the rod, weapon_l for the standard, six for its cloth, two for the robe: {len(bones)}')
    check(len(meshes) == 1 + loose and all(len(o.data.materials) == 1 for o in meshes), f'{where}: body and standard one mesh, one material' + (', the rod apart with its own (owner, 2026-12-28)' if loose else ''))
    tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'rune-elder.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
rig, o = common('blend', 1); rod = bpy.data.objects['RuneRod']; rodpts = np.array([v.co for v in rod.data.vertices]); me = o.data; co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
tall = co[skin][:, 2].max(); check(abs(co[skin][:, 2].min()) < .003 and abs(tall - 1.50) < .005, f'feet on the floor, {tall:.2f} m tall')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
held = lambda ok: {tuple(sorted(names[g.group] for g in v.groups if g.weight > 0)) for v in me.vertices if ok(v)}
check({b for k in held(lambda v: part[v.index] == 1) for b in k} == {'weapon_l', *CLOTH} - {'robe_f', 'robe_b'}, 'standard fixed to weapon_l, its cloth to its own bones')
bone = rig.matrix_world @ rig.data.bones['weapon_r'].matrix_local; to = bone.inverted() @ rod.matrix_world
check(rod.parent_type == 'BONE' and rod.parent_bone == 'weapon_r' and to.translation.length < 1e-4 and (to.to_3x3() @ Vector((0, 0, 1)) - Vector((0, 1, 0))).length < 1e-3 and (to.to_3x3() @ Vector((1, 0, 0)) - Vector((0, 0, 1))).length < 1e-3, 'rod on weapon_r: origin in the hand, its +Z along the bone, its +X to the front of the bone')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0] and i.name.startswith('elder')}; print('     pictures', size)
check(len(size) == 3 and size['elder_color'] <= limit['colorTexture'] and max(size['elder_normal'], size['elder_orm']) <= limit['otherTexture'], 'one texture set inside the limits: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
bm = bmesh.new(); bm.from_mesh(me); rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(part[v.index] == 0 for v in e.verts)]
check(not rim, f'no holes in the body ({len(rim)} open edges)'); bm.normal_update(); back = from_behind(bm); check(back[1] < .015, f'nothing is inside out: {back[0]:.1%} of what is seen is the back of a face, {back[1]:.1%} from the worst side'); bm.free()

faces = [tuple(p.vertices) for p in me.polygons]; F = lambda ok: [f for f in faces if ok(f[0])]
arm = np.array([sum(g.weight for g in v.groups if names[g.group][:4] in ('hand', 'lowe', 'uppe')) for v in me.vertices]) > .5
trunk = F(lambda i: skin[i]); trunk = [f for f in trunk if not any(arm[i] for i in f)]
edges = np.array([e.vertices[:] for e in me.edges]); edges = edges[skin[edges].all(1)]
# only what is seen from any side, but not from below: what lies between the robe and the legs may stretch (T617)
_t = BVHTree.FromPolygons([Vector(c) for c in co], faces); _ways = [Vector((np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e))) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False) for e in (0, .3, .9)]
shown = np.array([any(_t.ray_cast(Vector(c) + w * .004, w)[0] is None for w in _ways) for c in co]); edges = edges[shown[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1); rest = length(co)
def inside(q, p, faces):
    """Points of a piece inside a surface: share of them more than 1 cm in, and the deepest one in cm. In means that five of six views out meet an inner side."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces); deep = []; ways = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for x in map(Vector, q): hits = [(tree.ray_cast(x, d), d) for d in ways]; deep.append(tree.find_nearest(x)[3] if sum(h[0] is not None and h[1].dot(d) > 0 for h, d in hits) >= 5 else 0)
    return np.mean(np.array(deep) > .01), max(deep) * 100
def along(p, of): e = np.array([e.vertices[:] for e in of.data.edges if of is rod or part[e.vertices[0]] == 1]); t = np.linspace(0, 1, 12)[:, None, None]; return (p[e[:, 0]] * (1 - t) + p[e[:, 1]] * t).reshape(-1, 3)      # the haft has long edges
for name in poses.POSES:
    turns, info = poses.make(rig, grip, name, shared['bones']); poses.apply(rig, turns, shared['bones'])
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); held_rod = along(np.array([rod.matrix_world @ Vector(c) for c in rodpts]), rod); print('    ', name, info)
    grow = length(p) - rest - np.where(co[edges][:, :, 2].max(1) < .84, .04, 0);      # the robe has to reach from one leg to the other: 14 cm, the rest 10
    check(np.percentile(grow, 99) < .05 and grow.max() < .10, f'{name}: skin that shows stretches at most {grow.max() * 100:.1f} cm (the robe 4 more), 99% under {np.percentile(grow, 99) * 100:.1f} cm (the longest at {co[edges[grow.argmax()]].mean(0).round(2)})')
    for q, piece in ((held_rod, 'rod'), (along(p, o), 'standard')): s, d = inside(q, p, trunk); check(s <= .01, f'{name}: {s:.0%} of the {piece} is inside robe, legs or head (deepest {d:.1f} cm)')
    check(abs(p[skin][:, 2].min()) < .035, f'{name}: stands on the floor ({p[skin][:, 2].min() * 100:.1f} cm)')
    if poses.POSES[name]['planted']: z = p[part == 1][:, 2].min(); check(abs(z) < .02, f'{name}: the spike of the standard is on the floor ({z * 100:.1f} cm)')
    check(all(i['wrist'] <= 75 for i in info.values()), f'{name}: wrists bend at most 75 degrees')
    check(all(abs(i['reach missing']) < .02 for i in info.values()), f'{name}: both hands reach')

high = np.ptp(co[:, 2])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_RuneElder.fbx'))
rig, o = common('fbx'); check(abs(o.dimensions.z - high) < .005, f'fbx: {o.dimensions.z:.2f} m high in metres with the standard, as in the blend')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SM_RuneRod.fbx'))
r = [x for x in bpy.data.objects if x.type == 'MESH']; q = np.array([r[0].matrix_world @ v.co for v in r[0].data.vertices]); check(len(r) == 1 and abs(np.ptp(q[:, 2]) - .80) < .005 and abs(q[:, 2].min() + .165) < .005, 'fbx of the rod: 0.80 m, upright, its origin 16.5 cm above its lower end')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
