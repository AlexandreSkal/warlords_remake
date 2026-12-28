"""Check the rigged Dwarf Hero against the unit standard and the shared skeleton (T583, from T212), after banner.py (T588).

blender -b --python-exit-code 1 -P verify.py -- <dir with dwarf-hero.blend, SK_DwarfHero.fbx and grip.json>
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


CLOTH = {**{b: 'weapon_l' for b in ('banner_01', 'banner_02', 'banner_l', 'banner_r', 'tail_01')}, 'tail_02': 'tail_01'}      # banner.py, T588


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == shared['object'], f'{where}: one armature named {shared["object"]}')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {**{b['name']: b['parent'] for b in shared['bones']}, 'weapon_r': 'hand_r', 'weapon_l': 'hand_l', **CLOTH} and len(bones) <= limit['bones'], f'{where}: the shared bones and parents, weapon_r for the hammer, weapon_l for the standard, six for its cloth: {len(bones)}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-hero.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
rig, o = common('blend'); me = o.data; co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
tall = co[skin][:, 2].max(); check(abs(co[skin][:, 2].min()) < .003 and abs(tall - 1.50) < .005, f'feet on the floor, {tall:.2f} m tall')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
held = lambda ok: {tuple(sorted(names[g.group] for g in v.groups if g.weight > 0)) for v in me.vertices if ok(v)}
for i, (piece, bone) in enumerate((('head band', 'head'), ('hammer', 'weapon_r'), ('standard', 'weapon_l')), 1): check({b for k in held(lambda v: part[v.index] == i) for b in k} == ({bone, *CLOTH} if i == 3 else {bone}), f'{piece} fixed to {bone}' + (', its cloth to its own bones' if i == 3 else ''))
skull = BVHTree.FromPolygons([Vector(c) for c in co], [tuple(p.vertices) for p in me.polygons if skin[p.vertices[0]]]); band = co[(part == 1) & (co[:, 2] > 1.39)]; gap = np.array([skull.find_nearest(Vector(c))[3] for c in band])
check(gap.max() < .022, f'head band lies on the head: its upper and outer edges at most {gap.max() * 100:.1f} cm from the skin'); check(abs(band[:, 0].min() + band[:, 0].max()) < .008, f'head band in the middle ({(band[:, 0].min() + band[:, 0].max()) * 50:.1f} cm off)')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(len(size) == 3 and size['hero_color'] <= limit['colorTexture'] and max(size['hero_normal'], size['hero_orm']) <= limit['otherTexture'], 'one texture set inside the limits: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
bm = bmesh.new(); bm.from_mesh(me); rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(part[v.index] == 0 for v in e.verts)]
check(all(v.co.z > 1.38 for e in rim for v in e.verts), f'no holes in the body outside the head band ({len(rim)} open edges)'); bm.free()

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
for name in poses.POSES:
    turns, info = poses.make(rig, grip, name, shared['bones']); poses.apply(rig, turns, shared['bones'])
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); print('    ', name, info)
    grow = length(p) - rest; check(np.percentile(grow, 99) < .05 and grow.max() < .10, f'{name}: skin stretches at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm')
    for i, piece in ((2, 'hammer'), (3, 'standard')): s, d = inside(along(p, i), p, trunk); check(s <= .01, f'{name}: {s:.0%} of the {piece} is inside mail, legs or head (deepest {d:.1f} cm)')
    check(abs(p[skin][:, 2].min()) < .035, f'{name}: stands on the floor ({p[skin][:, 2].min() * 100:.1f} cm)')
    if poses.POSES[name]['planted']: z = p[part == 3][:, 2].min(); check(abs(z) < .02, f'{name}: the spike of the standard is on the floor ({z * 100:.1f} cm)')
    check(all(i['wrist'] <= 75 for i in info.values()), f'{name}: wrists bend at most 75 degrees')
    check(all(abs(i['reach missing']) < .02 for i in info.values()), f'{name}: both hands reach')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_DwarfHero.fbx'))
rig, o = common('fbx'); check(1.55 < o.dimensions.z < 1.62, f'fbx: {o.dimensions.z:.2f} m high in metres, with the pieces')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
