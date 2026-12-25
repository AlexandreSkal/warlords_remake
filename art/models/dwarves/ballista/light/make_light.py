"""Light parts of the Dwarf Ballista: planned faces with the sizes of its solid, detail baked from it (T311).

blender -b --factory-startup -P make_light.py -- <dir with *-high.glb> <out dir> [part,part]

Sizes come from art/concepts/dwarves/ballista/build_front.py. Same places as the solid
(1 = a wheel diameter, 0.75 m; front -Y, ground 0), so the parts fit without moving them.
Faces that the part itself hides are left out. Writes <part>-light.glb and .blend, prints STATS.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import bake_from_high, export, load_high

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; os.makedirs(out, exist_ok=True)
parts = args[2].split(',') if len(args) > 2 else ['body', 'stock', 'bow', 'winch', 'wheel', 'bolt']
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); bm = None
SLOPE = Vector((0, -2.2, 1.15)).normalized(); OVER = Vector((0, SLOPE.z, -SLOPE.y)); REAR = Vector((0, .45, 1.24))


def solid(verts, faces):
    """Add one closed shape and wind it outwards."""
    v = [bm.verts.new(p) for p in verts]; f = [bm.faces.new([v[i] for i in q]) for q in faces]; bmesh.ops.recalc_face_normals(bm, faces=f); return f


def box(x, y, z, cut=0):
    f = solid([(a, b, c) for a in sorted(x) for b in y for c in z], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    if cut: bmesh.ops.bevel(bm, geom=list({e for q in f for e in q.edges}), offset=cut, segments=1, affect='EDGES')


def prism(x, outline):
    """A plate across x with its outline in (y, z)."""
    n = len(outline); solid([(s, *p) for s in x for p in outline], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)])


def strap(x, path, thick):
    """A flat strap along a path in (y, z), its thickness to the left."""
    p = [Vector(q) for q in path]; o = []
    for i, q in enumerate(p):
        a = (q - p[i - 1]).normalized() if i else (p[1] - q).normalized(); b = (p[i + 1] - q).normalized() if i < len(p) - 1 else a; t = (a + b).normalized(); n = Vector((-t.y, t.x))
        o.append(q + n * thick / max(.4, n.dot(Vector((-a.y, a.x)))))
    prism(x, [tuple(q) for q in p + o[::-1]])


def turned(rows, n, turn=.5, caps=True):
    """Rings (centre, axis, radius) joined to a skin; flat sides cut the circle half in, half out."""
    k = .5 * (1 + 1 / math.cos(math.pi / n)); v = []; side = None
    for c, t, r in rows:
        t = Vector(t).normalized(); side = side or t.cross(Z if abs(t.z) < .9 else X); side = (side - t * side.dot(t)).normalized(); up = t.cross(side)
        v += [Vector(c) + k * r * (math.cos(2 * math.pi * (i + turn) / n) * side + math.sin(2 * math.pi * (i + turn) / n) * up) for i in range(n)]
    m = len(rows); f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(m - 1) for i in range(n)]
    solid(v, f + ([tuple(range(n)), tuple(range((m - 1) * n, m * n))] if caps else []))


def tube(pts, r, n, turn=.5):
    p = [Vector(q) for q in pts]; r = r if isinstance(r, (list, tuple)) else [r] * len(p)
    turned([(q, (p[min(i + 1, len(p) - 1)] - p[i]).normalized() + (p[i] - p[max(i - 1, 0)]).normalized(), r[i]) for i, q in enumerate(p)], n, turn)


def rod(a, b, r, n, soft=0):
    a, b = Vector(a), Vector(b); t = (b - a).normalized()
    turned(([(a, t, r - soft), (a + t * soft, t, r), (b - t * soft, t, r), (b, t, r - soft)] if soft else [(a, t, r), (b, t, r)]), n)


def dome(at, normal, r, high, n, top=.5):
    d = Vector(normal).normalized(); at = Vector(at); turned([(at - d * .004, d, r), (at + d * high * r * .8, d, r * top)], n)


def spline(points, steps):
    p = [Vector(points[0])] + [Vector(q) for q in points] + [Vector(points[-1])]; o = []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps; o.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return o + [p[-2]]


def body():
    for s in (-1, 1):
        box((s * .62, s * .78), (-1.50, 1.70), (.60, 1.10), .014)
        for y, w in ((-1.33, .13), (-.60, .26), (.18, .13), (.55, .13), (1.62, .14)): box((s * .598, s * .802), (y - w / 2, y + w / 2), (.575, 1.125))
        rod((s * .76, -.94, 1.02), (s * .89, -.94, 1.02), .062, 10, .012)
        prism((s * .34, s * .50), [(-1.27, .8), (-.908, 1.508), (-.857, 1.611), (-.803, 1.657), (-.741, 1.68), (-.518, 1.68), (-.436, 1.648), (-.355, 1.578), (.12, 1.2), (.12, .8)])
        strap(sorted((s * .312, s * .528)), [(-1.262, .8), (-.90, 1.505), (-.85, 1.605), (-.80, 1.65), (-.74, 1.672), (-.52, 1.672), (-.44, 1.64), (-.36, 1.575)], .036)
        for e, d in ((.34, -1), (.50, 1)):                                 # pivot, both faces of the cheek
            d *= s; turned([((s * e - d * .01, -.55, 1.36), (d, 0, 0), .13), ((s * e + d * .015, -.55, 1.36), (d, 0, 0), .125), ((s * e + d * .016, -.55, 1.36), (d, 0, 0), .07), ((s * e + d * .03, -.55, 1.36), (d, 0, 0), .064)], 12)
        box((s * .61, s * .79), (1.28, 1.56), (1.09, 1.25)); box((s * .59, s * .81), (1.35, 1.49), (1.08, 1.285))
        for y in (-1.12, 1.13): rod((s * .60, y, .5), (s * .84, y, .5), .07, 8)
    box((-.785, .785), (-1.669, -1.50), (.387, 1.098), .012)
    for x in (-.70, -.235, .235, .70): strap((x - .088, x + .088), [(-1.668, .355), (-1.668, 1.06), (-1.655, 1.092), (-1.625, 1.108), (-1.53, 1.108), (-1.50, 1.09), (-1.492, 1.05), (-1.492, .7)], .034)
    box((-.62, .62), (.42, .60), (.66, .84))
    for y in (.85, 1.18, 1.62): box((-.62, .62), (y - .10, y + .10), (.76, .92))
    for y in (-1.10, -.02): box((-.63, .63), (y - .11, y + .11), (.62, .81))
    for y in (-1.12, 1.13): box((-.70, .70), (y - .10, y + .10), (.42, .63))
    rod((0, .50, .84), (0, .50, 1.10), .075, 10)


def stock():
    prism((-.126, .126), [(.45, 1.12), (.45, 1.20), (-1.735, 2.342), (-1.75, 2.10), (-1.15, 1.48), (-.35, 1.30)])
    a, b = REAR - OVER * .06, REAR + SLOPE * 2.482 - OVER * .06
    for s in (-1, 1):
        prism(sorted((s * .045, s * .128)), [(q.y, q.z) for q in (a, b, b + OVER * .085, a + OVER * .085)])
        tube([(s * .13, .50, 1.30), (s * .20, .50, 1.32), (s * .245, .50, 1.39), (s * .25, .50, 1.47)], .034, 6)
        turned([((s * .25, .5, z), Z, r) for z, r in ((1.455, .036), (1.475, .047), (1.505, .028))], 7)
        tube([(s * .07, .42, 1.34), (s * .075, .36, 1.44), (s * .06, .28, 1.47)], .022, 5)
        rod((s * .14, -.55, 1.36), (s * .345, -.55, 1.36), .055, 8)
    box((-.165, .165), (.36, .60), (1.08, 1.36), .02); box((-.15, .15), (-.66, -.44), (1.29, 1.45), .015)
    ring = [Vector((.06 * math.cos(q), .64, 1.13 + .06 * math.sin(q))) for q in (math.pi / 4 * k for k in range(8))]; v = []
    for p in ring:
        d = (p - Vector((0, .64, 1.13))).normalized(); v += [p + .016 * (d * math.cos(q) + Y * math.sin(q)) for q in (math.pi / 2 * k for k in range(4))]
    solid(v, [(4 * i + k, 4 * i + (k + 1) % 4, 4 * ((i + 1) % 8) + (k + 1) % 4, 4 * ((i + 1) % 8) + k) for i in range(8) for k in range(4)])
    tube([(0, .57, 1.20), (0, .635, 1.21), (0, .64, 1.165)], .018, 4)


def bow():
    knots = [(0, -1.66, 2.305, .098), (.13, -1.655, 2.302, .104), (.50, -1.59, 2.27, .100), (.78, -1.42, 2.175, .086), (1.0, -1.17, 2.045, .068), (1.13, -.98, 1.945, .052), (1.175, -.90, 1.935, .05)]
    limb = spline([Vector(k) for k in knots], 12); half = [limb[i] for i in (0, 10, 26, 34, 42, 50, 58, 66, 72)]
    end = half[-1].copy(); end.xyz += (limb[-1].xyz - limb[-3].xyz).normalized() * .02; end.w = .028; half.append(end)
    row = [Vector((-q.x, q.y, q.z, q.w)) for q in half[:0:-1]] + half; tube([q.xyz for q in row], [q.w for q in row], 10)
    hook = Vector((.03, .36, 1.40)); line = []
    for s in (-1, 1):
        at = lambda q: Vector((s * q.x, q.y, q.z))
        cord = [limb[i] for i in range(len(limb)) if .140 <= limb[i].x <= .535]; cord = [cord[round(k * (len(cord) - 1) / 3)] for k in range(4)]
        p = [at(q) for q in cord]; r = [q.w + .019 for q in cord]; t0, t1 = (p[1] - p[0]).normalized(), (p[-1] - p[-2]).normalized()
        tube([p[0] - t0 * .004] + p[:1] + p[1:-1] + p[-1:] + [p[-1] + t1 * .004], [cord[0].w - .004] + r + [cord[-1].w - .004], 12)
        q = limb[-6]; t = (at(limb[-5]) - at(limb[-7])).normalized(); turned([(at(q) - t * .027, t, .06), (at(q), t, .076), (at(q) + t * .027, t, .06)], 8)
        line.append(at(q) + Vector((0, .05, 0)))
    tube([line[0], (-hook.x, hook.y, hook.z), (0, .374, 1.394), hook, line[1]], .019, 4)


def winch():
    for s in (-1, 1):
        rod((s * .55, 1.42, 1.16), (s * .92, 1.42, 1.16), .048, 8); rod((s * .48, 1.42, 1.16), (s * .56, 1.42, 1.16), .125, 14)
        rod((s * .885, 1.42, 1.16), (s * .975, 1.42, 1.16), .062, 10); rod((s * .93, 1.42, 1.16), (s * .93, 1.40, 1.375), .038, 6); rod((s * .93, 1.40, 1.357), (s * 1.03, 1.40, 1.36), .034, 6)
    turned([((x, 1.42, 1.16), X, r) for x, r in ((-.485, .109), (0, .114), (.485, .109))], 14)


def wheel():
    c = lambda x: ((x, -1.12, .5), X); ring = lambda rows, n: turned([(*c(x), r) for x, r in rows], n)
    ring(((.796, .484), (.813, .5), (1.287, .5), (1.302, .484), (1.306, .462), (1.336, .455), (1.336, .40), (1.319, .386)), 28)
    ring(((.775, .125), (.80, .13)), 10); ring(((1.31, .135), (1.349, .131), (1.351, .105), (1.402, .105), (1.415, .09)), 12)
    box((1.30, 1.342), (-1.205, -1.035), (.12, .88))
    for i in range(12):
        a = math.pi / 12 + math.pi / 6 * i; dome((1.334, -1.12 + .425 * math.sin(a), .5 + .425 * math.cos(a)), X, .027, .85, 5, .55)


def bolt():
    lift = OVER * .045; end = REAR + SLOPE * 3.05 + lift; rod(REAR + SLOPE * .1 + lift, end, .046, 10, .012)
    turned([(end + SLOPE * d, SLOPE, r) for d, r in ((-.10, .052), (-.085, .06), (.10, .056), (.2, .04))], 10); base = end + SLOPE * .02
    right = [(.052, .13), (.175, -.17), (.098, .24), (.004, .76)]; line = right + [(-x, d) for x, d in reversed(right)]; ridge = [(.12, .060), (.15, .064), (.26, .060), (.76, .004)]
    v = [base + X * x + SLOPE * d for x, d in line] + [base + SLOPE * d + OVER * h * k for k in (1, -1) for d, h in ridge]
    solid(v, [q for o in (8, 12) for i in range(3) for q in ((i, i + 1, o + i + 1, o + i), (7 - i, o + i, o + i + 1, 6 - i))])


def cull():
    """Leave out faces that no ray leaves: they lie inside or against the rest of the part."""
    tree = BVHTree.FromBMesh(bm); rays = [Vector((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(5) for h in [.12 + .2 * j] for a in [2 * math.pi * k / 12 + j for k in range(12)]]; gone = []
    for f in bm.faces:
        turn = Z.rotation_difference(f.normal); m = f.calc_center_median(); co = [v.co for v in f.verts]
        spots = [m] + [m.lerp(p, k) for p in co + [(a + b) / 2 for a, b in zip(co, co[1:] + co[:1])] for k in (.5, .93)]
        if not any(tree.ray_cast(p + f.normal * .003, turn @ r)[0] is None for p in spots for r in rays): gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES'); return len(gone)


for part in parts:
    high = load_high(os.path.join(src, part + '-high.glb')); bm = bmesh.new(); globals()[part](); bm.normal_update(); print(part, 'hidden faces', cull())
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(part + '_light'); bm.to_mesh(me); bm.free(); low = bpy.data.objects.new(part + '_light', me); bpy.context.scene.collection.objects.link(low)
    bake_from_high(high, low, out, 2048 if part in ('body', 'wheel') else 1024, .022, .07, angle=40); export(low, high, out, part + '-light')
