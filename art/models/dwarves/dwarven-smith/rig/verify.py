"""Check the rigged Dwarven Smith against the unit standard and the shared skeleton (T213).

blender -b --python-exit-code 1 -P verify.py -- <dir with dwarven-smith.blend, SK_DwarvenSmith.fbx and grip.json>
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


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarven-smith.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
rig, o = common('blend'); me = o.data; co = np.array([v.co for v in me.vertices]); num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, cloth = num('part'), num('cloth'); skin = part == 0
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
top = co[part == 1][:, 2].max(); check(abs(co[:, 2].min()) < .003 and 1.40 < top < 1.50, f'feet on the floor, {top:.2f} m tall with the cap')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
for k, b, t in ((1, 'head', 'cap'), (2, 'pelvis', 'tongs'), (3, 'hand_r', 'right hammer'), (4, 'hand_l', 'left hammer')):
    check((part == k).any() and all([names[g.group] for g in v.groups if g.weight > 0] == [b] for v in me.vertices if part[v.index] == k), f'{t} fixed to {b}')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {'smith_color': limit['colorTexture'], 'smith_normal': limit['otherTexture'], 'smith_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
bm = bmesh.new(); bm.from_mesh(me); rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(part[v.index] == 0 for v in e.verts)]
# open: the head under the cap, the trousers cut away under the apron, and slits closed by the cloth in front of them
hidden = lambda e: min(v.co.z for v in e.verts) > 1.18 or all(.50 < v.co.z < .75 and v.co.y < .04 for v in e.verts)
other = [e for e in rim if not hidden(e)]; print('     other open edges', [tuple(round(c, 3) for c in e.verts[0].co) for e in other])
check(len(other) <= 3, f'only the 3 slits of the light model outside cap and apron ({len(rim)} open edges, {len(other)} outside)'); bm.free()

faces = [tuple(p.vertices) for p in me.polygons]; F = lambda ok: [f for f in faces if ok(f[0])]
arms = np.array([sum(g.weight for g in v.groups if names[g.group][:4] in ('hand', 'lowe', 'uppe')) for v in me.vertices]) > .5
trunk = [f for f in F(lambda i: skin[i]) if not any(arms[i] for i in f)]
edges = np.array([e.vertices[:] for e in me.edges]); edges = edges[skin[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1); rest = length(co)
def inside(p, who, faces):
    """Points of a piece inside a surface: share more than 1 cm in, depth in cm."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces); deep = []
    def odd(q, d):                                               # crossings on the way out; the side of the nearest face fails at sharp edges
        c = 0
        while (h := tree.ray_cast(q, d))[0]: c += 1; q = h[0] + d * 1e-5
        return c % 2
    for i in who:
        q = Vector(p[i]); deep.append(tree.find_nearest(q)[3] if sum(odd(q, Vector(d).normalized()) for d in WAYS) >= 3 else 0)
    return np.mean(np.array(deep) > .01), max(deep) * 100
WAYS = ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))
def out_of_apron(p):
    """Trousers seen from the front above the hem: share of a grid of rays that meets them before the apron."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces); a = p[cloth == 3]; hit = through = 0
    tri = lambda f: np.bincount(cloth[list(f)], minlength=4)
    for x in np.linspace(-.20, .20, 41):
        near = a[(abs(a[:, 0] - x) < .05) & (a[:, 1] < .0)]
        if len(near) < 2: continue
        for z in np.linspace(near[:, 2].min() + .03, near[:, 2].max() - .02, 20):
            _, _, i, _ = tree.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
            if i is None or not skin[faces[i][0]]: continue
            hit += 1; through += tri(faces[i])[2] == len(faces[i])
    return through / max(hit, 1)
tongs = np.flatnonzero(part == 2); print('     tongs at rest', inside(co, tongs, trunk)); worst = 0
check(out_of_apron(co) < .01, 'rest: apron covers the legs')
for name in poses.POSES:
    turns, info = poses.make(rig, grip, name, shared['bones'])
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); print('    ', name, info)
    grow = length(p) - rest; check(np.percentile(grow, 99) < .05 and grow.max() < .12, f'{name}: skin stretches at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm')
    for k, t in ((3, 'right hammer'), (4, 'left hammer'), (2, 'tongs')):
        s, d = inside(p, np.flatnonzero(part == k), trunk); check(s <= .06, f'{name}: {s:.0%} of the {t} is inside the body (deepest {d:.1f} cm)')
    s = out_of_apron(p); check(s < .06, f'{name}: legs come through {s:.1%} of the apron')
    check(abs(p[:, 2].min()) < .035, f'{name}: stands on the floor ({p[:, 2].min() * 100:.1f} cm)')
    check(all(abs(i['reach missing']) < .02 for i in info.values()), f'{name}: both hands reach')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_DwarvenSmith.fbx'))
rig, o = common('fbx'); check(1.40 < o.dimensions.z < 1.50, f'fbx: {o.dimensions.z:.2f} m tall')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
