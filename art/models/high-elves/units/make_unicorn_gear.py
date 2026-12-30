"""Horn, beard and collar with its bell for the Unicorn, made on the bare horse of all civilizations (T694). No Tripo.

blender -b --factory-startup --python-exit-code 1 -P make_unicorn_gear.py -- <horse.glb> <views dir with beard/left.png, collar/front.png> <out dir>
Beard, cloth of the collar and bell take their colour from the approved views, the horn from a twist drawn here after its view.
The collar follows the neck of the horse it is given. Writes <piece>-high.glb, <piece>-light.glb, places.json (where each piece
sits on the horse: `at` and `turn`, quaternion w x y z, in the measures of the horse) and unicorn-high.glb, unicorn-light.glb, the whole.
Axes of the horse: +X head, +Z up, longest side 1. Horn and beard stand at the origin with +Z to the tip.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
horse, views, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
HORN = dict(at=(.392, 0, .352), pitch=47, length=.30, r=.0165, turns=9.5); BEARD = dict(at=(.440, 0, .182), length=.105); COLLAR = dict(at=(.245, 0, .065), lean=45, tall=.05, off=.007); BELL = .031


def load(path):
    im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., :3]   # rows from below
def inside(a):
    """The drawing without its white ground, a little eaten at the edge."""
    s = a.min(2) < .93
    for _ in range(3): s = s & np.roll(s, 1, 0) & np.roll(s, -1, 0) & np.roll(s, 1, 1) & np.roll(s, -1, 1)
    return s
def grown(a, known, n=60):
    a, known = a * known[..., None], known.copy()
    for _ in range(n):
        s, c = np.zeros_like(a), np.zeros(known.shape)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): k = np.roll(known, d, ax); s += np.roll(a, d, ax) * k[..., None]; c += k
        new = ~known & (c > 0); a[new] = s[new] / c[new][:, None]; known |= new
    a[~known] = a[known].mean(0); return a
def sized(a, w, h): return a[((np.arange(h) + .5) / h * a.shape[0]).astype(int)][:, ((np.arange(w) + .5) / w * a.shape[1]).astype(int)]
def material(name, px, rough, metal):
    """rough and metal: a number or a picture; both go in one picture of their own."""
    h, w = px.shape[:2]; m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); orm = np.stack([np.ones((h, w)), np.broadcast_to(rough, (h, w)), np.broadcast_to(metal, (h, w))], 2)
    def tex(n, a, space):
        im = bpy.data.images.new(f'{name}_{n}', w, h); im.colorspace_settings.name = space; q = np.ones((h, w, 4), np.float32); q[..., :3] = np.clip(a, 0, 1); im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); x = t.nodes.new('ShaderNodeTexImage'); x.image = im; return x
    t.links.new(tex('color', px, 'sRGB').outputs[0], b.inputs['Base Color']); s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex('orm', orm, 'Non-Color').outputs[0], s.inputs[0]); t.links.new(s.outputs[1], b.inputs['Roughness']); t.links.new(s.outputs[2], b.inputs['Metallic'])
    g = px.mean(2); gx, gy = np.gradient(g, axis=1) * 2.2, np.gradient(g, axis=0) * 2.2; q = np.stack([-gx, -gy, np.ones_like(gx)], 2); q /= np.linalg.norm(q, axis=2, keepdims=True); x = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex('normal', q * .5 + .5, 'Non-Color').outputs[0], x.inputs['Color']); t.links.new(x.outputs[0], b.inputs['Normal']); return m
class Piece:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def grid(s, P, U, turn=False):
        """P[i][j] points, U[i][j] picture places."""
        v = [[s.bm.verts.new(p) for p in r] for r in P]
        for i in range(len(P) - 1):
            for j in range(len(P[0]) - 1):
                k = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; k = k[::-1] if turn else k; f = s.bm.faces.new([v[a][b] for a, b in k]); f.smooth = True
                for l, (a, b) in zip(f.loops, k): l[s.uv].uv = U[a][b]
    def done(s, name, mat, sharp=40):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(s.bm, edges=s.bm.edges, dist=1e-6); me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
        pick(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sharp)); return o
def pick(*os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]


# horn: ivory rope of two strands, brown in the groove and towards the tip
w, h = 512, 2048; u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); r = np.random.default_rng(5); g = r.normal(size=(h // 8, w // 8)); g = np.kron(g, np.ones((8, 8))); streak = np.kron(r.normal(size=(h, 1)), np.ones((1, w))) * .3 + r.normal(size=(h, w)) * .35 + g * .25
phase = (HORN['turns'] * v ** .85 - u * 1) % 1; ridge = .5 - .5 * np.cos(2 * math.pi * phase); ridge = np.where(v < .035, 1 - v * 6, ridge)
ivory, brown = np.array([222, 208, 184]) / 255, np.array([92, 66, 42]) / 255; k = np.clip(ridge * 1.35 - .1 + streak * .05, 0, 1)[..., None]; px = brown + (ivory - brown) * k; px *= (1 - .32 * np.clip((v - .25) / .75, 0, 1))[..., None]
mat_horn = material('horn', px, .45, 0.)
def horn(name, n, m):
    L, R = HORN['length'], HORN['r']; P, U = [], []
    for i in range(m + 1):
        z = i / m; rad = R * (1 - z) ** .85 * .97 + R * .03 * (z < 1); row, ur = [], []
        for j in range(n + 1): a = 2 * math.pi * j / n; q = (.5 - .5 * math.cos(2 * math.pi * (HORN['turns'] * z ** .85 - j / n))) if n > 10 and z > .03 else .7; x = rad * (.80 + .24 * q); row.append((x * math.cos(a), x * math.sin(a), z * L)); ur.append((j / n, min(max(z, .003), .997)))
        P.append(row); U.append(ur)
    p = Piece(); p.grid(P, U); return p.done(name, mat_horn, 75)

# beard: the outline of its view, thinner than wide; the same picture on both sides
a = load(f'{views}/beard/left.png'); s = inside(a); rows, cols = np.flatnonzero(s.sum(1) > 8), np.flatnonzero(s.sum(0) > 8); a, s = a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1], s[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]; BH, BW = s.shape
hair_in = s
mat_beard = material('beard', sized(grown(a, s, 200), 512, 1024), .85, 0.)
def beard(name, n, m):
    L = BEARD['length']; mid = BW / 2; root = np.flatnonzero(hair_in[int(BH * .97)]).mean(); P, U = [], []
    for i in range(m + 1):
        z = i / m; y = min(int((1 - z) * BH), BH - 1); f = np.flatnonzero(hair_in[y]); lo, hi = (f[0], f[-1]) if len(f) else (mid, mid)
        c, hw = (lo + hi) / 2, (hi - lo) / 2 * (1 if i < m else .15); row, ur = [], []
        for j in range(n + 1): t = 2 * math.pi * j / n; x = c + hw * math.cos(t); d = hw * .62 * math.sin(t); row.append(((x - root) / BH * L, d / BH * L, z * L)); ur.append((min(max(x / BW, .01), .99), min(max(y / BH, .004), .996)))
        P.append(row); U.append(ur)
    p = Piece(); p.grid(P, U); return p.done(name, mat_beard, 80)

# collar: cloth from the left half of the front of its view, mirrored round the neck; bell and rings from the same view
a = load(f'{views}/collar/front.png'); s = inside(a); N = a.shape[0]; cols = np.flatnonzero(s[N // 2:].sum(0) > 8); x0, x1 = cols[0], cols[-1]; mid = (x0 + x1) // 2; xs = np.arange(int(x0 + .09 * (x1 - x0)), int(x0 + .32 * (x1 - x0))); low = np.array([np.flatnonzero(s[:, x])[0] for x in xs]); low = np.polyval(np.polyfit(xs, low, 4), xs); edge = np.flatnonzero(s[:, x0 + 14]); TALL = .206 * (x1 - x0)
strip = np.stack([a[np.clip(low[i] + np.linspace(.01, .97, 384) * TALL, 0, N - 1).astype(int), x] for i, x in enumerate(xs)], 1); strip = np.concatenate([strip, strip[:, ::-1]], 1); strip = sized(np.concatenate([strip] * 3, 1), 2048, 384)  # three times round the neck
under = np.flatnonzero(s[:, mid - 60:mid + 60].any(1)); foot = under[0]; wide = [np.ptp(np.flatnonzero(r)) if r.any() else 0 for r in s[foot:foot + int(.45 * (x1 - x0))]]; ring = next(i for i in range(60, len(wide)) if wide[i] < .13 * (x1 - x0)); BR = ring / 2; cy = foot + BR
g = np.linspace(-1, 1, 512); sx, sy = np.meshgrid(g, g); bell = a[np.clip(cy + sy * BR, 0, N - 1).astype(int), np.clip(mid + sx * BR, 0, N - 1).astype(int)]; bell = grown(bell, (sx ** 2 + sy ** 2 < .93) & (bell.min(2) < .93), 90)
sheet = np.zeros((896, 2048, 3), np.float32); sheet[:384] = strip; sheet[384:] = bell.mean((0, 1)); sheet[384:, :512] = bell; metal = np.zeros((896, 2048)); metal[384:] = .75; rough = np.full((896, 2048), .88); rough[384:] = .38; mat_collar = material('collar', sheet, rough, metal)
bpy.ops.import_scene.gltf(filepath=horse); body = [o for o in bpy.data.objects if o.type == 'MESH'][0]; pick(body); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply()
for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o)
bm = bmesh.new(); bm.from_mesh(body.data); tree = BVHTree.FromBMesh(bm); lean = math.radians(COLLAR['lean']); UP, FRONT, SIDE, C = Vector((math.cos(lean), 0, math.sin(lean))), Vector((math.sin(lean), 0, -math.cos(lean))), Vector((0, 1, 0)), Vector(COLLAR['at'])
def neck(t, k, arc=0):
    """The largest within `arc` on both sides: a side of few corners would cut into the neck. How far the neck reaches at the angle t from its front, at the height k of the band; smoothed over its neighbours."""
    if arc: return max(neck(t + e, k) for e in np.linspace(-arc, arc, 7)) + (.004 if abs(math.cos(t)) > .3 else .002)
    q = [tree.ray_cast(C + UP * k, FRONT * math.cos(t + e) + SIDE * math.sin(t + e))[3] for e in (-.25, -.12, 0, .12, .25)]; q = [v for v in q if v]; return max(q[len(q) // 2], sum(q) / len(q)) + COLLAR['off']
def collar(name, n, m, bn):
    H = COLLAR['tall']; p = Piece(); T = [2 * math.pi * j / n for j in range(n + 1)]; pt = lambda t, k, d: (FRONT * math.cos(t) + SIDE * math.sin(t)) * (neck(t, k, 0 if n > 20 else math.pi / n) + d) + UP * k
    ks = [-H / 2 + H * i / m for i in range(m + 1)]; uu = lambda j: .002 + .996 * j / n
    prof = [(k, .004 * (1 - abs(2 * k / H) ** 4) + .001) for k in ks] + [(H / 2, -.006)]; prof = [(-H / 2, -.006)] + prof; vs = [.004] + [.006 + .42 * i / m for i in range(m + 1)] + [.426]
    p.grid([[pt(t, k, d) for t in T] for k, d in prof], [[(uu(j), v) for j in range(n + 1)] for v in vs])
    R = BELL; top = pt(0, -H / 2, .004); c = Vector(top) + Vector((.012, 0, -R * 1.62)); mm = bn // 2; ux = lambda y, z: ((y / R * .97 + 1) / 8, 3 / 7 + (z / R * .97 + 1) / 2 * 4 / 7)
    prof = [(R * math.sin(math.pi * i / mm), -R * math.cos(math.pi * i / mm)) for i in range(mm + 1)]
    if bn > 14: prof = [q for q in prof if abs(q[1]) > R * .12] + [(R * .995, -R * .07), (R * 1.07, -R * .04), (R * 1.07, R * .04), (R * .995, R * .07)]; prof.sort(key=lambda q: q[1])
    p.grid([[c + Vector((r * math.cos(2 * math.pi * j / bn), r * math.sin(2 * math.pi * j / bn), z)) for j in range(bn + 1)] for r, z in prof], [[ux(min(r, R) * math.sin(2 * math.pi * j / bn), z) for j in range(bn + 1)] for r, z in prof])
    for (o, rr, flat) in ((c + Vector((0, 0, R * 1.28)), R * .36, 1), (c + Vector((-.004, 0, R * 1.72)), R * .30, 0)):   # two links
        a_, b_ = (12, 6) if bn > 14 else (6, 3); th = R * .10; P, U = [], []
        for i in range(a_ + 1):
            u = 2 * math.pi * i / a_; e = Vector((0, math.cos(u), math.sin(u))) if flat else Vector((math.cos(u), 0, math.sin(u))); side = Vector((1, 0, 0)) if flat else Vector((0, 1, 0)); P.append([o + e * (rr + th * math.cos(2 * math.pi * j / b_)) + side * th * math.sin(2 * math.pi * j / b_) for j in range(b_ + 1)]); U.append([(.75, .72)] * (b_ + 1))
        p.grid(P, U)
    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces); return p.done(name, mat_collar)


a = math.radians(90 - HORN['pitch']); PLACE = {'horn': (Vector(HORN['at']), Quaternion((0, 1, 0), a)), 'beard': (Vector(BEARD['at']), Quaternion((0, 1, 0), math.radians(180 + 8)) ), 'collar': (C, Quaternion())}
json.dump({k: dict(at=[round(v, 4) for v in p], turn=[round(v, 4) for v in q]) for k, (p, q) in PLACE.items()}, open(f'{out}/places.json', 'w'), indent=1)
for step, made in (('high', [horn('horn-high', 32, 260), beard('beard-high', 24, 40), collar('collar-high', 72, 8, 40)]), ('light', [horn('horn-light', 6, 5), beard('beard-light', 6, 6), collar('collar-light', 16, 1, 10)])):
    for o in made:
        o.data.calc_loop_triangles(); print('STATS', o.name, len(o.data.loop_triangles), 'triangles', [round(v, 3) for v in o.dimensions]); pick(o); bpy.ops.export_scene.gltf(filepath=f'{out}/{o.name}.glb', use_selection=True, export_format='GLB', export_apply=True)
    for o in made: k = o.name.split('-')[0]; o.matrix_world = Matrix.LocRotScale(*PLACE[k], None)
    pick(body, *made); bpy.ops.export_scene.gltf(filepath=f'{out}/unicorn-{step}.glb', use_selection=True, export_format='GLB', export_apply=True)
