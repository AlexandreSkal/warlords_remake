"""Seat the rider: legs astride, skirt spread over the saddle, both fists on the bone grip (T676).

    blender -b --factory-startup --python-exit-code 1 -P seat.py -- <rider-high.glb, T-pose> <out dir>

Writes seated-high.glb (front -Y, metres, 0 = the lowest point of the seat) and seated.npz: for each point its share in every bone of the rider, by which the
light model is weighted. He is 1.82 m tall in the T-pose. His own arms are short, so they are drawn out a little (LONGER) to reach past the belly, as in the approved sheet.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from bake import _pixels
src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
TALL, LONGER = 1.95, 1.17
J = dict(shoulder=(.300, .070, 1.400), elbow=(.530, .072, 1.390), wrist=(.765, .060, 1.392), hip=(.195, .040, .800), knee=(.255, .040, .475), waist=(0, .020, .930), neck=(0, .040, 1.490))
GRIP = Vector((.185, -.405, 1.030)); PITCH = 24                                                               # the left fist on the bar; hands tipped down
KNEE, SHIN = Vector((.86, -.40, -.42)).normalized(), Vector((.13, .06, -1)).normalized()
BELT, HEM, THIGH = .885, .50, .104; SEAT = .70

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix()
o.data.transform(ju.rot(-90, 'Z') @ Matrix.Scale(TALL, 4) @ m); o.name = 'rider'; ju.weld(o); me = o.data; co = ju.points(o); me.transform(Matrix.Translation((0, 0, -co[:, 2].min())))
thumb = lambda c: c.y < -.012 and c.x < .850
hands = {s: ju.bend_hand(o, s, thumb, wrist=.740, knuckle=.862, mid=.075, r=.026, slant=0, most=230, thumb=(50, 35), thumb_root=(.800, .010), cuts=(), start=(.770, .830)) for s in 'lr'}
co = ju.points(o); n = len(co); X, Y, Z = co.T; E = np.array([e.vertices[:] for e in me.edges]); deg = np.maximum(np.bincount(E.ravel(), minlength=n), 1)


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def around(f): return (np.bincount(E[:, 0], f[E[:, 1]], n) + np.bincount(E[:, 1], f[E[:, 0]], n)) / deg
def soften(f, times, where=None):
    for _ in range(times): g = .4 * f + .6 * around(f); f = g if where is None else np.where(where, g, f)
    return f


px = _pixels(next(i for i in bpy.data.images if 'olor' in i.name)); size = px.shape[0]; rgb = np.zeros((n, 3)); uv = np.array([l.uv for l in me.uv_layers[0].data]); loop = np.array([l.vertex_index for l in me.loops])
rgb[loop] = px[(uv[:, 1] * size).astype(int) % size, (uv[:, 0] * size).astype(int) % size, :3]; red = np.maximum(rgb[:, 0], .02); green = (rgb[:, 1] / red > .79) & (rgb[:, 2] / red < .72); grey = (rgb[:, 2] / red > .74) & (rgb.max(1) < .55)

# --- shares: arm, plate, leg, skirt, head
W = {}; side = np.where(X >= 0, 1, -1); A = abs(X)
arm = ramp(A, .275, .385) * ramp(Z, 1.10, 1.26); arm = np.where(A > .42, 1, arm) * (Z < 1.59)
plate = soften(((Z < 1.59) & (A > .20) & (A < .62) & (Z > 1.375) & grey).astype(float), 8); plate = ramp(plate, .35, .65)
legs = (Z < HEM) & (A > .05) | (Z < .60) & green; legs = ((soften(legs.astype(float), 6) > .5) & (Z < .492)).astype(float)
skirt = (Z < BELT + .02) * (1 - legs)
R3 = lambda a, b: Vector(a).rotation_difference(Vector(b)).to_matrix()


def limb(p, a, r, b, k=1):
    """Turn p about a by r and carry a to b; k draws it out along the arm before the turn."""
    q = p - np.array(a); q = q * np.array([k, 1, 1]); return q @ np.array(r).T + np.array(b)


new = co.copy(); knees = {}
for s, name in ((1, 'l'), (-1, 'r')):
    M = np.array([s, 1, 1]); p = co * M; own = side == s                                                      # the right side is worked out as if it were the left
    S, L, H = (Vector(J[k]) for k in ('shoulder', 'elbow', 'wrist')); hand = Matrix.Rotation(math.radians(-90), 3, 'Z'); hand = Matrix.Rotation(math.radians(PITCH), 3, 'X') @ hand
    bar = Vector(hands[name]['at']); bar.x *= s; goal = GRIP - hand @ (bar - H); S1 = S + Vector((0, -.045, -.030)); a, b = (L - S).length * LONGER, (H - L).length * LONGER; d = goal - S1; far = d.length; assert far < a + b, (far, a + b)
    u = d / far; t = (a * a + far * far - b * b) / (2 * far); pole = Vector((.75, .35, -.55)); pole = (pole - u * pole.dot(u)).normalized(); L1 = S1 + u * t + pole * math.sqrt(a * a - t * t); print('arm', name, 'reach', round(far, 3), 'of', round(a + b, 3), 'elbow', [round(v, 2) for v in L1])
    up, low = R3((1, 0, 0), L1 - S1), None; low = Matrix.Rotation(0, 3, 'X'); fore = up.copy(); fore = R3(up @ Vector((1, 0, 0)), goal - L1) @ up
    P_up, P_low, P_hand = limb(p, S, up, S1, LONGER), limb(p, L, fore, L1, LONGER), limb(p, H, hand, goal)
    e, w = ramp(p[:, 0], J['elbow'][0] - .06, J['elbow'][0] + .06), ramp(p[:, 0], J['wrist'][0] - .05, J['wrist'][0] + .035)
    turn = lambda f: limb(p, S, Matrix.Identity(3).to_quaternion().slerp(up.to_quaternion(), f).to_matrix(), S1 + Vector((-.01, 0, .012)))
    f = ramp(p[:, 0], .22, .52)[:, None]; P_plate = turn(.45) * (1 - f) + turn(.96) * f                            # by the neck it stays, over the arm it goes with it
    P_arm = P_up * ((1 - e))[:, None] + (P_low * (1 - w)[:, None] + P_hand * w[:, None]) * e[:, None]; k = arm * own * (1 - plate); q = p + (P_arm - p) * k[:, None]; k2 = plate * own; q = q + (P_plate - q) * k2[:, None]
    W['upperarm_' + name] = k * (1 - e) + k2 * .55; W['lowerarm_' + name] = k * e * (1 - w); W['hand_' + name] = k * e * w
    # legs: thigh out and ahead, shin down
    T, C = Vector(J['hip']), Vector(J['knee']); C1 = T + KNEE * .335; r2 = R3((.12, .02, -1), SHIN); knees[s] = (T, C1)
    P_leg = limb(p, C, r2, C1); q = q + (P_leg - q) * (legs * own)[:, None]; new = np.where(own[:, None], q * M, new)
# --- the skirt opens like a tent over thighs and saddle: each point goes out from the belt as far as it hung under it
drop = np.maximum(BELT - Z, 0); phi = np.arctan2(X, -Y); flat = abs(np.sin(phi)) ** 2; lean = np.radians(74 * (1 - flat) + 47 * flat) * ramp(drop, 0, .10); long = drop * (.62 + .16 * flat); r = np.maximum(np.hypot(X, Y), .05); out_ = np.stack([X / r, Y / r], 1)
core = ramp(r, .06, .22); tent = np.c_[co[:, :2] * (1 - .10 * ramp(drop, 0, .2))[:, None] + out_ * (long * np.sin(lean) * core)[:, None], BELT - np.where(drop > 0, long * np.cos(lean) * 1.0, Z * 0 + BELT - Z)]

for s, (a, b) in knees.items():                                                                            # over the thighs it lies on them
    a, b = (np.array([v[0] * s, v[1], v[2]]) for v in (a, b)); t = np.clip((tent - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1.25); q = tent - a - t[:, None] * (b - a); up_ = np.cross(np.cross(b - a, [0, 0, 1]), b - a); up_ /= np.linalg.norm(up_)
    side_ = np.linalg.norm(q - (q @ up_)[:, None] * up_, axis=1); need = np.sqrt(np.maximum((THIGH * 1.13) ** 2 - side_ ** 2, 0)) * (1 - ramp(t, 1.05, 1.25)); have = q @ up_; tent = tent + up_ * (np.where((need > 0) & (drop > .03), np.maximum(need - have, 0), 0) * ramp(drop, .03, .12))[:, None]
k = skirt * ramp(BELT + .02 - Z, 0, .03); new = new + (tent - new) * k[:, None]
# --- the hip side of a leg lies under the skirt; head and chest lean a little
new[:, 2] -= SEAT; W['head'] = ramp(Z, 1.44, 1.53) * (1 - plate) * (1 - arm); W['pelvis'] = (1 - ramp(Z, .90, 1.02)) * (1 - W['head']); rest = 1 - sum(W.values()); W['chest'] = np.maximum(rest, 0)
for v, c in zip(me.vertices, new): v.co = c
# --- the skirt hid his thighs, so the model has none: the faces between skirt and leg go and a thigh comes in, its skin that of the calf mirrored at the knee
import bmesh
from mathutils.kdtree import KDTree
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len({legs[v.index] for v in f.verts}) > 1 or all(green[v.index] and not legs[v.index] and Z[v.index] < .62 for v in f.verts)], context='FACES_ONLY')
seen = set()
for v in bm.verts:                                                                                          # crumbs left by the cut
    if v in seen: continue
    part, todo = {v}, [v]
    while todo:
        for e in todo.pop().link_edges:
            for x in e.verts:
                if x not in part: part.add(x); todo.append(x)
    seen |= part
    if len(part) < 400 and v.co.z < BELT - SEAT + .1:
        for x in part: x.tag = True
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.verts[0].tag], context='FACES_ONLY')
bm.to_mesh(me); bm.free()
S_, R_ = 512, 72; thighs = []
for s, name in ((1, 'l'), (-1, 'r')):
    skin = np.where((legs > .5) & green & (side == s) & (Z > .36) & (Z < .52))[0]; mid = co[skin].mean(0); ang = np.arctan2(co[skin, 1] - mid[1], (co[skin, 0] - mid[0]) * s); rad = np.hypot(*(co[skin, :2] - mid[:2]).T); fat = THIGH
    tree = KDTree(len(skin) * 3)
    for i, v in enumerate(skin):
        for k in (-1, 0, 1): tree.insert(((ang[i] + k * 2 * math.pi) * .1, Z[v], 0), i)
    tree.balance(); a = s * 1; img = np.ones((S_, S_, 4), np.float32)
    small = np.array([[rgb[skin[[f[1] for f in tree.find_n(((x / 128 * 2 - 1) * math.pi * .1, .50 - abs((y / 128 * 2) % 2 - 1) * .11, 0), 6)]]].mean(0) for x in range(128)] for y in range(128)])
    img[..., :3] = small.repeat(4, 0).repeat(4, 1)
    for ax in (0, 1): img[..., :3] = sum(np.roll(img[..., :3], k, ax) for k in range(-3, 4)) / 7
    pic = bpy.data.images.new('thigh_Color_' + name, S_, S_); pic.pixels.foreach_set(img.ravel()); pic.pack(); mat = bpy.data.materials.new('thigh_' + name); mat.use_nodes = True; tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = pic
    bs = next(x for x in mat.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); mat.node_tree.links.new(tex.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .7
    M = Vector((s, 1, 1)); hip, knee = (Vector([a * b for a, b in zip(v, M)]) for v in knees[s]); d = (knee - hip); L_ = d.length; d.normalize(); u = d.cross(Vector((0, 0, 1))).normalized(); w = u.cross(d); rows = 40; bm = bmesh.new(); lay = bm.loops.layers.uv.new('UVMap'); grid = []
    for j in range(rows + 1):
        t = j / rows; along = -.06 + (L_ + .06 + fat * .92) * t; end = max(0, (along - L_) / (fat * .92 + 1e-6)); r = fat * (1.10 - .24 * ramp(along, .0, L_)) * min(1, .5 + 5 * t) * math.sqrt(max(1 - end * end, .0004)); swell = 1 + .05 * math.sin(math.pi * min(t * 1.2, 1))
        grid.append([bm.verts.new(hip + d * along + (u * math.cos(2 * math.pi * i / R_) + w * math.sin(2 * math.pi * i / R_)) * r * swell) for i in range(R_)])
    for j in range(rows):
        for i in range(R_):
            f = bm.faces.new([grid[j][i], grid[j + 1][i], grid[j + 1][(i + 1) % R_], grid[j][(i + 1) % R_]]); f.smooth = True
            for l, (x, y) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[lay].uv = (x / R_, y / rows)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); d_ = bpy.data.meshes.new('thigh_' + name); bm.to_mesh(d_); bm.free(); d_.materials.append(mat); d_.transform(Matrix.Translation((0, 0, -SEAT))); t_ = bpy.data.objects.new('thigh_' + name, d_); bpy.context.scene.collection.objects.link(t_); thighs.append(t_)
T_ = sum(W.values()); np.savez(os.path.join(out, 'seated.npz'), co=new.astype(np.float32), **{k: (v / T_).astype(np.float32) for k, v in W.items()}, shoulder=np.array(S1) - (0, 0, SEAT), elbow=np.array(L1) - (0, 0, SEAT), wrist=np.array(goal) - (0, 0, SEAT), grip=np.array(GRIP) - (0, 0, SEAT))
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [o] + thighs]; bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'seated-high.glb'), export_format='GLB', use_selection=True); print('SEATED', new.min(0).round(2), new.max(0).round(2))
