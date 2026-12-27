"""Light throne, standard, pole, hammer, shield and helmet of the Titan: planned faces, detail baked from the high models (T522).

blender -b --factory-startup -P make_light.py -- <dir with *-high.glb> <out dir> [part,part] [plan]

Sizes come from art/concepts/dwarves/atdx/views/build_parts.py: metres at the scale of VA02 (5.6 m from soles
to tip), front -Y, every part where it stands in the group; hammer and shield round z 3. Rivets, planks and
emblems exist only in the pictures. `plan` counts triangles without baking.
Writes <part>-light.glb and .blend, prints STATS.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../dwarf-infantry/light')]
from bake import _pixels, bake_from_high, export, load_high
sys.path.insert(0, HERE); import pose

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; os.makedirs(out, exist_ok=True)
parts = args[2].split(',') if len(args) > 2 else ['throne', 'standard', 'pole', 'hammer', 'shield', 'helmet']
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); bm = None
F, D = 1.717, .714; FRONT, REAR = D - .125, D + .125                        # top of the platform; the back of the throne


def solid(verts, faces):
    """Add one shape and wind it outwards."""
    v = [bm.verts.new(p) for p in verts]; f = [bm.faces.new([v[i] for i in q]) for q in faces]; bmesh.ops.recalc_face_normals(bm, faces=f); return f


def slab(outline, lo, hi, plane='xz', open_=()):
    """A plate with its outline in (x, z) between two y, or in (y, z) between two x ('yz'); open_ leaves out sides or 'lo'/'hi'."""
    n = len(outline); put = (lambda u, v, d: (u, d, v)) if plane == 'xz' else (lambda u, v, d: (d, u, v)); lo, hi = sorted((lo, hi))
    caps = [q for q, k in ((tuple(range(n)), 'lo'), (tuple(range(2 * n - 1, n - 1, -1)), 'hi')) if k not in open_]
    solid([put(u, v, d) for d in (lo, hi) for u, v in outline], caps + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n) if i not in open_])


def box(x, y, z, open_=()): slab([(x[0], z[0]), (x[1], z[0]), (x[1], z[1]), (x[0], z[1])], *y, open_=open_)


def turned(rows, n, caps=(True, True), turn=.5):
    """Rings (centre, axis, radius) joined to a skin; radius 0 is a point. Flat sides cut the circle half in, half out."""
    k = .5 * (1 + 1 / math.cos(math.pi / n)); v, rings, side = [], [], None
    for c, t, r in rows:
        t = Vector(t).normalized(); side = side or t.cross(Z if abs(t.z) < .9 else X); side = (side - t * side.dot(t)).normalized(); up = t.cross(side); at = len(v)
        if r: v += [Vector(c) + k * r * (math.cos(2 * math.pi * (i + turn) / n) * side + math.sin(2 * math.pi * (i + turn) / n) * up) for i in range(n)]
        else: v.append(Vector(c))
        rings.append([at + i for i in range(n)] if r else [at] * n)
    f = [tuple(dict.fromkeys((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))) for a, b in zip(rings, rings[1:]) for i in range(n)]
    solid(v, f + [tuple(q) for q, cap in zip((rings[0], rings[-1]), caps) if cap and q[0] != q[1]])


def along(at, axis, rows, n, caps=(True, True), turn=.5): turned([(Vector(at) + Vector(axis) * d, axis, r) for d, r in rows], n, caps, turn)


def horn(side, pts, r, lean, n):
    """An iron claw through (x, z) points, thin to its tip, seated in the wood."""
    m = len(pts) - 1; p = [Vector((side * x, D + lean * (i / m) ** 1.5, z)) for i, (x, z) in enumerate(pts)]; p[0] -= (p[1] - p[0]) * .15
    size = [r * 1.15, *[r * (1 - (i / m) ** 1.35) for i in range(1, m)], 0]
    turned([(q, (p[min(i + 1, m)] - p[max(i - 1, 0)]), s) for i, (q, s) in enumerate(zip(p, size))], n, (False, False))


def throne():
    box((-.69, .69), (-.88, .88), (1.48, F))
    slab([(-.34, F), (.34, F), (.34, 3.475), (.139, 4.03), (-.139, 4.03), (-.34, 3.475)], FRONT, REAR, open_=(0,))
    wing = [(.68, F), (.665, 2.0), (.59, 2.87), (.505, 3.475), (.405, 3.728), (.33, 3.49), (.33, F)]
    for s in (-1, 1):
        slab([(s * x, z) for x, z in wing], FRONT + .012, REAR - .012, open_=(5, 6))
        for pts, r in (([(.47, 3.45), (.555, 3.62), (.592, 3.80), (.565, 4.05)], .050), ([(.525, 3.20), (.62, 3.39), (.675, 3.61), (.654, 3.885)], .054),
                       ([(.565, 2.94), (.672, 3.14), (.734, 3.38), (.72, 3.66)], .056)): horn(s, pts, r, .10, 4)
        for pts in ([(.15, 3.95), (.240, 3.985), (.262, 4.09)], [(.205, 3.79), (.310, 3.825), (.333, 3.935)], [(.265, 3.63), (.350, 3.645), (.37, 3.735)]): horn(s, pts, .034, .02, 3)
        # Arm: the plank side with its frame in one outline, the disc on it
        slab([(-.31, F), (FRONT + .02, F), (FRONT + .02, 2.945), (-.31, 2.352)], s * .43, s * .662, 'yz', open_=(0, 1))
        along((s * .655, .14, 2.03), (s, 0, 0), [(0, .236), (.034, .232)], 12, (False, True))
    slab([(-.30, 2.05), (.30, 2.05), (.30, 3.02), (.19, 3.45), (0, 3.86), (-.19, 3.45), (-.30, 3.02)], FRONT - .055, FRONT + .01, open_=(0, 'hi'))
    slab([(-.275, F), (FRONT, F), (FRONT, 2.12), (-.225, 2.12), (-.275, 2.06)], -.44, .44, 'yz', open_=(0, 1, 'lo', 'hi'))
    along((0, REAR - .005, 2.635), Y, [(0, .394), (.050, .388)], 16, (False, True))


def standard():
    along((0, D, 3.985), Z, [(0, .166), (.28, .112), (.505, .072)], 8, (False, True))
    along((0, D, 4.46), Z, [(0, .058), (.86, .058)], 6, (False, False))
    along((-.58, D, 5.254), X, [(0, .046), (1.16, .046)], 6, (False, False))
    along((0, D, 5.53), Z, [(0, .046), (.045, .046), (.064, .024)], 6, (False, True))
    slab([(-.24, 5.306), (.24, 5.306), (.355, 5.470), (.355, 5.540), (-.355, 5.540), (-.355, 5.470)], D - .085, D + .085)
    for s in (-1, 1):
        along((s * .565, D, 5.254), (s, 0, 0), [(0, .098), (.036, .096)], 8); along((s * .60, D, 5.254), (s, 0, 0), [(0, .052), (.055, .074), (.264, 0)], 6, (False, False))
        # Banner: two faces that share their edge, a swallow tail, a soft fold; the bar lies in its top
        lo, mid, hi = .150, .3435, .537; w = lambda u, z: D + .016 * math.sin((u - lo) / (hi - lo) * 8.5 + 1.1) * min(1, (5.21 - z) * 1.6)
        rows = [(5.232, 5.232, 5.232), (4.72, 4.72, 4.72), (4.018, 4.305, 4.018)]; us = (lo, mid, hi); v = []
        for side in (-1, 1): v += [(s * u, w(u, z) + side * (.013 if i == 1 or 0 < j < 2 else .010), z) for j, r in enumerate(rows) for i, (u, z) in enumerate(zip(us, r))]
        f = [tuple(k + q for q in (3 * j + i, 3 * j + i + 1, 3 * j + i + 4, 3 * j + i + 3)) for k in (0, 9) for j in range(2) for i in range(2)]
        rim = [0, 1, 2, 5, 8, 7, 6, 3]; solid(v, f + [(a, b, b + 9, a + 9) for a, b in zip(rim, rim[1:] + rim[:1])])


def pole():
    x, z = -.65, 1.420; along((x, -1.09, z), Y, [(0, .058), (2.52, .058)], 6, (False, False))
    ball = lambda y: along((x, y, z), Y, [(-.092, 0), (-.050, .080), (.050, .080), (.092, 0)], 8, (False, False))
    ball(1.477); along((x, -1.133, z), -Y, [(-.092, 0), (-.050, .080), (.050, .080), (.080, .050), (.643, 0)], 8, (False, False))


def hammer():
    z = 3.0; box((-.162, .162), (-.137, .137), (z, z + .24)); box((-.056, .056), (-.056, .056), (z - .085, z), open_=(2,))
    along((0, 0, z - .57), Z, [(0, .041), (.50, .041)], 6, (False, False)); along((0, 0, z - .60), Z, [(-.062, 0), (-.034, .054), (.034, .054), (.062, 0)], 6, (False, False))


def shield():
    n = 14; at = lambda r, y, i: (r * math.cos(2 * math.pi * (i + .5) / n), y, 3 + r * math.sin(2 * math.pi * (i + .5) / n)); R = [(.322, -.030), (.374, -.022), (.374, .028)]
    v = [at(r, y, i) for r, y in R for i in range(n)] + [(0, -.060, 3)]; top = 3 * n
    solid(v, [(top, i, (i + 1) % n) for i in range(n)] + [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)] + [tuple(range(2 * n, 3 * n))])


def helmet():
    """From the Tripo model, front +X, its width 1: cap, two flat wings, two ear bosses. Open below, the head fills it."""
    n, rows, v = 12, [(-.213, 1), (-.137, .99), (-.070, .885), (.002, .64)], []
    for z, k in rows:
        for i in range(n): a = 2 * math.pi * i / n; v.append((.096 + 1.02 * k * .233 * math.cos(a), 1.03 * k * .160 * math.sin(a) * (1 - .10 * math.cos(a)), z))
    v.append((.088, 0, .054)); m = len(rows); f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(m - 1) for i in range(n)]
    solid(v, f + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)])
    side = [(-.332, .308), (-.150, .215), (-.065, .178), (-.010, .135), (.012, .080), (-.014, .036), (.056, -.060), (.078, -.110), (-.020, -.170), (-.061, -.236), (-.135, -.210), (-.212, -.155), (-.268, -.080), (-.306, .020), (-.336, .150), (-.338, .235)]
    way = [(-.34, .505), (-.13, .330), (.06, .168), (.12, .158)]              # how far out the wing stands at each x
    def y(x): (a, p), (b, q) = next(w for w in zip(way, way[1:]) if x <= w[1][0]); return p + (q - p) * (x - a) / (b - a)
    for s in (-1, 1):
        k = len(side); v = [(x + d * .69, s * (y(x) + d * .72), z) for d in (-.015, .015) for x, z in side]
        solid(v, [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)])
        turned([((.025, s * .172, -.216), (0, s, 0), .080), ((.025, s * .240, -.224), (0, s, 0), 0)], 10, (True, False))


def feathers(low):
    """Rays at the rim of a wing miss it or hit the cap: give those texels the brown of the feathers."""
    img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); n = a.shape[0]; uv = low.data.uv_layers[0].data; on = np.zeros((n, n), bool); low.data.calc_loop_triangles()
    for t in low.data.loop_triangles:
        c = low.data.polygons[t.polygon_index].center
        if abs(c.y) < .150 or (c.x - .025) ** 2 + (c.z + .22) ** 2 < .075 ** 2 and abs(c.y) > .165 or c.x > .09: continue      # cap and bosses
        p = np.array([uv[i].uv for i in t.loops]) * n; lo = np.maximum(np.floor(p.min(0) - 3).astype(int), 0); hi = np.minimum(np.ceil(p.max(0) + 3).astype(int), n); y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5
        d = [(b[0] - q[0]) * (y - q[1]) - (b[1] - q[1]) * (x - q[0]) for q, b in zip(p, np.roll(p, -1, 0))]; w = [math.hypot(*(b - q)) or 1 for q, b in zip(p, np.roll(p, -1, 0))]; sign = 1 if (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) > (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0]) else -1
        on[lo[1]:hi[1], lo[0]:hi[0]] |= np.all([sign * e / k > -2 for e, k in zip(d, w)], 0)
    c = a[..., :3]; brown = (c[..., 0] - c[..., 2] > .07) & (c[..., 0] < .62) & (c[..., 1] < .46); a[on & ~brown, :3] = np.median(c[on & brown], 0); print('feather texels', int(on.sum()), 'mended', int((on & ~brown).sum()))
    img.pixels.foreach_set(a.ravel()); img.update(); img.pack()


def back_shadow(low):
    """The shadow round the great disc was stretched with the boards: planks from lower down in its place, and a round one."""
    img = next(i for i in bpy.data.images if i.name == low.name + '_color'); a = _pixels(img); n = a.shape[0]; uv = low.data.uv_layers[0].data; low.data.calc_loop_triangles(); was = a.copy(); tris = []
    for t in low.data.loop_triangles:
        q = np.array([low.data.vertices[i].co for i in t.vertices])
        if t.normal.y > .9 and .80 < q[:, 1].mean() < .845: tris.append((np.array([uv[i].uv for i in t.loops]) * n - .5, q[:, [0, 2]]))
    def texel(x, z):
        out = np.full((len(x), 2), -1.); p = np.stack([x, z, np.ones(len(x))])
        for u, q in tris: w = np.linalg.solve(np.c_[q, np.ones(3)].T, p); on = (w > -1e-4).all(0); out[on] = (w.T @ u)[on]
        return out
    for u, q in tris:
        lo, hi = np.maximum(np.floor(u.min(0)).astype(int) - 2, 0), np.minimum(np.ceil(u.max(0)).astype(int) + 3, n); y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
        w = np.linalg.solve(np.c_[u, np.ones(3)].T, np.stack([x.ravel(), y.ravel(), np.ones(x.size)])); on = (w > -.02).all(0); p = w.T @ q; r = np.hypot(p[:, 0], p[:, 1] - 2.635); on &= np.hypot(p[:, 0] / 1.5, p[:, 1] - 2.635) < .53
        top = 2.10; z = top - abs((top - p[on, 1]) % .60 - .30); s = texel(p[on, 0], z); ok = s[:, 0] >= 0; s = s[ok].round().astype(int); i = np.flatnonzero(on)[ok]; Y, X = y.ravel()[i], x.ravel()[i]
        k = pose.ramp(-np.hypot(p[i, 0] / 1.5, p[i, 1] - 2.635), -.53, -.49)[:, None]; shade = (.45 + .55 * pose.ramp(r[i], .385, .455))[:, None]
        a[Y, X, :3] = (was[Y, X, :3] * (1 - k) + was[s[:, 1], s[:, 0], :3] * k) * shade; print('back texels', len(i), 'missed', int((~ok).sum()))
    img.pixels.foreach_set(a.ravel()); img.update(); img.pack()


for part in parts:
    plan = args[3:] == ['plan']
    if plan: bpy.ops.wm.read_factory_settings(use_empty=True)
    else:
        high = load_high(os.path.join(src, part + '-high.glb'))
        if part == 'throne': pose.widen_mesh(high.data)
    bm = bmesh.new(); globals()[part](); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(part + '_light'); bm.to_mesh(me); bm.free()
    if part == 'throne': pose.widen_mesh(me)                                # wider since T539; the approved views and the high model keep their width
    low = bpy.data.objects.new(part + '_light', me); bpy.context.scene.collection.objects.link(low)
    print('PLAN', part, sum(len(p.vertices) - 2 for p in me.polygons), flush=True)
    if plan: continue
    bake_from_high(high, low, out, 2048 if part == 'throne' else 1024, .035, .13 if part == 'shield' else .085, angle=46)
    if part == 'helmet': feathers(low)
    if part == 'throne': back_shadow(low)
    export(low, high, out, part + '-light')
