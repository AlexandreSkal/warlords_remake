"""Put the shared humanoid skeleton in the joined Rune Elder and weight him (T604, method of T583).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with elder-joined.blend and grip.json> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own. Ten bones more, eight
of the Dwarf Hero: `weapon_r` for the rod, `weapon_l` for the standard, six for its cloth (banner.py), and two for the robe (robe.py). The rod is an object of its
own on `weapon_r`, so that it can change: SK_RuneElder.fbx has the body and the standard, SM_RuneRod.fbx the rod alone.
"""
import json, math, os, shutil, sys
import bmesh, bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../dwarf-infantry/light'), os.path.join(HERE, '../../dwarf-hero/rig')]
from humanoid_rig import build_armature, BONES
from bake import _pixels
import banner, robe as robe_bones

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'elder-joined.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
o = bpy.data.objects['RuneElder']; rod = bpy.data.objects['RuneRod']; me = o.data
# The light body grew together where the boots nearly touch the lining of the robe: a step would pull one by the other. Cut them free,
# close both, and let the legs go up inside the robe to the knees.
UVS = me.uv_layers.active.name; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv[UVS]; piece = bm.verts.layers.int['part']; mark = bm.verts.layers.int.new('boot'); bm.normal_update()
for s in (1, -1):
    def boot(v): d, y, z = v.co.x * s - .161, v.co.y + .004, v.co.z; return v[piece] == 0 and d > -.135 and (z < .157 or z < .377 and d * v.normal.x * s + y * v.normal.y > 0 and math.hypot(d / .101, y / .108) < 1.1)
    todo = [v for v in bm.verts if v.co.z < .06 and v.co.x * s > 0 and v[piece] == 0]
    for v in todo: v[mark] = 1
    while todo:
        for e in todo.pop().link_edges:
            for v in e.verts:
                if not v[mark] and boot(v): v[mark] = 1; todo.append(v)
was = {v: l[uv].uv.copy() for v in bm.verts for l in v.link_loops[:1]}
strip = [f for f in bm.faces if 0 < sum(v[mark] for v in f.verts) < len(f.verts)]; bmesh.ops.delete(bm, geom=strip, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
left = {l for f in bm.faces for l in f.loops if l.edge.is_boundary and l.vert[piece] == 0}; rims = []
while left:                                                      # each rim, walked along its faces: two rims may touch in a point
    first = l = left.pop(); rim = [l]
    while True:
        l = l.link_loop_next
        while not l.edge.is_boundary: l = l.link_loop_radial_next.link_loop_next
        if l == first: break
        left.discard(l); rim.append(l)
    rims.append([(l.vert, l.link_loop_next.vert) for l in rim])
for rim in rims:
    c = bm.verts.new(sum((a.co for a, _ in rim), Vector()) / len(rim)); c[piece] = 0; c[mark] = rim[0][0][mark]; was[c] = was[rim[0][0]]
    for a, b in rim:
        f = bm.faces.new((b, a, c)); f.smooth = True
        for l in f.loops: l[uv].uv = was[l.vert]
for v in {v for rim in rims for e in rim for v in e if v[mark]}: x = math.copysign(.156, v.co.x); v.co = Vector((x + (v.co.x - x) * .72, -.004 + (v.co.y + .004) * .72, .385))
print('BOOTS', sum(v[mark] for v in bm.verts), 'vertices, cut', len(strip), 'faces, rims closed', [len(r) for r in rims], 'open edges', sum(e.is_boundary and e.verts[0][piece] == 0 for e in bm.edges))
# two long edges inside the robe join parts that go apart in a step: a point in the middle of each, which later moves as the mean of its ends
SPLIT = [((.079, .136, .265), (-.001, .147, .285)), ((.027, -.176, .270), (-.090, -.151, .272))]
near = lambda p: min(bm.verts, key=lambda v: (v.co - p).length); spots = []
for pair in SPLIT:
    a, b = (near(Vector(p)) for p in pair); e = bm.edges.get((a, b)); assert e and (a.co - Vector(pair[0])).length < .002, pair
    spots.append([(a.co + b.co) / 2, a.co.copy(), b.co.copy()]); bmesh.ops.subdivide_edges(bm, edges=[e], cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.verts.index_update(); ends = [[near(p).index for p in x] for x in spots]; assert all(len(set(x)) == 3 for x in ends); bm.to_mesh(me); bm.free(); n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0

# joints: the legs stand in the boots, hips and knees are hidden by the robe; the sleeves are wide, the arm runs in their upper half
J = {'pelvis': (0, -.004, .803), 'spine_01': (0, -.004, .892), 'spine_02': (0, .000, .996), 'spine_03': (0, .010, 1.109), 'neck_01': (0, .015, 1.261), 'head': (0, .000, 1.312),
     'clavicle_l': (.040, .015, 1.215), 'upperarm_l': (.190, .015, 1.187), 'lowerarm_l': (.404, .018, 1.144), 'hand_l': (.628, .008, 1.112),
     'thigh_l': (.111, -.004, .710), 'calf_l': (.154, -.004, .389), 'foot_l': (.163, .008, .114), 'ball_l': (.168, -.099, .034)}
rig = build_armature(J)
bpy.ops.object.mode_set(mode='EDIT')
for name, hand, piece in (('weapon_r', 'hand_r', 'rod'), ('weapon_l', 'hand_l', 'standard')):
    g = grip[piece]; e = rig.data.edit_bones.new(name); e.head = Vector(g['at']); e.tail = e.head + Vector(g['front']) * .08; e.align_roll(Vector(g['edge'])); e.parent = rig.data.edit_bones[hand]; e.use_connect = False
robe_bones.add(rig)
bpy.ops.object.mode_set(mode='OBJECT')

names = [b['name'] for b in BONES] + ['weapon_r', 'weapon_l', *robe_bones.BONES]; ix = {k: i for i, k in enumerate(names)}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(t, keys):
    r = np.zeros((n, len(names)))
    for k, a, b in keys: r[:, ix[k]] += (ramp(t, *a) if a else 1.) * (1 - ramp(t, *b) if b else 1.)
    return r
def only(**k):
    r = np.zeros((n, len(names)))
    for b, w in k.items(): r[:, ix[b]] = w
    return r
edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)


TRUNK = [('pelvis', None, (.803, .913)), ('spine_01', (.803, .913), (.913, 1.006)), ('spine_02', (.913, 1.006), (1.006, 1.099))]
W = chain(Z, TRUNK + [('spine_03', (1.006, 1.099), (1.261, 1.294)), ('neck_01', (1.261, 1.294), (1.294, 1.330)), ('head', (1.294, 1.330), None)])
back = chain(Z, TRUNK + [('spine_03', (1.006, 1.099), None)])
# beard, braids and mane: with the head above, lying on the chest and on the fur below
front = (abs(X) < .155) & (Y < -.141) & (Z > .887); braid = (abs(X) > .064) & (abs(X) < .158) & (Y < -.187) & (Z > .803) & (Z < 1.204)
beard = skin & ((front & (Z > 1.136)) | braid | ((abs(X) < .145) & (Y < -.090) & (Z > 1.229))); mane = skin & (Y > -.090) & (Z > 1.204) & (np.hypot(X / .155, (Y - .030) / .155) < 1.05) | skin & (abs(X) < .180) & (Y > -.145) & (Z > 1.301)
hair = beard | mane; share = np.where(beard, ramp(Z, 1.099, 1.253), ramp(Z, 1.204, 1.337))[:, None]
W = np.where(hair[:, None], back * (1 - share) + only(head=1.) * share, W); W[skin & (Z > 1.358)] = only(head=1.)[0]
for s, q in ((1, 'l'), (-1, 'r')):                               # arms; the fur lies on the shoulders and gives half to the arm
    d = X * s; w = chain(d, [('spine_03', None, (.094, .171)), ('clavicle_' + q, (.094, .171), (.155, .245)), ('upperarm_' + q, (.155, .245), (.346, .468)), ('lowerarm_' + q, (.346, .468), (.619, .636)), ('hand_' + q, (.619, .636), None)])
    low = ramp(Z, 1.017, 1.144); on = (ramp(d, .103, .188) * (low + (1 - low) * ramp(d, .231, .352)))[:, None]; free = (~hair & (Z > .913))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)
    cuff = (skin & (d > .52) & (d < .644) & ((Z < 1.063) | (np.hypot((Y - .003) / .072, (Z - 1.110) / .042) > 1.12)))[:, None]; W = np.where(cuff, only(**{'lowerarm_' + q: 1.}), W)      # the mouth of the sleeve never turns with the hand
# boots and shins
legs = np.array([d.value for d in me.attributes['boot'].data]) > 0; me.attributes.remove(me.attributes['boot'])
for s, q in ((1, 'l'), (-1, 'r')):
    own = legs & (X * s > 0); w = chain(-Z, [('calf_' + q, None, (-.163, -.098)), ('foot_' + q, (-.163, -.098), None)])
    toe = (ramp(-Y, .062, .120) * (Z < .13))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W)
# the robe goes with the thigh of its side, its middle with bones of its own (robe.py), all more at the hem; below the knees a little with the shins, or a bent leg comes out behind
robe = skin & (Z < .843) & ~legs; t = ramp(-Z, -.838, -.620) * .95; r = ramp(X, -.060, .060); ahead = ramp(-Y, -.050, .050); mid = 1 - ahead * ramp(abs(X), .110, .270) - (1 - ahead) * ramp(abs(X), .030, .250); side = t * (1 - mid); shin = ramp(-Z, -.420, -.195) * .75 * ramp(Y, -.010, .090)
W = np.where(robe[:, None], only(pelvis=1 - t, robe_f=t * mid * ahead, robe_b=t * mid * (1 - ahead), thigh_l=side * r * (1 - shin), thigh_r=side * (1 - r) * (1 - shin), calf_l=side * r * shin, calf_r=side * (1 - r) * shin), W)
panel = robe & (abs(X) < .115) & (Y < -.185); W[panel] = only(pelvis=1 - t, robe_f=t)[panel]      # the blue panel turns whole: its few large faces would let its own back through
stiff = legs | (skin & (abs(X) > .573)) | panel
for _ in range(5):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for _ in range(3): m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(legs[:, None] & (Z > .06)[:, None], .5 * W + .5 * m, W)       # ankles
# the lining of the robe moves as the cloth over it, or it comes through at the hem
tree = BVHTree.FromPolygons([Vector(c) for c in co], [tuple(p.vertices) for p in me.polygons]); faces = [list(p.vertices) for p in me.polygons]; cloth = W.copy(); lining = np.zeros(n, bool)
for v in np.flatnonzero(robe & (Z < .46)):
    ray = Vector((X[v], Y[v], 0)).normalized(); hit, _, f, far = tree.ray_cast(Vector(co[v]) + ray * .003, ray)
    if hit is None or far > .16 or not robe[faces[f]].all(): continue
    near = 1 / (np.linalg.norm(co[faces[f]] - np.array(hit), axis=1) + 1e-4); k = 1 - ramp(far, .05, .16); W[v] = cloth[v] * (1 - k) + k * (cloth[faces[f]] * near[:, None]).sum(0) / near.sum(); lining[v] = True
for m, a, b in ends: W[m] = (W[a] + W[b]) / 2
print('lining', int(lining.sum()), 'split', len(ends))
# belt, buckle and stone plate do not bend: the plate lies on the chest between the braids
plate = skin & (abs(X) < .073) & (Y < -.195) & (Z > .923) & (Z < 1.118); W[plate] = W[plate].mean(0)
for s, q in ((1, 'l'), (-1, 'r')): W[skin & (X * s > .644)] = only(**{'hand_' + q: 1.})[0]
W[part == 1] = only(weapon_l=1.)[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('hair', int(hair.sum()), 'legs', int(legs.sum()), 'robe', int(robe.sum()), 'plate', int(plate.sum()))
if '--show' in sys.argv:                                         # paint the groups to look at them
    vc = me.color_attributes.new('groups', 'FLOAT_COLOR', 'POINT')
    for i in range(n): vc.data[i].color = (.1, .9, .9, 1) if plate[i] else (1, .1, .1, 1) if hair[i] else (.1, 1, .1, 1) if legs[i] else (.1, .2, 1, 1) if robe[i] else (.6, .6, .6, 1)
    nt = me.materials[0].node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'groups'
    nt.links.new(a.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'show.blend')); sys.exit()

print('BANNER vertices', banner.add_cloth(rig, o, grip, piece=1, hold=-grip['standard']['butt']))
world = rod.matrix_world.copy(); rod.parent = rig; rod.parent_type = 'BONE'; rod.parent_bone = 'weapon_r'; bpy.context.view_layer.update(); rod.matrix_world = world

if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'rune-elder.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'rune-elder.glb'), export_format='GLB', export_animations=False, export_tangents=True)
FBX = dict(use_selection=True, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
rod.select_set(False); bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_RuneElder.fbx'), object_types={'ARMATURE', 'MESH'}, **FBX)
bpy.ops.object.select_all(action='DESELECT'); rod.parent = None; rod.matrix_world = Matrix(); rod.select_set(True); bpy.context.view_layer.objects.active = rod
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SM_RuneRod.fbx'), object_types={'MESH'}, **FBX)
print('RIGGED', len(rig.data.bones), 'bones')
