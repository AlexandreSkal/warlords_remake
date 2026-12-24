"""Join the light body, axe and shield in one mesh with one texture and the shared skeleton (T168).

blender -b -P assemble.py -- <dir with body-closed.blend, *-light.glb> <out dir> [hat]

He wears no hat (owner, T197); with `hat` the old sheepskin hat comes back.

Dwarf in metres, facing -Y, T-pose. The gear is fixed in the mesh: axe on
hand_r, shield on lowerarm_l. There are no finger bones, so both
hands are closed here. Writes dwarf-infantry-t1.blend.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE
while not os.path.exists(os.path.join(ROOT, 'content/art/unit-standard.json')): ROOT = os.path.dirname(ROOT)
sys.path[:0] = [HERE, os.path.join(ROOT, 'art/pipeline/tools')]
from humanoid_rig import build_armature, BONES

HEIGHT = 1.40                      # without the hat; provisional (T145)
AXE, SHIELD, HAT = .50, .62, .244  # parts of the height
BARE = 'hat' not in sys.argv[sys.argv.index('--') + 3:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'body-closed.blend'))
body = next(o for o in bpy.data.objects if o.type == 'MESH')
P = np.array([body.matrix_world @ v.co for v in body.data.vertices]); K = HEIGHT / np.ptp(P[:, 2]); Z0 = P[:, 2].min()
at = lambda front, left, up: Vector((left * K, -front * K, (up - Z0) * K))      # from the model's axes to ours
body.matrix_world = Matrix.Identity(4)
for v, p in zip(body.data.vertices, P): v.co = at(*p)

J = {'pelvis': at(-.005, 0, .425), 'spine_01': at(-.005, 0, .475), 'spine_02': at(-.01, 0, .545), 'spine_03': at(-.02, 0, .615),
     'neck_01': at(-.025, 0, .70), 'head': at(-.01, 0, .74),
     'clavicle_l': at(-.015, .03, .685), 'upperarm_l': at(-.018, .13, .668), 'lowerarm_l': at(-.014, .258, .656), 'hand_l': at(-.008, .384, .659),
     'thigh_l': at(-.005, .065, .395), 'calf_l': at(0, .09, .215), 'foot_l': at(-.012, .106, .06), 'ball_l': at(.062, .108, .018)}

# --- close both hands round a bar that runs front to back under the palm -------------------------------------------
KNUCKLE, PALM = .431 * K, (.6475 - Z0) * K            # where the fingers start, underside of the palm there
TOP = (.669 - Z0) * K
R_AXE, R_GRIP = .0195, .0165


def close_hand(side, r):
    s = 1 if side == 'l' else -1
    half = (TOP - PALM) / 2; bar = Vector((s * (KNUCKLE + .002), 0, PALM - r)); turn = r + half
    for v in body.data.vertices:
        d = v.co.x * s
        if d < .392 * K: continue
        front = -v.co.y / K                            # thumb side is the front
        thumb = front > .0245 and d < .462 * K and v.co.z < (.668 - Z0) * K
        if thumb:                                      # swing the thumb under the bar, over the fingers
            t = min(max((d / K - .40) / .055, 0), 1); piv = Vector((s * .405 * K, -.026 * K, (.655 - Z0) * K)); q = v.co - piv
            q = Matrix.Rotation(s * math.radians(40) * t, 3, 'Y') @ q            # tip down
            q = Matrix.Rotation(-s * math.radians(62) * t, 3, 'Z') @ q           # and inwards
            v.co = piv + q; continue
        along = d - KNUCKLE
        if along <= 0: continue
        h = v.co.z - (PALM + half) + along * .10       # the fingers droop a little; level them first
        a = min(along / (turn * .74), math.radians(235)); rad = turn + max(min(h, half), -half)
        v.co = Vector((bar.x + s * rad * math.sin(a), v.co.y * (1 - .06 * min(a, 2)), bar.z + rad * math.cos(a)))
    return bar


grip_r, grip_l = close_hand('r', R_AXE), close_hand('l', R_GRIP)
body.data.update()


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Identity(4)
    o.name = name; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(mw); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    for x in [x for x in bpy.data.objects if x not in old and x.type != 'MESH']: bpy.data.objects.remove(x)
    return o, np.array([v.co for v in o.data.vertices])


def put(o, pts):
    for v, p in zip(o.data.vertices, pts): v.co = p
    o.data.update()


# --- axe: head forward, edge along the arm, so it leads when the arm chops -----------------------------------------
axe, p = load('axe'); s = AXE * HEIGHT
haft = p[(p[:, 2] < 0) & (p[:, 2] > -.4)]; cx, cy = haft[:, 0].mean(), (haft[:, 1].min() + haft[:, 1].max()) / 2
half_haft = np.ptp(haft[:, 1]) / 2 * s; bottom = p[:, 2].min(); hold = bottom + .25
q = p.copy(); shaft = np.hypot(p[:, 0] - cx, p[:, 1] - cy) < half_haft / s * 1.35
slim = np.where(shaft & (p[:, 2] < .27), R_AXE / half_haft, 1)          # the haft fits the hand, the head keeps its size
q[:, 0] = (p[:, 0] - cx) * slim; q[:, 1] = (p[:, 1] - cy) * slim
put(axe, [Vector((-b * s, -(c - hold) * s, a * s)) + Vector((grip_r.x, .010 * K, grip_r.z)) for a, b, c in q])

# --- shield: lies on the left forearm, strap round the forearm, grip in the hand ------------------------------------
shield, p = load('shield'); s = SHIELD * HEIGHT
arm = np.array([v.co for v in body.data.vertices]); arm = arm[(arm[:, 0] > .30 * K) & (arm[:, 0] < .43 * K) & (abs(arm[:, 1]) < .1)]
islands = {}
bm = bmesh.new(); bm.from_mesh(shield.data); left = set(bm.verts); parts = []
while left:
    st = [left.pop()]; part = [st[0].index]
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w in left: left.remove(w); st.append(w); part.append(w.index)
    parts.append(part)
bm.free(); parts.sort(key=len, reverse=True); board, bands = parts[0], sorted(parts[1:], key=lambda i: -p[i][:, 1].mean()); assert len(bands) == 2, len(parts)
back = lambda y: np.interp(y, *zip(*sorted((b, a) for a, b, c in p[board] if a < np.interp(b, [-.3, 0, .3], [0, .03, 0]))))
strap, grip = bands; ys, yg = p[strap][:, 1].mean(), p[grip][:, 1].mean()
tree = BVHTree.FromPolygons([Vector(x) for x in p], [tuple(f.vertices) for f in shield.data.polygons if f.vertices[0] in set(board)])
def board_back(y, z):
    h = tree.ray_cast(Vector((-1, y, z)), Vector((1, 0, 0))); return h[0].x if h[0] else 0
GAP = .034                                                               # longer strap and grip: room for the bent elbow
OUT = .085                                                               # the shield sits further out than its bands, free of the elbow
p0 = p.copy(); y0 = ys, yg
p[strap + grip, 1] += OUT / s; ys += OUT / s; yg += OUT / s
shift_x = grip_l.x + yg * s                                              # world x of the shield's middle
need = max(v[2] - board_back((shift_x - v[0]) / s, 0) * s for v in arm) + GAP      # rest on the highest point of the arm
q = p.copy()
under = lambda x0, x1: arm[(arm[:, 0] > x0) & (arm[:, 0] < x1)][:, 2].min()
strap_low = (under(shift_x - (ys + .07) * s, shift_x - (ys - .07) * s) - .034 - need) / s
grip_low = (grip_l.z - R_GRIP * .6 - need) / s
for band, low, y, old in ((strap, strap_low, ys, y0[0]), (grip, grip_low, yg, y0[1])):
    deep = (low - board_back(y, .03)) / (p0[band][:, 0].min() - board_back(old, .03))
    for i in band:                                                       # same distance to the curved boards as before the shift
        off = p0[i][0] - board_back(p0[i][1], p0[i][2]); q[i][0] = board_back(p[i][1], p[i][2]) + min(off * deep, .003)
mid = p[strap][:, 2].mean()
put(shield, [Vector((shift_x - b * s, -(c - mid) * s + .006 * K, need + a * s)) for a, b, c in q])

# --- hat: over the brows; what it hides of the head goes away ------------------------------------------------------
# It sits tilted back, so that the forehead and the eyes stay free. Work happens in the hat's own frame.
hat = None
if BARE:                                                                 # strands that stand up from the crown lie down among their neighbours
    bm = bmesh.new(); bm.from_mesh(body.data); bm.normal_update(); laid = 0
    for _ in range(3):
        for v in bm.verts:
            if v.co.z < .90 * HEIGHT or not v.link_edges: continue
            mid = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
            if v.co.z - mid.z > .012: v.co = mid; laid += 1
    bm.to_mesh(body.data); bm.free(); body.data.update(); print('strands laid down', laid)
else:
    TILT, WIDE, TALL = 12, .87, .90
    hat, p = load('hat'); s = HAT * HEIGHT * .98; c = (p.min(0) + p.max(0)) / 2
    seat = Vector((0, -.015 * K, .922 * HEIGHT)); R = Matrix.Rotation(math.radians(-TILT), 3, 'X'); Ri = R.transposed()
    own = [Vector((b * s * WIDE, -a * s * WIDE, d * s * TALL)) for a, b, d in zip(p[:, 0] - c[0], p[:, 1] - c[1], p[:, 2] - p[:, 2].min())]
    tree = BVHTree.FromPolygons(own, [tuple(f.vertices) for f in hat.data.polygons]); put(hat, [R @ v + seat for v in own])
    bm = bmesh.new(); bm.from_mesh(body.data); n = sum(len(f.verts) - 2 for f in bm.faces); CUT = .010
    near = [v for v in bm.verts if v.co.z > .8 * HEIGHT and math.hypot(v.co.x, v.co.y) < .3]; near = list({g for v in near for g in [v, *v.link_edges, *v.link_faces]})
    bmesh.ops.bisect_plane(bm, geom=near, plane_co=R @ Vector((0, 0, CUT)) + seat, plane_no=R @ Vector((0, 0, 1)), dist=1e-5, clear_outer=True)
    tucked = 0
    for v in bm.verts:                                                      # a clean edge just inside the brim; the face below it keeps its shape
        d = Ri @ (v.co - seat)
        if d.z < CUT - .001 or math.hypot(d.x, d.y) > .3: continue
        flat = Vector((d.x, d.y, 0)); h = tree.ray_cast(Vector((0, 0, d.z)) + flat.normalized() * .6, -flat.normalized())
        lim = math.hypot(h[0].x, h[0].y) - .006 if h[0] else 9
        if flat.length > lim: v.co = R @ (flat.normalized() * lim + Vector((0, 0, d.z))) + seat; tucked += 1
    hidden = n - sum(len(f.verts) - 2 for f in bm.faces); bm.to_mesh(body.data); bm.free()
    print('tucked under the hat', tucked, 'hidden triangles removed', hidden)

# --- one mesh, one UV layout, one material --------------------------------------------------------------------------
for o, bone in ((body, None), (hat, 'head'), (axe, 'hand_r'), (shield, 'lowerarm_l')):
    if not o: continue
    o.data.uv_layers[0].name = 'source'; part = o.data.attributes.new('part', 'INT', 'POINT')
    for d in part.data: d.value = {None: 0, 'head': 1, 'hand_r': 2, 'lowerarm_l': 3}[bone]
bpy.ops.object.select_all(action='DESELECT')
for o in filter(None, (hat, axe, shield, body)): o.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); me = body.data; body.name = me.name = 'SK_DwarfInfantry_T1'
atlas = me.uv_layers.new(name='atlas'); me.uv_layers.active = atlas; atlas.active_render = True
face = [p.index for p in me.polygons if me.attributes['part'].data[p.vertices[0]].value == 0 and p.center.z > .76 * HEIGHT and p.center.y < -.055 and abs(p.center.x) < .10]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0025); bpy.ops.object.mode_set(mode='OBJECT')

SIZE = 2048
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'
b = sc.render.bake; b.use_selected_to_active = False; b.margin = 6; b.use_clear = True
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
imgs = {}
def image(k, srgb):
    im = bpy.data.images.new('T_DwarfInfantry_T1_' + k, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; imgs[k] = im; return im
nodes = []
for m in me.materials:
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'source'
    for n in [n for n in nt.nodes if n.type == 'TEX_IMAGE']: nt.links.new(uv.outputs[0], n.inputs[0])
    for n in [n for n in nt.nodes if n.type == 'NORMAL_MAP']: n.uv_map = 'source'
    t = nt.nodes.new('ShaderNodeTexImage'); em = nt.nodes.new('ShaderNodeEmission'); mo = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nodes.append((nt, bs, t, em, mo))
for k, srgb, sock in (('N', False, None), ('BC', True, 'Base Color'), ('R', False, 'Roughness'), ('M', False, 'Metallic')):
    im = image(k, srgb)
    for nt, bs, t, em, mo in nodes:
        t.image = im; nt.nodes.active = t
        if sock:
            for l in list(em.inputs[0].links): nt.links.remove(l)
            if bs.inputs[sock].links: nt.links.new(bs.inputs[sock].links[0].from_socket, em.inputs[0])
            else: v = bs.inputs[sock].default_value; em.inputs[0].default_value = tuple(v) if sock == 'Base Color' else (v, v, v, 1)
            nt.links.new(em.outputs[0], mo.inputs[0])
    bpy.ops.object.bake(type='EMIT' if sock else 'NORMAL')
px = lambda im: (lambda a: (im.pixels.foreach_get(a), a.reshape(SIZE, SIZE, 4))[1])(np.empty(SIZE * SIZE * 4, np.float32))
orm = image('ORM', False); a = np.ones((SIZE, SIZE, 4), np.float32); a[..., 1] = px(imgs['R'])[..., 0]; a[..., 2] = px(imgs['M'])[..., 0]; orm.pixels.foreach_set(a.ravel()); orm.update()
mat = bpy.data.materials.new('M_DwarfInfantry_T1'); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def tex(im): n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; im.pack(); return n.outputs[0]
nt.links.new(tex(imgs['BC']), bs.inputs['Base Color']); sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(orm), sep.inputs[0])
nt.links.new(sep.outputs[1], bs.inputs['Roughness']); nt.links.new(sep.outputs[2], bs.inputs['Metallic'])
nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(imgs['N']), nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.material_index = 0
me.uv_layers.remove(me.uv_layers['source'])

# --- skeleton and weights -------------------------------------------------------------------------------------------
rig = build_armature(J)
part = np.array([d.value for d in me.attributes['part'].data]); co = np.array([v.co for v in me.vertices]) / K; up, front, lft = co[:, 2] + Z0, -co[:, 1], co[:, 0]
names = [b['name'] for b in BONES]; ix = {n: i for i, n in enumerate(names)}; W = np.zeros((len(co), len(names)))
ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def chain(t, keys):
    """Weights along a line: keys = [(bone, position)], linear hand-over in the band between two positions."""
    r = np.zeros((len(t), len(names)))
    for i, (n, c0, c1) in enumerate(keys):
        w = np.ones(len(t))
        if c0 is not None: w = w * ramp(t, *c0)
        if c1 is not None: w = w * (1 - ramp(t, *c1))
        r[:, ix[n]] += w
    return r
# trunk by height
trunk = chain(up, [('pelvis', None, (.44, .50)), ('spine_01', (.44, .50), (.50, .57)), ('spine_02', (.50, .57), (.57, .64)), ('spine_03', (.57, .64), (.69, .725)), ('neck_01', (.69, .725), (.725, .76)), ('head', (.725, .76), None)])
# hair and beard hang from the head and rest on the chest
hang = ((front > .075) & (abs(lft) < .062) & (up > .515)) | ((np.hypot(front + .01, lft) < .105) & (up > .655) & (np.hypot(front, lft) > .04))
share = ramp(up, .53, .70)[:, None]
h = np.zeros_like(trunk); h[:, ix['head']] = 1; ch = np.zeros_like(trunk); ch[:, ix['spine_03']] = 1
col = px(imgs['BC']); uvs = np.zeros((len(co), 2))
for l, u in zip(me.loops, me.uv_layers[0].data): uvs[l.vertex_index] = u.uv
rgb = col[(uvs[:, 1] * SIZE).astype(int).clip(0, SIZE - 1), (uvs[:, 0] * SIZE).astype(int).clip(0, SIZE - 1), :3]
blue = rgb[:, 2] > rgb[:, 0] * 1.05
W = np.where((hang & ~blue)[:, None], h * share + ch * (1 - share), trunk)
# arms: from the chest over the shoulder to the hand
for s, side in ((1, 'l'), (-1, 'r')):
    d = lft * s
    arm_w = chain(d, [('spine_03', None, (.055, .12)), ('clavicle_' + side, (.055, .12), (.115, .175)), ('upperarm_' + side, (.115, .175), (.235, .282)), ('lowerarm_' + side, (.235, .282), (.372, .396)), ('hand_' + side, (.372, .396), None)])
    # the cloak and the sleeve hang below the shoulder: the lower, the more they stay with the chest
    low = ramp(up, .56, .63); on = ramp(d, .06, .125) * (low + (1 - low) * ramp(d, .165, .275))
    free = ~(hang & ~blue) & (up > .5)
    W = np.where(free[:, None], W * (1 - on[:, None]) + arm_w * on[:, None], W)
# legs: inside the coat and below its hem; the skirt follows the thighs only in part
for s, side in ((1, 'l'), (-1, 'r')):
    d = lft * s; leg = (up < .262) & (np.hypot(front + .008 - np.where(up < .07, np.clip(front, 0, .12), 0), d - .108) < .064) & (d > 0)
    leg &= ~((up > .222) & (np.hypot(front + .008, d - .108) > .056))
    lw = chain(-up, [('thigh_' + side, None, (-.235, -.195)), ('calf_' + side, (-.235, -.195), (-.078, -.05)), ('foot_' + side, (-.078, -.05), None)])
    toe = (ramp(front, .035, .075) * (up < .06))[:, None]; b = np.zeros_like(lw); b[:, ix['ball_' + side]] = 1; lw = lw * (1 - toe) + b * toe
    W = np.where(leg[:, None], lw, W)
    globals()['leg_' + side] = leg
skirt = (up < .47) & ~leg_l & ~leg_r
t = ramp(-up, -.45, -.25) * .78; r = ramp(lft, -.07, .07); sk = np.zeros_like(W)
sk[:, ix['pelvis']] = 1 - t; sk[:, ix['thigh_l']] = t * r; sk[:, ix['thigh_r']] = t * (1 - r)
W = np.where(skirt[:, None], sk, W)
# smooth over the surface of the body, then gear is rigid
nb = [[] for _ in co]
for e in me.edges: a_, b_ = e.vertices; nb[a_].append(b_); nb[b_].append(a_)
hard = leg_l | leg_r
for _ in range(6): W = np.array([W[i] if hard[i] or not nb[i] else .5 * W[i] + .5 * W[nb[i]].mean(0) for i in range(len(W))])
hand = {'l': lft > .392, 'r': lft < -.392}
for side in 'lr': W[hand[side]] = 0; W[hand[side], ix['hand_' + side]] = 1
for k, n in ((1, 'head'), (2, 'hand_r'), (3, 'lowerarm_l')): W[part == k] = 0; W[part == k, ix[n]] = 1
keep = np.argsort(-W, 1)[:, :4]; M = np.zeros_like(W); np.put_along_axis(M, keep, np.take_along_axis(W, keep, 1), 1); M[M < .01] = 0; M /= M.sum(1, keepdims=True)
for i, n in enumerate(names):
    g = body.vertex_groups.new(name=n)
    for v in np.flatnonzero(M[:, i]): g.add([int(v)], float(M[v, i]), 'REPLACE')
body.parent = rig; mod = body.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
bpy.data.orphans_purge(do_recursive=True)
me.calc_loop_triangles()
sc.unit_settings.system = 'METRIC'; sc.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-infantry-t1.blend'), compress=True)
print('STATS', json.dumps({'triangles': len(me.loop_triangles), 'vertices': len(me.vertices), 'materials': len(me.materials), 'bones': len(rig.data.bones), 'height': round(max(v.co.z for v in me.vertices), 3)}))
