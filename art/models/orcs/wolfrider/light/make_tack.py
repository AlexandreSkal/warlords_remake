"""What the wolf wears: a raw fur hide to sit on, a girth and a strap round the chest with its buckle (T677).

    blender -b --factory-startup --python-exit-code 1 -P make_tack.py -- <wolf-high.glb> <wolf body-light.glb> <out dir>

Laid over the wolf by rays, in its own space: 1 long, front +X, top +Z. The hide follows both wolves, high and light, so neither
comes through. Fur and leather are painted here. Writes tack-high.glb, tack-light.glb (as they lie on the wolf) and .blend, and
horse-light.glb: the light wolf wearing it, without the skin nobody sees under the hide; `ride.py` takes that one.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export
*wolves, out = sys.argv[sys.argv.index('--') + 1:][:3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); trees = []
for w in wolves:
    bpy.ops.import_scene.gltf(filepath=w); o = next(x for x in bpy.data.objects if x.type == 'MESH'); o.data.transform(o.matrix_world); trees.append(BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]))
    for x in list(bpy.data.objects): bpy.data.objects.remove(x)
soft = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rng = np.random.default_rng(11)


def reach(at, way):
    """How far the wolf goes from a place inside it."""
    way = Vector(way).normalized(); d = [h[3] for t in trees if (h := t.ray_cast(Vector(at), way))[0] is not None]; return max(d) if d else .1


def smooth(a, n, axis=0):
    k = np.hanning(n + 2)[1:-1]; k /= k.sum(); return np.apply_along_axis(lambda r: np.convolve(np.pad(r, n // 2, 'edge'), k, 'valid'), axis, a)


# --- the hide ------------------------------------------------------------------------------------------------------------
X0, X1, MID, SPAN = -.135, .135, .060, math.radians(112)
gx, ga = np.linspace(X0 - .03, X1 + .03, 45), np.linspace(-SPAN - .2, SPAN + .2, 91); R = np.array([[reach((x, 0, MID), (0, math.sin(a), math.cos(a))) for a in ga] for x in gx])
for ax in (0, 1): R = np.maximum(R, smooth(R, 9, ax))
R = smooth(smooth(R, 9, 0), 9, 1); R = (R + R[:, ::-1]) / 2
def radius(x, a):
    i, j = np.interp(x, gx, np.arange(len(gx))), np.interp(a, ga, np.arange(len(ga))); i0, j0 = min(int(i), len(gx) - 2), min(int(j), len(ga) - 2); u, v = i - i0, j - j0; return (R[i0, j0] * (1 - u) + R[i0 + 1, j0] * u) * (1 - v) + (R[i0, j0 + 1] * (1 - u) + R[i0 + 1, j0 + 1] * u) * v
waves = [(rng.integers(3, 9), rng.uniform(0, 6.28)) for _ in range(4)]
def rim(t):
    """The outline of the hide: a square with round corners, ragged. t 0..1 round it; gives x and angle in -1..1."""
    c, s = math.cos(t * 2 * math.pi), math.sin(t * 2 * math.pi); k = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5); r = 1 + sum(math.sin(t * 2 * math.pi * n + p) for n, p in waves) * .016; return k * c * r, k * s * r
def ragged(t, n, deep): return 1 - deep * abs(((t * n + .35 * math.sin(t * 40)) % 1) * 2 - 1)
def lay(u, v, up):
    x, a = (X0 + X1) / 2 + u * (X1 - X0) / 2, v * SPAN * (1 - .10 * u); r = radius(x, a) + up; return Vector((x, r * math.sin(a), MID + r * math.cos(a)))
def hide(bm, uvs, rings, n, fine):
    rows = []; tip = lambda t: ragged(t, 46, .055) * ragged(t + .3, 17, .05) if fine else ragged(t, n / 2, .07)
    for k in rings:
        row = []
        for i in range(n):
            t = i / n; u, v = rim(t); f = tip(t) if k > .8 else 1; q = k * (f if fine else (f if k == 1 else 1)); puff = (.013 + (.0035 * math.sin(q * 25 + t * 60) * math.sin(t * 113) + .002 * math.sin(t * 211 + q * 9) if fine else .0015)) * (1 if k < .97 else .65)
            w = bm.verts.new(lay(u * q, v * q, puff)); uvs[w] = (.25 + u * q * .235, .5 + v * q * .48); row.append(w)
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    return rows


# --- fur and leather, one picture: hide left, straps right -----------------------------------------------------------------
N = 2048
def noise(h, w, seed): r = np.random.default_rng(seed); return r.random((h, w)).astype(np.float32)
def grow(a, h, w):
    y, x = np.linspace(0, a.shape[0] - 1.001, h), np.linspace(0, a.shape[1] - 1.001, w); i, j = y.astype(int), x.astype(int); u, v = (y - i)[:, None], (x - j)[None]; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (a[i][:, j] * (1 - u) + a[i + 1][:, j] * u) * (1 - v) + (a[i][:, j + 1] * (1 - u) + a[i + 1][:, j + 1] * u) * v
def comb(a, n): c = np.cumsum(np.pad(a, ((n, 0), (0, 0)), 'wrap'), 0); return (c[n:] - c[:-n]) / n
half = N // 2; bend = (grow(noise(14, 9, 1), N, half) - .5) * 90 + (grow(noise(50, 26, 2), N, half) - .5) * 26; yy, xx = np.mgrid[0:N, 0:half]; xw = np.clip(xx + bend, 0, half - 1).astype(int)
norm = lambda a: (a - a.mean()) / a.std(); strand = norm(comb(noise(N, half, 3), 44)) * .55 + norm(comb(grow(noise(N // 2, half // 3, 4), N, half), 90)) * .6 + norm(comb(grow(noise(N // 8, half // 11, 5), N, half), 150)) * .75
strand = strand[yy, xw]; clump = norm(grow(noise(30, 14, 6), N, half)); tone = np.clip(.47 + .17 * strand + .07 * clump, 0, 1); warm = grow(noise(12, 7, 7), N, half)[..., None]
dark, mid_, pale = np.array([.150, .115, .085]), np.array([.420, .335, .255]), np.array([.780, .695, .580]); t = tone[..., None]; fur = np.where(t < .5, dark + (mid_ - dark) * t * 2, mid_ + (pale - mid_) * (t * 2 - 1)) * (1 - .14 * warm)
u, v = (xx / N - .25) / .235, (yy / N - .5) / .48; edge = np.maximum(abs(u), abs(v)); fur *= (1 - .30 * soft(edge, .86, 1.0))[..., None]
rough = np.full((N, N), .93, np.float32); metal = np.zeros((N, N), np.float32); pic = np.ones((N, N, 4), np.float32); pic[:, :half, :3] = fur
g = .5 * grow(noise(300, 90, 8), N, half) + .3 * grow(noise(80, 30, 9), N, half) + .2 * noise(N, half, 10); lea = np.array([.330, .200, .130]) * (.55 + .9 * g)[..., None]      # right half: two straps side by side, across = x
STRAPS = {'girth': (.52, .72), 'chest': (.76, .96)}; X = (xx + half) / N; Y = yy / N
for k, (a, b) in STRAPS.items():
    s = (X - (a + b) / 2) / ((b - a) / 2); on = abs(s) < 1.08; f = (1 - .55 * np.exp(-((abs(s) - .72) / .05) ** 2) - .5 * soft(abs(s), .90, 1.02) + .22 * np.exp(-((abs(s) - .85) / .07) ** 2)); lea[on] *= f[on][:, None]
    d = np.hypot(s * (b - a) / 2, ((Y * 16) % 1 - .5) / 16 * 2.1); stud = (d < .019) & on; ring = (d < .026) & on & ~stud; lea[ring] *= .4; lea[stud] = np.array([.44, .41, .38]) * (1.2 - d[stud] / .019 * .6)[:, None]; metal[:, half:][stud] = .6; rough[:, half:][stud] = .5
rough[:, half:][metal[:, half:] == 0] = .72; pic[:, half:, :3] = lea
iron = (slice(0, 60), slice(int(N * .97), N)); pic[iron[0], iron[1], :3] = np.array([.40, .38, .36]) * (.8 + .4 * noise(60, N - int(N * .97), 12))[..., None]; metal[iron] = .7; rough[iron] = .5
orm = np.ones((N, N, 4), np.float32); orm[..., 1], orm[..., 2] = rough, metal


# --- straps --------------------------------------------------------------------------------------------------------------
def ring(kind, s):
    """A place inside the wolf, the way out of it and along the strap, s 0..1."""
    if kind == 'girth': a = math.radians(92 + 176 * s); return Vector((.060, 0, .05)), Vector((0, math.sin(a), math.cos(a)))
    a = math.radians(112 - 224 * s); return Vector((.120, 0, .085)), Vector((math.cos(a), math.sin(a), -.42 * max(math.cos(a), -.2) - .02))
WAY = {}
for k in STRAPS:
    s = np.linspace(0, 1, 121); q = [ring(k, x) for x in s]; d = np.array([max(reach(c + Vector(((j if k == 'girth' else 0), 0, (0 if k == 'girth' else j))), w) for j in (-.012, 0, .012)) for c, w in q]); d = np.maximum(smooth(d, 13), smooth(np.maximum(d, smooth(d, 21)), 9)); d = (d + d[::-1]) / 2; WAY[k] = np.array([c + w.normalized() * r for (c, w), r in zip(q, d)])
def strap(bm, uvs, kind, n, fine):
    P = WAY[kind]; at = lambda s: Vector([np.interp(s, np.linspace(0, 1, len(P)), P[:, j]) for j in range(3)]); a, b = STRAPS[kind]; H = .0145; rows = []
    cut = [(-1, -.006), (-1, .006), (-.8, .0078), (0, .0072), (.8, .0078), (1, .006), (1, -.006)] if fine else [(-1, -.004), (-.94, .0125), (.94, .0125), (1, -.004)]
    for i in range(n + 1):
        s = i / n; p, along = at(s), (at(min(s + .012, 1)) - at(max(s - .012, 0))).normalized(); c, w = ring(kind, s); nrm = (w - along * w.dot(along)).normalized(); side = nrm.cross(along); row = []
        for x, h in cut: v = bm.verts.new(p + side * x * H + nrm * h); uvs[v] = ((a + b) / 2 + x * (b - a) / 2 * (.99 if h > 0 else 1.04), .02 + .96 * s); row.append(v)
        rows.append(row)
    for p, q in zip(rows, rows[1:]):
        for j in range(len(cut) - 1): bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
    return at
def buckle(bm, uvs, at, s0):
    p, along = at(s0), (at(s0 + .012) - at(s0 - .012)).normalized(); w = ring('chest', s0)[1]; n = (w - along * w.dot(along)).normalized(); side = n.cross(along)
    def bar(a, b, r):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); q = d.orthogonal().normalized(); e = d.cross(q); ends = [[bm.verts.new(c + (q * math.cos(k) + e * math.sin(k)) * r) for k in np.arange(8) * math.pi / 4] for c in (a, b)]
        for g in ends:
            for v in g: uvs[v] = (.985, .015)
        for i in range(8): bm.faces.new((ends[0][i], ends[0][(i + 1) % 8], ends[1][(i + 1) % 8], ends[1][i]))
        bm.faces.new(ends[0][::-1]); bm.faces.new(ends[1])
    k = lambda x, y: p + side * x + along * y + n * .010; A, B = .021, .016
    for a, b in (((-A, -B), (A, -B)), ((A, -B), (A, B)), ((A, B), (-A, B)), ((-A, B), (-A, -B))): bar(k(*a), k(*b), .0032)
    bar(k(0, -B), k(0, B * 1.1) + n * .003, .0022)


def build(name, fine):
    bm = bmesh.new(); uvs = {}
    if fine: rows = hide(bm, uvs, list(np.linspace(.03, 1, 46)), 368, True); bm.faces.new(rows[0][::-1]); edge = rows[-1]
    else:                                                          # quads over the back, their outline ragged too
        A, B = 5, 11; grid = {}
        for i in range(A):
            for j in range(B):
                u, v = i / (A - 1) * 2 - 1, j / (B - 1) * 2 - 1; q = (.93 if (i + j) % 2 else 1.03) if abs(u) == 1 or abs(v) == 1 else 1; q *= .84 if abs(u) == 1 and abs(v) == 1 else 1
                p = grid[i, j] = bm.verts.new(lay(u * (q if abs(u) == 1 else 1), v * (q if abs(v) == 1 else 1), .0145)); uvs[p] = (.25 + u * min(q, 1) * .235, .5 + v * min(q, 1) * .48)
        for i in range(A - 1):
            for j in range(B - 1): bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
        edge = [grid[i, 0] for i in range(A)] + [grid[A - 1, j] for j in range(1, B)] + [grid[i, B - 1] for i in range(A - 2, -1, -1)] + [grid[0, j] for j in range(B - 2, 0, -1)]
    low = []                                                       # the edge turns in to the fur of the wolf
    for v in edge: x, y, z = v.co; r = math.hypot(y, z - MID); k = (r - .024) / r; low.append(bm.verts.new((x, y * k, MID + (z - MID) * k))); uvs[low[-1]] = tuple(np.array((.25, .5)) + (np.array(uvs[v]) - (.25, .5)) * .985)
    for i in range(len(low)): j = (i + 1) % len(low); bm.faces.new((edge[i], edge[j], low[j], low[i]))
    strap(bm, uvs, 'girth', 90 if fine else 6, fine); at = strap(bm, uvs, 'chest', 110 if fine else 9, fine); fine and buckle(bm, uvs, at, .30)
    L = bm.loops.layers.uv.new('u'); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    for f in bm.faces:
        for l in f.loops: l[L].uv = uvs[l.vert]
    c = Vector((.05, 0, .05)); flip = []
    for f in bm.faces:
        if f.normal.length == 0: f.normal_update()
    todo = set(bm.faces); bm.normal_update()
    while todo:                                                    # each piece by itself: outside is away from the wolf
        s = [todo.pop()]; part = list(s)
        while s:
            for e in s.pop().edges:
                for g in e.link_faces:
                    if g in todo: todo.remove(g); s.append(g); part.append(g)
        bmesh.ops.recalc_face_normals(bm, faces=part)
        if len(part) != 16 and len(part) != 20 and sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in part) < 0: flip += part
    bmesh.ops.reverse_faces(bm, faces=flip); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50)); return o


def picture(name, a, srgb): i = bpy.data.images.new(name, N, N); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; i.pixels.foreach_set(a.ravel()); i.update(); i.pack(); return i
IMG = [pic, orm]
def paint(o):
    m = bpy.data.materials.new('tack'); m.use_nodes = True; o.data.materials.append(m); nt = m.node_tree; Q, L = nt.nodes, nt.links.new; b = next(x for x in Q if x.type == 'BSDF_PRINCIPLED'); t, r = Q.new('ShaderNodeTexImage'), Q.new('ShaderNodeTexImage'); t.image, r.image = picture('tack', IMG[0], True), picture('tack_orm', IMG[1], False)
    L(t.outputs[0], b.inputs['Base Color']); s = Q.new('ShaderNodeSeparateColor'); L(r.outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic']); w = Q.new('ShaderNodeRGBToBW'); L(t.outputs[0], w.inputs[0]); bump = Q.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5; bump.inputs['Distance'].default_value = .003; L(w.outputs[0], bump.inputs['Height']); L(bump.outputs[0], b.inputs['Normal'])


for name, fine, size in (('tack-high', True, 2048), ('tack-light', False, 1024)):
    high = build('tack_solid', True); paint(high); low = build(name.replace('-', '_'), fine); bake_from_high(high, low, out, size, .012, .035, angle=60); export(low, high, out, name)
    for x in list(bpy.data.objects): bpy.data.objects.remove(x)

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=wolves[1]); o = next(x for x in bpy.data.objects if x.type == 'MESH'); bm = bmesh.new(); bm.from_mesh(o.data); M = o.matrix_world
def under(p): p = M @ p; u, v = (p.x - (X0 + X1) / 2) / (X1 - X0) * 2, math.atan2(p.y, p.z - MID) / (SPAN * (1 - .10 * (p.x - (X0 + X1) / 2) / (X1 - X0) * 2)); return abs(u) < .90 and abs(v) < .92 and math.hypot(p.y, p.z - MID) > .055
hid = [f for f in bm.faces if all(under(v.co) for v in f.verts)]; print('skin under the hide', len(hid)); bmesh.ops.delete(bm, geom=hid, context='FACES'); bm.to_mesh(o.data); bm.free()
bpy.ops.import_scene.gltf(filepath=os.path.join(out, 'tack-light.glb')); all_ = [x for x in bpy.data.objects if x.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
for x in all_: x.select_set(True); x.data.uv_layers.active.name = 'u'
bpy.context.view_layer.objects.active = all_[0]; bpy.ops.object.join(); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'horse-light.glb'), export_format='GLB'); print('WEARS', sum(len(x.data.polygons) for x in bpy.data.objects if x.type == 'MESH'))
