"""Seat the rider: legs astride in short breeches, skirt fallen over thighs and saddle, both fists on the bone grip (T676).

    blender -b --factory-startup --python-exit-code 1 -P seat.py -- <rider-high.glb, T-pose> <swatches> <mount-metres.glb> <harness-high.glb> <out dir>

Writes seated-high.glb (front -Y, metres, 0 = the lowest point of the seat) and seated.npz: for each point its share in every bone of the rider, by which the
light model is weighted. He is 1.82 m tall in the T-pose. His own arms are short, so they are drawn out a little (LONGER) to reach past the belly, as in the approved sheet.
The shoulder plates turn as stiff iron, with a shoulder of skin under them. What Tripo never saw, his thighs, are the breeches of the approved sheet. The skirt is let fall by the
cloth solver over breeches, lizard and saddle, and the skirt of the high model follows that sheet.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from bake import _pixels
import put, bmesh
from mathutils.kdtree import KDTree
from PIL import Image
src, SW, MOUNT, HARNESS, out = sys.argv[sys.argv.index('--') + 1:][:5]; os.makedirs(out, exist_ok=True)
TALL, LONGER = 1.95, 1.17
J = dict(shoulder=(.300, .070, 1.400), elbow=(.530, .072, 1.390), wrist=(.765, .060, 1.392), hip=(.195, .040, .800), knee=(.255, .040, .475), waist=(0, .020, .930), neck=(0, .040, 1.490))
GRIP = Vector((.185, -.405, 1.030)); PITCH = 24                                                               # the left fist on the bar; hands tipped down
KNEE, SHIN = Vector((.86, -.40, -.42)).normalized(), Vector((.13, .06, -1)).normalized()
BELT, HEM, THIGH = .885, .50, .104; SEAT = .70

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix()
o.data.transform(ju.rot(-90, 'Z') @ Matrix.Scale(TALL, 4) @ m); o.name = 'rider'; ju.weld(o); me = o.data; co = ju.points(o); me.transform(Matrix.Translation((0, 0, -co[:, 2].min())))
thumb = lambda c: c.y < -.012 and c.x < .850
hands = {s: ju.bend_hand(o, s, thumb, wrist=.740, knuckle=.862, mid=.075, r=.026, slant=0, most=230, thumb=(0, 0), thumb_root=(.800, .010), cuts=(), start=(.770, .830)) for s in 'lr'}
co = ju.points(o)
def ease(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
for s in (1, -1):                                                                                            # the thumb closes round the bar; it turns little by little from its root, so that its skin does not tear
    w = ease(-co[:, 1], -.012, .036) * (co[:, 0] * s > .745) * (1 - ease(co[:, 0] * s, .832, .856)); root = np.array([s * .790, -.002, 1.385])
    for i in np.where(w > 0)[0]: q = Matrix.Rotation(math.radians(s * 34 * w[i]), 3, 'Z') @ (Matrix.Rotation(math.radians(36 * w[i]), 3, 'X') @ Vector(co[i] - root)); co[i] = root + np.array(q)
for v, c in zip(me.vertices, co): v.co = c
n = len(co); X, Y, Z = co.T; E = np.array([e.vertices[:] for e in me.edges]); deg = np.maximum(np.bincount(E.ravel(), minlength=n), 1)


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def around(f): return (np.bincount(E[:, 0], f[E[:, 1]], n) + np.bincount(E[:, 1], f[E[:, 0]], n)) / deg
def soften(f, times, where=None):
    for _ in range(times): g = .4 * f + .6 * around(f); f = g if where is None else np.where(where, g, f)
    return f


px = _pixels(next(i for i in bpy.data.images if 'olor' in i.name)); size = px.shape[0]; rgb = np.zeros((n, 3)); uv = np.array([l.uv for l in me.uv_layers[0].data]); loop = np.array([l.vertex_index for l in me.loops])
rgb[loop] = px[(uv[:, 1] * size).astype(int) % size, (uv[:, 0] * size).astype(int) % size, :3]; red = np.maximum(rgb[:, 0], .02); green = (rgb[:, 1] / red > .79) & (rgb[:, 2] / red < .72); grey = (rgb[:, 2] / red > .74) & (rgb.max(1) < .55)

# --- shares: arm, plate, leg, skirt, head
W = {}; side = np.where(X >= 0, 1, -1); A = abs(X)
arm = ramp(A, .275, .385) * ramp(Z, 1.10, 1.26); arm = np.maximum(ramp(A, .33, .47) * ramp(Z, .95, 1.10), arm) * (Z < 1.59)
plate = soften(((Z < 1.59) & (A > .15) & (A < .62) & (Z > 1.33) & grey).astype(float), 10) > .45


def pieces(mask):
    """The connected pieces of the points in mask, largest first."""
    to = np.arange(n); e = E[mask[E[:, 0]] & mask[E[:, 1]]]
    while True:
        lo = np.minimum(to[e[:, 0]], to[e[:, 1]]); new_ = to.copy(); np.minimum.at(new_, e[:, 0], lo); np.minimum.at(new_, e[:, 1], lo); new_ = new_[new_]
        if (new_ == to).all(): break
        to = new_
    ids, count = np.unique(to[mask], return_counts=True); return [np.where(mask & (to == i))[0] for i in ids[np.argsort(-count)]]


keep = np.zeros(n, bool)
for s in (1, -1):
    keep[pieces(plate & (side == s))[0]] = True
for hole in pieces(~keep)[1:]:                                                                               # nails and rust inside the plate are plate too
    if len(hole) < 3000 and Z[hole].min() > 1.33 and A[hole].min() > .15 and A[hole].max() < .44: keep[hole] = True
keep = soften(keep.astype(float), 16) > .5; whole = keep.copy(); keep[:] = False                                  # no torn slivers at the cut
for s in (1, -1): keep[pieces(whole & (side == s))[0]] = True
plate = keep.astype(float); print('plate', int(plate.sum()))
legs = (Z < HEM) & (A > .05) | (Z < .60) & green; legs = ((soften(legs.astype(float), 6) > .5) & (Z < .462)).astype(float)
skirt = (Z < BELT + .02) * (1 - legs)
R3 = lambda a, b: Vector(a).rotation_difference(Vector(b)).to_matrix()


def limb(p, a, r, b, k=1):
    """Turn p about a by r and carry a to b; k draws it out along the arm before the turn."""
    q = p - np.array(a); q = q * np.array([k, 1, 1]); return q @ np.array(r).T + np.array(b)


new = co.copy(); knees = {}; arms = {}
for s, name in ((1, 'l'), (-1, 'r')):
    M = np.array([s, 1, 1]); p = co * M; own = side == s                                                      # the right side is worked out as if it were the left
    S, L, H = (Vector(J[k]) for k in ('shoulder', 'elbow', 'wrist')); hand = Matrix.Rotation(math.radians(-90), 3, 'Z'); hand = Matrix.Rotation(math.radians(PITCH), 3, 'X') @ hand
    bar = Vector(hands[name]['at']); bar.x *= s; goal = GRIP - hand @ (bar - H); S1 = S + Vector((0, -.045, -.030)); a, b = (L - S).length * LONGER, (H - L).length * LONGER; d = goal - S1; far = d.length; assert far < a + b, (far, a + b)
    u = d / far; t = (a * a + far * far - b * b) / (2 * far); pole = Vector((.75, .35, -.55)); pole = (pole - u * pole.dot(u)).normalized(); L1 = S1 + u * t + pole * math.sqrt(a * a - t * t); print('arm', name, 'reach', round(far, 3), 'of', round(a + b, 3), 'elbow', [round(v, 2) for v in L1])
    up, low = R3((1, 0, 0), L1 - S1), None; low = Matrix.Rotation(0, 3, 'X'); fore = up.copy(); fore = R3(up @ Vector((1, 0, 0)), goal - L1) @ up
    P_up, P_low, P_hand = limb(p, S, up, S1, LONGER), limb(p, L, fore, L1, LONGER), limb(p, H, hand, goal)
    e, w = ramp(p[:, 0], J['elbow'][0] - .06, J['elbow'][0] + .06), ramp(p[:, 0], J['wrist'][0] - .05, J['wrist'][0] + .035)
    P_plate = limb(p, S, Matrix.Rotation(math.radians(21), 3, 'Y') @ Matrix.Rotation(math.radians(8), 3, 'X'), S1 + Vector((-.012, .016, .012)))
    P_arm = P_up * ((1 - e))[:, None] + (P_low * (1 - w)[:, None] + P_hand * w[:, None]) * e[:, None]; k = arm * own * (1 - plate); q = p + (P_arm - p) * k[:, None]; k2 = plate * own; q = q + (P_plate - q) * k2[:, None]
    W['upperarm_' + name] = k * (1 - e) + k2 * .4; W['lowerarm_' + name] = k * e * (1 - w); W['hand_' + name] = k * e * w
    # legs: thigh out and ahead, shin down
    T, C = Vector(J['hip']), Vector(J['knee']); C1 = T + KNEE * .335; r2 = R3((.12, .02, -1), SHIN); knees[s] = (T, C1); arms[s] = (S1, L1)
    P_leg = limb(p, C, r2, C1); q = q + (P_leg - q) * (legs * own)[:, None]; new = np.where(own[:, None], q * M, new)
# --- the pieces the picture hid: breeches to under the knee, and the shoulder under each plate
new[:, 2] -= SEAT; W['head'] = ramp(Z, 1.44, 1.53) * (1 - plate) * (1 - arm); W['pelvis'] = (1 - ramp(Z, .90, 1.02)) * (1 - W['head']); rest = 1 - sum(W.values()); W['chest'] = np.maximum(rest, 0)
S_ = 512; extra = []


def material(name, img):
    img = np.clip(img, 0, 1); S_ = len(img); pic = bpy.data.images.new(name + '_Color', S_, S_); pic.pixels.foreach_set(np.dstack([img, np.ones((S_, S_))]).astype(np.float32).ravel()); pic.pack(); mat = bpy.data.materials.new(name); mat.use_nodes = True; tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = pic
    bs = next(x for x in mat.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); mat.node_tree.links.new(tex.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .75; return mat


skin = np.where((legs > .5) & green & (Z > .36) & (Z < .46))[0]; tree = KDTree(len(skin)); ang = np.arctan2(co[skin, 1] - .05, co[skin, 0] * side[skin] - .25) * .1; [tree.insert((ang[i], Z[v], 0), i) for i, v in enumerate(skin)]; tree.balance()
small = np.array([[rgb[skin[[f[1] for f in tree.find_n(((x / 128 * 2 - 1) * math.pi * .1, .455 - abs((y / 64) % 2 - 1) * .08, 0), 8)]]].mean(0) for x in range(128)] for y in range(128)]); near_rim = (arm > .5) & (plate < .5) & green & (A > .36) & (A < .52); tone = np.median(rgb[near_rim], 0); print('skin of the leg', small.mean((0, 1)).round(3), 'of the arm', tone.round(3)); small = small * .55 / small.mean((0, 1)) * tone + .45 * tone; SKIN = material('skin', np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((S_, S_), Image.BICUBIC), float) / 255)
k_ = 2048 / 1932; cut = Image.open(os.path.join(SW, 'front.png')).convert('RGB').crop([round(v * k_) for v in (1140, 1060, 1285, 1290)]).resize((S_ // 2, S_ // 2), Image.LANCZOS); q = np.asarray(cut, float) / 255; q = np.concatenate([q, q[:, ::-1]], 1); HIDE = material('hide', np.concatenate([q, q[::-1]], 0) * .92)


jerkin = np.median(rgb[(Y > .10) & (Z > 1.15) & (Z < 1.4) & (A < .2) & ~grey], 0); q = np.concatenate([q, q[::-1]], 0); shade = q.mean(2, keepdims=True) / q.mean(); YOKE = material('yoke', jerkin * np.clip(.35 + .65 * shade, .72, 1.25))      # its light and dark only: the cutting has green stains


own_side = lambda s: side == s
def sleeve(name, line, mat, bone, folds=0., open_end=False):
    """A tube along points (place, radius); ends round, or as an open cuff with a thickness."""
    P = np.array([p for p, _ in line], float); r = np.array([v for _, v in line], float); t = np.linspace(0, len(P) - 1, 64); i = np.minimum(t.astype(int), len(P) - 2); f = (t - i)[:, None]; P = P[i] * (1 - f) + P[i + 1] * f; r = np.interp(t, np.arange(len(r)), r)
    for _ in range(22): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; u = np.cross(D[0], [0, 1, 0]); u /= np.linalg.norm(u); rings = []; long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n_ = 72; bm = bmesh.new(); lay = bm.loops.layers.uv.new('UVMap')
    def ring(c, d, u, rad, cuff=0):
        w = np.cross(d, u); return [bm.verts.new(c + (u * math.cos(a) + w * math.sin(a)) * rad * (1 + folds * (math.sin(5 * a + 9 * rad * 8) * .5 + math.sin(3 * a + long[j] * 40) * .5)) + d * cuff * (.5 * math.sin(4 * a + 1) + .5 * math.sin(9 * a))) for a in np.arange(n_) * 2 * math.pi / n_]
    for j in range(64):
        u = u - D[j] * (u @ D[j]); u /= np.linalg.norm(u); cap = lambda x: math.sqrt(max(1 - (1 - min(x / r[j], 1)) ** 2, .0004)); rad = r[j] * cap(long[j] + 1e-4) * (1 if open_end else cap(long[-1] - long[j] + 1e-4)); rings.append(ring(P[j], D[j], u, rad, .012 * (j > 60) if open_end else 0))
    if open_end: rings.append(ring(P[-1] - D[-1] * .004, D[-1], u, r[-1] - .012, .012)); rings.append(ring(P[-1] - D[-1] * .05, D[-1], u, r[-1] - .016)); long = np.r_[long, long[-1] + .012, long[-1] + .06]
    for j in range(len(rings) - 1):
        for i in range(n_):
            f = bm.faces.new([rings[j][i], rings[j + 1][i], rings[j + 1][(i + 1) % n_], rings[j][(i + 1) % n_]]); f.smooth = True
            for l, (x, y) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[lay].uv = (x / n_, long[y] / .5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); d_ = bpy.data.meshes.new(name); bm.to_mesh(d_); bm.free(); d_.materials.append(mat); d_.transform(Matrix.Translation((0, 0, -SEAT))); q = bpy.data.objects.new(name, d_); bpy.context.scene.collection.objects.link(q); extra.append((q, bone)); return q


mir = lambda v, s: np.array([v[0] * s, v[1], v[2]]); breeches = []
for s, name in ((1, 'l'), (-1, 'r')):
    T, C1 = (Vector(v) for v in knees[s]); down = C1 + SHIN * .135; breeches.append(sleeve('breeches_' + name, [(mir(T - KNEE * .10, s), .118), (mir(T + KNEE * .10, s), .122), (mir(C1 - KNEE * .06, s), .126), (mir(C1 + SHIN * .035 + Vector((0, .010, 0)), s), .138), (mir(down + Vector((0, .022, 0)), s), .146)], HIDE, 'pelvis', .035, True))
    a, b = (Vector(v) for v in arms[s]); a = a + Vector((-.02, .010, -.005)); sleeve('shoulder_' + name, [(mir(a - (b - a) * .15 + Vector((-.02, .035, 0)), s), .104), (mir(a + (b - a) * .3 + Vector((0, .016, 0)), s), .103), (mir(a + (b - a) * .70, s), .056)], SKIN, 'upperarm_' + name)
    sleeve('yoke_' + name, [((s * .055, .055, 1.440), .085), ((s * .15, .075, 1.445), .108), ((s * .25, .080, 1.375), .112), ((s * .27, .080, 1.30), .100)], YOKE, 'chest')
    for part_ in (0, 1, 2):                                                                                 # his flank under the arm, just inside the jerkin: what was drawn along with the arm leaves no hole
        line = []
        for z, less in ((1.36, .003), (1.26, .003), (1.17, .006), (1.08, .014), (.99, .034)) if part_ != 1 else ((1.31, .004), (1.22, .004), (1.13, .004), (1.04, .004), (.96, .004)):
            at_ = (arm < .02) & (plate < .5) & own_side(s) & (abs(Z - z) < .02) & (A > .10); w = np.percentile(A[at_], 98) - less; y0, y1 = np.percentile(Y[at_ & (A > w - .07)], (2, 98)) + np.array([less, -less]); r = min(.5 * (y1 - y0), .100 if part_ != 1 else .155); line.append(((s * (w - r), (y0 + r, (y0 + y1) / 2, y1 - r)[part_], z), r))
        sleeve('flank%d_' % part_ + name, line, YOKE, 'chest')
    sleeve('blade_' + name, [((s * .15, .140, 1.43), .070), ((s * .25, .160, 1.36), .088), ((s * .33, .125, 1.25), .080)], SKIN, 'chest')

# --- the skirt: a plain sheet falls over breeches, lizard and saddle, and the skirt of the high model follows it
NU, NV, LONG_ = 128, 24, .385; mid = np.array([0, .02]); r = np.hypot(X - mid[0], Y - mid[1]); phi = np.arctan2(X - mid[0], -(Y - mid[1])); fu = (phi / (2 * math.pi)) % 1 * 72; below = (Z < BELT + .02) & (legs < .5); zi = np.clip(((BELT + .02 - Z) / .41 * 20).astype(int), 0, 19); outer = np.zeros((72, 20))
for i in range(72):
    for j in range(20): v = r[below & (fu.astype(int) == i) & (zi == j)]; outer[i, j] = np.percentile(v, 85) if len(v) > 3 else 0
for j in range(1, 20): outer[:, j] = np.where(outer[:, j] < outer[:, j - 1] * .97, outer[:, j - 1], outer[:, j])
for _ in range(3): outer = (np.roll(outer, 1, 0) + 2 * outer + np.roll(outer, -1, 0)) / 4
r0 = outer[fu.astype(int) % 72, zi]; skirt = below & (Z < BELT) & (r > r0 - .055) & ~(green & (Z < .62)); lost = below & (Z < BELT - .02) & ~skirt; ring = outer[:, 1]; print('skirt', int(skirt.sum()), 'inside dropped', int(lost.sum()))
sheet = bpy.data.meshes.new('sheet'); V = []; F_ = []
for j in range(NV):
    for i in range(NU): a = 2 * math.pi * i / NU; q = np.interp(i / NU * 72, np.arange(73), np.r_[ring, ring[0]]); s_ = LONG_ * j / (NV - 1); th = math.radians(80 - 22 * math.cos(a) ** 2 * (math.cos(a) < 0)); g = min(s_, .03); rr = q + (s_ - g) * math.sin(th) + g * .2; V.append((mid[0] + rr * math.sin(a), mid[1] - rr * math.cos(a), BELT - SEAT - g - (s_ - g) * math.cos(th)))
F_ = [(j * NU + i, (j + 1) * NU + i, (j + 1) * NU + (i + 1) % NU, j * NU + (i + 1) % NU) for j in range(NV - 1) for i in range(NU)]; sheet.from_pydata(V, [], F_); cl = bpy.data.objects.new('sheet', sheet); sc = bpy.context.scene; sc.collection.objects.link(cl); g = cl.vertex_groups.new(name='pin'); g.add(list(range(2 * NU)), 1, 'ADD'); start = np.array(V)
back = put.PLACE['seated-high'].inverted(); solid = []
for f in (MOUNT, HARNESS):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); q = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); w = back @ q.matrix_world; q.parent = None; q.matrix_world = Matrix(); q.data.transform(w); solid.append(q)
    if len(q.data.polygons) > 60000: bpy.context.view_layer.objects.active = q; d = q.modifiers.new('d', 'DECIMATE'); d.ratio = 40000 / len(q.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
for q in solid + breeches: c = q.modifiers.new('c', 'COLLISION'); q.collision.thickness_outer = .006; q.collision.cloth_friction = 12; q.collision.use_culling = False
c = cl.modifiers.new('cloth', 'CLOTH'); t = c.settings; t.quality = 10; t.mass = .5; t.tension_stiffness = t.compression_stiffness = 12; t.shear_stiffness = 4; t.bending_stiffness = 1.2; t.vertex_group_mass = 'pin'; t.air_damping = 3; c.collision_settings.distance_min = .010; c.collision_settings.collision_quality = 4; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .008
sc.frame_start, sc.frame_end = 1, 70; c.point_cache.frame_start, c.point_cache.frame_end = 1, 70
for f in range(1, 71): sc.frame_set(f); dep = bpy.context.evaluated_depsgraph_get(); dep.update()
G_ = np.array([v.co for v in cl.evaluated_get(dep).data.vertices]).reshape(NV, NU, 3); print('cloth fell', np.abs(G_.reshape(-1, 3) - start).max().round(2), 'lowest', G_[..., 2].min().round(2)); assert np.isfinite(G_).all()
for _ in range(2): G_[1:-1] = (G_[:-2] + 2 * G_[1:-1] + G_[2:]) / 4; G_ = (np.roll(G_, 1, 1) + 2 * G_ + np.roll(G_, -1, 1)) / 4
[bpy.data.objects.remove(q) for q in solid + [cl]]; du, dv = np.roll(G_, -1, 1) - np.roll(G_, 1, 1), np.gradient(G_, axis=0); N_ = np.cross(dv, du); N_ /= np.linalg.norm(N_, axis=2, keepdims=True); N_ *= np.sign((N_[2, :, :2] * np.stack([np.sin(2 * math.pi * np.arange(NU) / NU), -np.cos(2 * math.pi * np.arange(NU) / NU)], 1)).sum())
fu2, fv = (phi / (2 * math.pi)) % 1 * NU, np.clip((BELT - Z) / LONG_, 0, 1) * (NV - 1); i, j = fu2.astype(int) % NU, np.minimum(fv.astype(int), NV - 2); a, b = (fu2 % 1)[:, None], (fv - j)[:, None]; at = lambda M: (M[j, i] * (1 - a) + M[j, (i + 1) % NU] * a) * (1 - b) + (M[j + 1, i] * (1 - a) + M[j + 1, (i + 1) % NU] * a) * b
fallen = at(G_) + at(N_) * (np.clip(r - r0, -.02, .03) + .008)[:, None]; k = skirt * ramp(BELT - Z, 0, .03); new = new + (fallen - new) * k[:, None]
for key in W: W[key] = np.where(skirt, 1. if key == 'pelvis' else 0., W[key])
for v, c in zip(me.vertices, new): v.co = c
cls = plate * 1 + (legs > .5) * 2 + skirt * 4; lost |= (cls == 0) & (Z > 1.15) & (Z < 1.52) & (A > .07) & (soften((cls == 0).astype(float), 16) < .5); free = ~(skirt | (abs(Z - BELT) < .05)); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
hard = lambda x, y: x != y and not {x, y} <= {0, 4}                                                          # skirt and belt stay one
gone = [f for f in bm.faces if any(lost[v.index] for v in f.verts) or len({cls[v.index] for v in f.verts} - ({4} if 0 in {cls[v.index] for v in f.verts} else set())) > 1]; long_ = {e for e in bm.edges if not skirt[e.verts[0].index] and arm[e.verts[0].index] < .02 and e.calc_length() > max(.024, 5 * float(np.linalg.norm(co[e.verts[0].index] - co[e.verts[1].index])))}; gone = list(set(gone) | {f for e in long_ for f in e.link_faces}); print('drawn out', len(long_)); bmesh.ops.delete(bm, geom=gone, context='FACES_ONLY'); seen = set(); crumbs = []
for v in bm.verts:                                                                                          # crumbs left by the cut
    if v in seen: continue
    part, todo = {v}, [v]
    while todo:
        for e in todo.pop().link_edges:
            for x in e.verts:
                if x not in part: part.add(x); todo.append(x)
    seen |= part
    if len(part) < 1500: crumbs += [f for f in bm.faces if f.verts[0] in part] if len(part) > 2 else []
bmesh.ops.delete(bm, geom=list(set(crumbs)), context='FACES_ONLY')
from mathutils.bvhtree import BVHTree
added, used = [], set(); light_ = rgb @ [.3, .6, .1]; pure = soften((green & (light_ / (tone @ [.3, .6, .1]) > .84)).astype(float), 3) > .85          # bare skin, without the painted shadows of plate and creases
for q, bone in extra:                                                                                       # the skin of the arm ends under the plate: its edge sinks into the shoulder, without a step
    if not q.name.startswith('shoulder_'): continue
    sd = 1 if q.name.endswith('_l') else -1; ball = BVHTree.FromPolygons([v.co for v in q.data.vertices], [p.vertices[:] for p in q.data.polygons]); here = {v for v in bm.verts if cls[v.index] == 0 and arm[v.index] > .02 and side[v.index] == sd and v.link_faces}
    far = {v: 0. for v in here if any(len(e.link_faces) == 1 for e in v.link_edges)}; todo = sorted(far, key=far.get)
    while todo:
        nxt = []
        for v in todo:
            for e in v.link_edges:
                x = e.other_vert(v); d = far[v] + e.calc_length()
                if x in here and d < .120 and d < far.get(x, 9): far[x] = d; nxt.append(x)
        todo = nxt
    for v, d in far.items():
        c, nn, _, dist = ball.find_nearest(v.co)
        if dist < .09 and d < .085: t = 1 - d / .085; t = t * t * (3 - 2 * t); v.co = v.co.lerp(c - nn * .002 * (1 if d < .01 else 0), t)
    # one skin: arm, shoulder and blade become one closed solid, smoothed where they meet. It is what is seen up to 7 cm below the cut; there it lies on the painted arm, with the same colours
    mine = [f for f in bm.faces if all(v in here for v in f.verts)]; ix = {v: i for i, v in enumerate({v for f in mine for v in f.verts})}; b2 = bmesh.new(); vv = [b2.verts.new(v.co) for v in ix]; [b2.faces.new([vv[ix[v]] for v in f.verts]) for f in mine]
    bmesh.ops.holes_fill(b2, edges=[e for e in b2.edges if e.is_boundary], sides=0); blade = next(z for z, _ in extra if z.name == q.name.replace('shoulder', 'blade'))
    for z in (q, blade): b2.from_mesh(z.data)
    d_ = bpy.data.meshes.new('one'); b2.to_mesh(d_); b2.free(); one = bpy.data.objects.new(q.name.replace('shoulder', 'skin'), d_); bpy.context.scene.collection.objects.link(one); bpy.context.view_layer.objects.active = one; r_ = one.modifiers.new('r', 'REMESH'); r_.mode = 'VOXEL'; r_.voxel_size = .004; bpy.ops.object.modifier_apply(modifier='r')
    armt = BVHTree.FromPolygons([v.co for v in ix], [[ix[v] for v in f.verts] for f in mine]); trees = [armt] + [BVHTree.FromPolygons([v.co for v in z.data.vertices], [p.vertices[:] for p in z.data.polygons]) for z in (q, blade)]
    paint = [v for v in ix if v.index < n and far.get(v, 1) > .022 and pure[v.index]]; pt = KDTree(len(paint)); [pt.insert(v.co, i) for i, v in enumerate(paint)]; pt.balance(); reach = KDTree(len(ix)); [reach.insert(v.co, i) for i, v in enumerate(ix)]; reach.balance(); fars = [far.get(v, 1) for v in ix]
    a0, b0 = (Vector((v[0] * sd, v[1], v[2] - SEAT)) for v in arms[sd]); u = (b0 - a0).normalized(); s0 = float(np.median([(v.co - a0).dot(u) for v, d in far.items() if d < .001])) + .025; end = .475; tpose, low = [A[v.index] for v in ix], [Z[v.index] for v in ix]; along = lambda c: tpose[reach.find(c)[1]]          # along the arm as it was in the T-pose: under the arm the skin of his side goes with it
    b2 = bmesh.new(); b2.from_mesh(one.data); bmesh.ops.delete(b2, geom=[v for v in b2.verts if along(v.co) > end + .030 or low[reach.find(v.co)[1]] < 1.26], context='VERTS'); meet = [v for v in b2.verts if sorted(t.find_nearest(v.co)[3] for t in trees)[1] < .036]; print('meet', len(meet), 'of', len(b2.verts))
    for _ in range(60): bmesh.ops.smooth_vert(b2, verts=meet, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    b2.verts.ensure_lookup_table(); hue = np.zeros((len(b2.verts), 3)); own_w = np.zeros(len(b2.verts)); free_ = np.zeros(len(b2.verts)); ids = [v.index for v in ix]
    for i, v in enumerate(b2.verts):
        t = (v.co - a0).dot(u); on = armt.find_nearest(v.co)[3] < .006 and fars[reach.find(v.co)[1]] > .022; c = v.co if on or t > s0 else v.co + u * (s0 + abs((s0 - t + .09) % .18 - .09) - t)       # above the cut the painted skin goes on, mirrored
        hits = pt.find_n(c, 5); k = np.array([1 / (h[2] + .002) for h in hits]); hue[i] = (rgb[[paint[h[1]].index for h in hits]] * k[:, None]).sum(0) / k.sum(); real = ramp(along(v.co), end - .045, end - .005) * on       # near its end exactly what is painted there
        if real > 0: hits = reach.find_n(v.co, 4); hue[i] = hue[i] * (1 - real) + rgb[[ids[h[1]] for h in hits]].mean(0) * real
        free_[i] = 1 - real; da, db = min(trees[0].find_nearest(v.co)[3], trees[1].find_nearest(v.co)[3]), trees[2].find_nearest(v.co)[3]; own_w[i] = (db + .004) / (da + db + .008)
    e2 = np.array([[x.index for x in e.verts] for e in b2.edges]); dg = np.maximum(np.bincount(e2.ravel(), minlength=len(hue)), 1)[:, None]
    def even(f): g = np.zeros_like(f); np.add.at(g, e2[:, 0], f[e2[:, 1]]); np.add.at(g, e2[:, 1], f[e2[:, 0]]); return .4 * f + .6 * g / dg
    raw = hue
    for _ in range(8): hue = even(hue)
    hue = raw + (hue - raw) * free_[:, None]; own_w = own_w[:, None]
    for _ in range(25): own_w = even(own_w)
    # each face has 4 x 4 texels of its own, between the colours of its corners
    b2.faces.ensure_lookup_table(); many = math.ceil(math.sqrt(len(b2.faces))); S_ = 4 * many; img = np.zeros((S_, S_, 3)); lay = b2.loops.layers.uv.verify(); g4 = np.linspace(0, 1, 4)
    for i, f in enumerate(b2.faces):
        y, x = divmod(i, many); f.smooth = True; c = hue[[l.vert.index for l in f.loops]]; c = c if len(c) == 4 else np.array([c[0], c[1], c[2], c[2]]); w = [(1 - g4)[None] * (1 - g4)[:, None], g4[None] * (1 - g4)[:, None], g4[None] * g4[:, None], (1 - g4)[None] * g4[:, None]]; img[y * 4:y * 4 + 4, x * 4:x * 4 + 4] = sum(w[k][..., None] * c[k] for k in range(4))
        for l, (a_, b_) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[lay].uv = ((x * 4 + .5 + 3 * a_) / S_, (y * 4 + .5 + 3 * b_) / S_)
    b2.to_mesh(one.data); one.data.materials.clear(); one.data.materials.append(material(one.name, img)); under = BVHTree.FromBMesh(b2); b2.free(); arm_name = 'upperarm_' + q.name[-1]; added.append((one, {arm_name: own_w[:, 0], 'chest': 1 - own_w[:, 0]})); used |= {q.name, blade.name}
    covered = {v for v in here if A[v.index] < end}; near_f = {f for v in covered for f in v.link_faces}; bmesh.ops.delete(bm, geom=[f for f in near_f if all(v in covered for v in f.verts) or any(v not in here for v in f.verts)], context='FACES_ONLY')
    for v in list(here):                                                                                    # the edge of the painted arm lies on it
        if v.is_valid and v.link_faces and A[v.index] < end + .04:
            f, nn, _, dist = under.find_nearest(v.co)
            if dist < .02: t = ramp(A[v.index], end + .010, end + .034); v.co = v.co.lerp(f + nn * .0008, 1 - t)
def core():
    """Skin inside each arm and under the armpit, a little under what is seen: whatever stays open there shows skin, not a hole."""
    made = []
    for s, name in ((1, 'l'), (-1, 'r')):
        a, b = (np.array(v) for v in arms[s]); c = np.array(goal) if s == 1 else np.array(goal); own = np.array([v.co for v in bm.verts if v.link_faces and v.index < n and cls[v.index] == 0 and arm[v.index] > .5 and side[v.index] == s]); own = own * [s, 1, 1] + [0, 0, SEAT]; line = []
        skins = [np.array([v.co for v in z.data.vertices]) * [s, 1, 1] + [0, 0, SEAT] for z, _ in added if z.name == 'skin_' + name]; own = np.concatenate([own] + skins)
        for p0, p1, ts in ((a, b, (.30, .50, .72)), (b, c, (.28, .45))):
            u = (p1 - p0) / np.linalg.norm(p1 - p0)
            for t in ts:
                p = p0 + (p1 - p0) * t; near = own[abs((own - p) @ u) < .012]; q = near - p; q = q - np.outer(q @ u, u); d = np.linalg.norm(q, axis=1); q = q[d < .16]; e1 = np.cross(u, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); x, y = q @ e1, q @ e2
                m = np.array([(np.percentile(x, 3) + np.percentile(x, 97)) / 2, (np.percentile(y, 3) + np.percentile(y, 97)) / 2]) if len(q) > 40 else np.zeros(2); r = np.percentile(np.hypot(x - m[0], y - m[1]), 12) - .004 if len(q) > 40 else .05; line.append((p + e1 * m[0] + e2 * m[1], max(r, .03))); print('core', name, round(t, 2), len(q), m.round(3), round(float(r), 3))
        made.append((sleeve('core_' + name, [(mir(p, s), r) for p, r in line], SKIN, 'upperarm_' + name), None)); extra.pop(); q = made[-1][0]; v = np.array([v.co for v in q.data.vertices]) * [s, 1, 1] + [0, 0, SEAT]; u = (b - a) / np.linalg.norm(b - a); f = (np.array(goal) - b); f /= np.linalg.norm(f); k = ramp((v - b) @ (u + f), -.06, .06); made[-1] = (q, {'upperarm_' + name: 1 - k, 'lowerarm_' + name: k})
        p, r = line[0]; made.append((sleeve('pit_' + name, [((s * .235, .110, 1.33), .085), ((s * .280, .100, 1.295), .068), (mir(p * .6 + np.array([.280, .100, 1.295]) * .4, s), .064), (mir(p, s), min(r, .066))], SKIN, 'chest'), None)); extra.pop(); q = made[-1][0]; v = np.array([v.co for v in q.data.vertices]) * [s, 1, 1] + [0, 0, SEAT]; k = ramp((v - np.array([.27, .1, 1.29])) @ ((p - np.array([.27, .1, 1.29])) / np.linalg.norm(p - np.array([.27, .1, 1.29]))) , .0, .10); made[-1] = (q, {'chest': 1 - k, 'upperarm_' + name: k})
    return made


added += core()
gone = [z for z, _ in extra if z.name in used]; extra = [(z, b) for z, b in extra if z.name not in used] + added; [bpy.data.objects.remove(z) for z in gone]
stain = (soften((rgb[:, 1] > .84 * red).astype(float), 4) > .10) & (cls == 0) & (Z > 1.0) & (Z < 1.32) & (A > .20) & (arm < .30); me.materials.append(YOKE); lay = bm.loops.layers.uv.active; marked = [f for f in bm.faces if f.material_index == 0 and any(v.index < n and stain[v.index] for v in f.verts)]; print('stain', len(marked))
for f in marked:                                                                                            # green that was painted on the jerkin under his arm becomes leather
    f.material_index = len(me.materials) - 1
    for l in f.loops: l[lay].uv = (l.vert.co.y / .45, l.vert.co.z / .45)
rim = {v: [e.other_vert(v) for e in v.link_edges if len(e.link_faces) == 1] for v in bm.verts if cls[v.index] == 1 or cls[v.index] == 0 and arm[v.index] < .02 and 1.15 < Z[v.index] < 1.52}; rim = {v: q for v, q in rim.items() if len(q) == 2}
for i in range(40):                                                                                         # the cut edge of the iron is even, and iron has a thickness
    move = {v: (q[0].co + q[1].co) / 2 - v.co for v, q in rim.items()}
    for v, d in move.items(): v.co += d * (.5 if i % 2 == 0 else -.48)
bm.normal_update(); iron = [f for f in bm.faces if all(cls[v.index] == 1 for v in f.verts)]; bmesh.ops.solidify(bm, geom=iron, thickness=.013); bm.verts.index_update(); bm.verts.ensure_lookup_table(); near_ = KDTree(len(iron) * 4); old_ = {v for v in bm.verts if v.index < n and cls[v.index] == 1 and v.link_faces}; [near_.insert(v.co, v.index) for v in old_]; near_.balance()
for v in bm.verts:                                                                                          # at sharp corners the thickness shoots out: hold it
    if v.index >= n:
        c, _, d = near_.find(v.co)
        if d > .015: v.co = c + (v.co - c) * (.013 / d)
bm.to_mesh(me); bm.free()
now = np.array([v.co for v in me.vertices]); own_ = KDTree(n); [own_.insert(c, i) for i, c in enumerate(new)]; own_.balance(); from_ = np.array([own_.find(c)[1] for c in now]); T_ = sum(W.values()); C_ = [now]; WW = {k: [(v / T_)[from_]] for k, v in W.items()}
for q, bone in extra:
    c = np.array([v.co for v in q.data.vertices]); C_.append(c); [WW[k].append(bone.get(k, np.zeros(len(c))) if isinstance(bone, dict) else np.full(len(c), float(k == bone))) for k in WW]
np.savez(os.path.join(out, 'seated.npz'), co=np.concatenate(C_).astype(np.float32), **{k: np.concatenate(v).astype(np.float32) for k, v in WW.items()}, shoulder=np.array(S1) - (0, 0, SEAT), elbow=np.array(L1) - (0, 0, SEAT), wrist=np.array(goal) - (0, 0, SEAT), grip=np.array(GRIP) - (0, 0, SEAT))
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
me.update(); bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [o] + [q for q, _ in extra]]; bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'seated-high.glb'), export_format='GLB', use_selection=True); print('SEATED', new.min(0).round(2), new.max(0).round(2))
