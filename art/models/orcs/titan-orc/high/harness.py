"""Harness of the lizard, laid on its own skin: saddle cloth, two loops at the neck with cheek straps, a girth, six iron sheets with nails; and the bone grip (T676).

    blender -b --factory-startup --python-exit-code 1 -P harness.py -- <mount-metres.glb> <swatches> <harness.glb> <grip.glb>

Iron, leather, hide and bone are cut from the rider (swatch.py), so that beast and rider wear the same things. Metres, front -Y.
"""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageFilter
src, sw, out, out_grip = sys.argv[sys.argv.index('--') + 1:][:4]; random.seed(676); rnd = np.random.default_rng(676)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); beast = next(x for x in bpy.data.objects if x.type == 'MESH')
dep = bpy.context.evaluated_depsgraph_get(); skin = BVHTree.FromObject(beast, dep); assert beast.matrix_world == Matrix.Identity(4), beast.matrix_world

# --- one picture, four fields of 1024: iron, leather, hide, bone; each is a cutting laid mirrored side by side, with coarse stains over it so that nothing repeats
F = 1024; front = Image.open(os.path.join(sw, 'front.png')).convert('RGB'); k = 2048 / 1932
CUT = dict(iron=((645, 432, 738, 496), 2, .80), leather=((1000, 917, 1240, 950), 4, .95), hide=((700, 725, 850, 835), 2, .72), bone=((735, 262, 865, 308), 2, .80)); CELL = dict(iron=(0, 0), leather=(1, 0), hide=(0, 1), bone=(1, 1)); sheet = Image.new('RGB', (2 * F, 2 * F))
def cloud(cells): return np.array(Image.fromarray((rnd.random((cells, cells)) * 255).astype(np.uint8)).resize((F, F), Image.BICUBIC), float) / 255
for n, (box, times, light) in CUT.items():
    c = front.crop([round(v * k) for v in box]); c = c.resize((F // times, max(1, round(F // times * c.height / c.width))), Image.LANCZOS); a = np.array(c, float); row = np.concatenate([a, a[:, ::-1]], 1); t = np.concatenate([row, row[::-1]], 0); t = np.tile(t, (F // t.shape[0] + 1, F // t.shape[1] + 1, 1))[:F, :F]
    s = .55 * cloud(7) + .3 * cloud(24) + .15 * cloud(90); t = t * light * (.74 + .52 * s)[..., None]
    if n == 'iron': r = np.clip(cloud(11) * .6 + cloud(60) * .4 - .62, 0, 1)[..., None] * 3; t = t * (1 - r) + np.array([104, 66, 42.]) * r
    sheet.paste(Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)), (CELL[n][0] * F, CELL[n][1] * F))
img = bpy.data.images.new('harness_Color', 2 * F, 2 * F); img.pixels.foreach_set((np.dstack([np.array(sheet, np.float32)[::-1] / 255, np.ones((2 * F, 2 * F), np.float32)])).ravel()); img.pack()
mats = {}
for n, metal, rough in (('iron', .45, .55), ('leather', 0, .75), ('hide', 0, .85), ('bone', 0, .6)):
    m = mats[n] = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
dark = bpy.data.images.new('rim_Color', 2 * F, 2 * F); dark.pixels.foreach_set((np.dstack([np.array(sheet, np.float32)[::-1] / 255 * .62, np.ones((2 * F, 2 * F), np.float32)])).ravel()); dark.pack()      # the worn dark edge of the iron, so that each sheet is told from the stone and the next one
m = mats['rim'] = mats['iron'].copy(); m.name = 'rim'; next(x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE').image = dark; CELL['rim'] = CELL['iron']; order = list(mats)


class Piece:
    def __init__(self, name): self.name, self.bm = name, bmesh.new(); self.lay = self.bm.loops.layers.uv.new('UVMap')
    def face(self, vs, uv, kind):
        f = self.bm.faces.new(vs); f.smooth = True; f.material_index = order.index(kind); cx, cy = CELL[kind]
        for l, (u, v) in zip(f.loops, uv): u, v = (abs((t + 1) % 2 - 1) * .98 + .01 for t in (u, v)); l[self.lay].uv = ((cx + u) / 2, 1 - (cy + v) / 2)
    def sheet(self, P, N, thick, kind, keep=None, size=1.0, at=(0, 0), edge=False):
        """A grid of points P[i][j] with normals N becomes a sheet of that thickness; keep(i, j) leaves out faces, which gives ragged hems. size: metres of one field."""
        a, b = P.shape[:2]; base = kind; off = np.array(at); du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, b // 2], axis=0), axis=1))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[a // 2], axis=0), axis=1))]; top = {}; low = {}; ok = [[keep is None or keep(i, j) for j in range(b - 1)] for i in range(a - 1)]
        q = lambda i, j: ((du[i]) / size + off[0], dv[j] / size + off[1])
        def v(d, i, j, h):
            if (i, j) not in d: d[i, j] = self.bm.verts.new(P[i, j] + N[i, j] * h)
            return d[i, j]
        for i in range(a - 1):
            for j in range(b - 1):
                if not ok[i][j]: continue
                c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; kind = 'rim' if edge and (min(i, a - 2 - i) < 1 or min(j, b - 2 - j) < 1) else base; self.face([v(top, *x, thick) for x in c], [q(*x) for x in c], kind); self.face([v(low, *x, 0) for x in c[::-1]], [q(*x) for x in c[::-1]], kind)
                for (x, y), (s, t) in zip(zip(c, c[1:] + c[:1]), ((0, -1), (1, 0), (0, 1), (-1, 0))):
                    if not (0 <= i + s < a - 1 and 0 <= j + t < b - 1 and ok[i + s][j + t]): self.face([v(top, *y, thick), v(top, *x, thick), v(low, *x, 0), v(low, *y, 0)], [q(*y), q(*x), q(*x), q(*y)], kind)
    def nail(self, p, n, r, kind='iron'):
        n = Vector(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); p = Vector(p); rows = [[self.bm.verts.new(p + (u * math.cos(t) + w * math.sin(t)) * r * math.cos(h) + n * r * .75 * math.sin(h)) for t in np.arange(12) * math.pi / 6] for h in (0, .5, 1.0)]; tip = self.bm.verts.new(p + n * r * .75); uv0 = (random.random() * .9, random.random() * .9)
        for a, b in zip(rows, rows[1:]):
            for i in range(12): self.face([a[i], a[(i + 1) % 12], b[(i + 1) % 12], b[i]], [uv0, (uv0[0] + .01, uv0[1]), (uv0[0] + .01, uv0[1] + .01), uv0], kind)
        for i in range(12): self.face([rows[-1][i], rows[-1][(i + 1) % 12], tip], [uv0, (uv0[0] + .01, uv0[1]), uv0], kind)
    def done(self):
        # The bake passes through faces that look inward, so all look out.
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces); self.bm.normal_update(); d = bpy.data.meshes.new(self.name); self.bm.to_mesh(d); [d.materials.append(mats[n]) for n in order]; o = bpy.data.objects.new(self.name, d); bpy.context.scene.collection.objects.link(o); return o


def radius(y, a, tilt=0, mid=.50, most=9, zmin=0):
    """How far the skin is from the axis x 0, z mid, in the direction a (0 = up, 90 = his left), at the plane y + tilt * height."""
    d = Vector((math.sin(a), tilt * math.cos(a), math.cos(a))); reach = most; o = Vector((0, y, mid)) + d * reach; hit = skin.ray_cast(o, -d, reach); return (reach - hit[3]) if hit[0] else .1
def smooth(R, times, up=2):
    """No strap dives into a crack: the largest of the neighbours, then even."""
    for ax in range(R.ndim): R = np.max([np.roll(R, k, ax) if ax == 0 else np.take(R, np.clip(np.arange(R.shape[ax]) + k, 0, R.shape[ax] - 1), ax) for k in range(-up, up + 1)], 0)
    for _ in range(times): R = (np.roll(R, 1, 0) + np.roll(R, -1, 0) + 2 * R) / 4
    return R
def normals(P): n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n /= np.linalg.norm(n, axis=2, keepdims=True); return n


h = Piece('harness'); nails = []
def loop(y, wide, tilt, most, up=.010, mid=.50, spin=0):
    A = np.linspace(0, 2 * math.pi, 145)[:-1]; W_ = np.linspace(-wide / 2, wide / 2, 5); R = np.array([[radius(y + w, a, tilt, mid, most(a)) for w in W_] for a in A]); low = ramp(-np.cos(A), .35, .85)[:, None]; R = (smooth(R, 5, 3) * .5 + smooth(R, 5, 3).max(1, keepdims=True) * .5 + up) * (1 - low) + (np.median(R, 1, keepdims=True) - .004) * low; R = smooth(R, 3, 0)
    P = np.array([[(math.sin(a) * R[i, j], y + w + tilt * math.cos(a) * R[i, j], mid + math.cos(a) * R[i, j]) for j, w in enumerate(W_)] for i, a in enumerate(A)]); P = np.concatenate([P, P[:1]]); N = normals(P); N = -N if N[0, 2, 2] < 0 else N; N[-1] = N[0]
    h.sheet(P, N, .012, 'leather', size=.55, at=(random.random(), random.random()))
    for i in range(3, 144, 6): h.nail(P[i, 2] + N[i, 2] * .010, N[i, 2], .0105)
    return P, N
oval = lambda rx, up, dn: (lambda a: 1 / math.hypot(math.sin(a) / rx, math.cos(a) / (up if math.cos(a) > 0 else dn)))
head, _ = loop(-.945, .046, -.16, oval(.25, .30, .30), mid=.45)
neck, _ = loop(-.735, .056, .10, oval(.315, .40, .36))
girth, _ = loop(-.315, .070, 0, oval(.36, .42, .40))
# the cheek strap ties both loops of the neck, on each side
for s in (1, -1):
    a, b = (min(range(len(L_)), key=lambda i: abs(math.degrees(math.atan2(L_[i, 2, 0], L_[i, 2, 2] - .47)) - s * q)) for L_, q in ((head, 112), (neck, 84))); p, q = head[a, 2], neck[b, 2]; n = 26; C = []
    for t in np.linspace(0, 1, n):
        c = p * (1 - t) + q * t; o = Vector((c[0] + s * .10, c[1], c[2])); hit = skin.ray_cast(o, Vector((-s, 0, 0)), .3); C.append((hit[0].x if hit[0] else c[0], c[1], c[2]))
    C = np.array(C); X = C[:, 0] * s; X = np.max([np.roll(X, k) for k in (-1, 0, 1)], 0); X[0], X[-1] = p[0] * s, q[0] * s
    for _ in range(4): X[1:-1] = (X[:-2] + X[2:] + 2 * X[1:-1]) / 4
    C[:, 0] = s * (X + .012); P = np.stack([C + np.array([0, 0, w]) for w in np.linspace(-.021, .021, 4)], 1); N = normals(P); N = N * np.sign(N[:, :, :1]) * s; h.sheet(P, N, .011, 'leather', size=.55, at=(.3, .2))
    for i in range(3, n - 2, 5): h.nail((P[i, 1] + P[i, 2]) / 2 + N[i, 1] * .010, N[i, 1], .009)


def patch(y0, y1, a0, a1, ny, na, up, most, times, hem=(0, 0, 0), seed=0, lie=0):
    """A piece of cloth or iron on the skin. hem: how uneven the front and rear edge (metres) and the two others (degrees) are; the corners are round."""
    noise = lambda t, s: .7 * math.sin(t * 4.1 + s) + .3 * math.sin(t * 9.3 + 2.3 * s); U, V = np.linspace(-1, 1, ny), np.linspace(-1, 1, na); Q = np.zeros((ny, na, 2))
    for i, u in enumerate(U):
        for j, v in enumerate(V):
            f = 1 - .10 * abs(v) ** 5; g = 1 - .13 * abs(u) ** 5; uu, vv = u * f, v * g; y = (y0 + y1) / 2 + (y1 - y0) / 2 * uu + hem[0] * noise(v * 1.7 + 3, seed + (9 if u > 0 else 0)) * abs(u) ** 3
            Q[i, j] = y, (a0 + a1) / 2 + (a1 - a0) / 2 * vv + (hem[1] if v < 0 else hem[2]) * noise(u * 1.9 + 5, seed + 4) * abs(v) ** 3
    R = np.array([[radius(Q[i, j, 0], math.radians(Q[i, j, 1]), 0, .50, most(math.radians(Q[i, j, 1]))) for j in range(na)] for i in range(ny)]); pad = R.copy()
    for _ in range(2): q = np.pad(pad, 1, mode='edge'); pad = np.max([q[1 + i:ny + 1 + i, 1 + j:na + 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
    for _ in range(times): q = np.pad(pad, 1, mode='edge'); pad = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 4 * pad) / 8
    for _ in range(3): pad = np.maximum(pad, R + .002); q = np.pad(pad, 1, mode='edge'); pad = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 4 * pad) / 8
    lift = np.full((ny, na), up)
    even = R.copy()
    for _ in range(14): q = np.pad(even, 1, mode='edge'); even = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 4 * even) / 8
    if lie: near = np.minimum(np.minimum(np.arange(ny)[:, None], np.arange(ny)[::-1, None]) / ny, (np.arange(na) if abs(a1) < abs(a0) else np.arange(na)[::-1])[None] / na); lift = lie + (up - lie) * ramp(near, 0, .30); pad = pad + (even + .003 - pad) * (1 - ramp(near, .02, .30))
    pad = np.maximum(pad, (even if lie else R) - .004) + lift; A = np.radians(Q[..., 1]); P = np.stack([np.sin(A) * pad, Q[..., 0], .50 + np.cos(A) * pad], -1); N = normals(P); mid = A[ny // 2, na // 2]; N = -N if N[ny // 2, na // 2] @ np.array([math.sin(mid), 0, math.cos(mid)]) < 0 else N; return P, N


flank = lambda a: .42 if abs(math.degrees(a)) > 50 else .55
P, N = patch(-.655, -.100, -76, 76, 64, 90, .010, flank, 8, (.016, 5, 5), 1.7); h.sheet(P, N, .014, 'hide', size=.7)
for s in (1, -1):                                                                                            # iron sheets lie on the cloth and the flank; each overlaps the next
    for i, (y0, y1, a0, a1, up) in enumerate(((-.66, -.40, 46, 97, .036), (-.43, -.15, 50, 107, .050), (-.185, .060, 42, 77, .024))):
        P, N = patch(y0, y1, s * a0, s * a1, 40, 40, up, flank, 34, (.012, 1.0, 1.0), i * 2.1 + s, lie=.006 if i == 2 else .012)
        h.sheet(P, N, .016, 'iron', edge=True, size=.42, at=(rnd.random(), rnd.random()))
        for a, b in ((4, 3), (13, 3), (26, 3), (35, 3), (3, 15), (36, 15), (4, 27), (35, 27), (13, 35), (26, 35)): b = b if s > 0 else b; h.nail(P[a, b] + N[a, b] * .015, N[a, b], .013)
harness = h.done()

# --- the grip: a thick beast bone, worn, a little bent, cord at both fists
bow, rise = (lambda t: -.022 * (1 - (t / .57) ** 2)), (lambda t: .055 * max(0, abs(t) - .57) ** 1.2 * 2.2 + .012 * (1 - (t / .57) ** 2) * (abs(t) < .57)); g = Piece('grip'); A = np.linspace(0, 2 * math.pi, 33)[:-1]; T = np.linspace(-1, 1, 61); rings = []
for t in T:
    r = .031 + .011 * math.exp(-(t / .30) ** 2) + .013 * max(0, (abs(t) - .70) / .30) ** 1.4; r *= math.sqrt(max(1 - max(0, (abs(t) - .93) / .07) ** 2, .02)); c = Vector((t * .335, bow(t), rise(t))); rings.append([g.bm.verts.new(c + Vector((0, math.cos(a), math.sin(a))) * r * (1 + .06 * math.sin(3 * a + t * 5) + .03 * math.sin(11 * t + 2 * a))) for a in A])
for i, (a, b) in enumerate(zip(rings, rings[1:])):
    for j in range(32): m = (j + 1) % 32; g.face([a[j], a[m], b[m], b[j]], [(i / 30, j / 32), (i / 30, (j + 1) / 32), ((i + 1) / 30, (j + 1) / 32), ((i + 1) / 30, j / 32)], 'bone')
for ring, t in ((rings[0], -1), (rings[-1], 1)): f = g.bm.faces.new(ring if t > 0 else ring[::-1]); f.smooth = True; f.material_index = order.index('bone'); [setattr(l[g.lay], 'uv', ((CELL['bone'][0] + .5 + .02 * math.cos(i * math.pi / 16)) / 2, 1 - (CELL['bone'][1] + .5 + .02 * math.sin(i * math.pi / 16)) / 2)) for i, l in enumerate(f.loops)]      # both ends are closed
for q in range(9):                                                                                           # a cord bound round the middle
    t0 = (q - 4) * .030; ring = []
    for a in np.linspace(0, 2 * math.pi, 29)[:-1]: t = t0 + .012 * math.sin(a); c = Vector((t * .335, bow(t), rise(t))); d = Vector((0, math.cos(a), math.sin(a))); ring.append([g.bm.verts.new(c + d * (.0425 + .0052 * math.cos(w)) + Vector((.0052 * math.sin(w), 0, 0))) for w in np.arange(6) * math.pi / 3])
    for i in range(28):
        for j in range(6): a, b, m = ring[i], ring[(i + 1) % 28], (j + 1) % 6; g.face([a[j], a[m], b[m], b[j]], [(i / 20, q * .1 + j / 60), (i / 20, q * .1 + (j + 1) / 60), ((i + 1) / 20, q * .1 + (j + 1) / 60), ((i + 1) / 20, q * .1 + j / 60)], 'leather')
g.bm.normal_update()
grip = g.done()
for o, f in ((harness, out), (grip, out_grip)):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.material_slot_remove_unused(); bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True); print('HARNESS', o.name, len(o.data.polygons), [round(v, 2) for v in o.dimensions])
