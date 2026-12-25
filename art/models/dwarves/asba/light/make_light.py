"""Light parts of the Battering Ram: planned faces with the sizes of its solid, detail baked from it (T404).

blender -b --factory-startup -P make_light.py -- <dir with *-high.glb> <out dir> [part,part]

Sizes come from art/concepts/dwarves/asba/build_parts.py; shapes as in ../../ballista/light/make_light.py.
Same places as the solid (1 = a wheel diameter, 0.68 m; front -Y, ground 0), so the parts fit without
moving them. Six wheels share the limit, so studs and planks of a wheel exist only in its pictures.
Writes <part>-light.glb and .blend, prints STATS. The head: make_light_head.py.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../dwarf-infantry/light'), os.path.join(HERE, '../../../daemons/daemon/light')]
from reduce import calm
from bake import bake_from_high, export, load_high

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; os.makedirs(out, exist_ok=True)
parts = args[2].split(',') if len(args) > 2 else ['body', 'log', 'sling', 'wheel']
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); bm = None
LOG_Z, POLE_Z = 1.42, 2.57


def solid(verts, faces):
    """Add one shape and wind it outwards."""
    v = [bm.verts.new(p) for p in verts]; f = [bm.faces.new([v[i] for i in q]) for q in faces]; bmesh.ops.recalc_face_normals(bm, faces=f); return f


BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def box(x, y, z): solid([(a, b, c) for a in sorted(x) for b in y for c in z], BOX)


def beam(a, b, across, wide, thick):
    a, b, u = Vector(a), Vector(b), Vector(across).normalized(); v = (b - a).normalized().cross(u)
    solid([p + u * wide / 2 * i + v * thick / 2 * j for p in (a, b) for i in (-1, 1) for j in (-1, 1)], BOX)


def turned(rows, n, caps=(True, True), squash=1):
    """Rings (centre, axis, radius) joined to a skin; radius 0 is a point. Flat sides cut the circle half in, half out."""
    k = .5 * (1 + 1 / math.cos(math.pi / n)); v, rings, side = [], [], None
    for c, t, r in rows:
        t = Vector(t).normalized(); side = side or t.cross(Z if abs(t.z) < .9 else X); side = (side - t * side.dot(t)).normalized(); up = t.cross(side); at = len(v)
        if r: v += [Vector(c) + k * r * (math.cos(2 * math.pi * (i + .5) / n) * side * squash + math.sin(2 * math.pi * (i + .5) / n) * up) for i in range(n)]
        else: v.append(Vector(c))
        rings.append([at + i for i in range(n)] if r else [at] * n)
    f = [tuple(dict.fromkeys((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))) for a, b in zip(rings, rings[1:]) for i in range(n)]
    solid(v, f + [tuple(q) for q, cap in zip((rings[0], rings[-1]), caps) if cap and q[0] != q[1]])


def tube(pts, r, n, caps=(True, True)):
    p = [Vector(q) for q in pts]; r = r if isinstance(r, (list, tuple)) else [r] * len(p)
    turned([(q, (p[min(i + 1, len(p) - 1)] - p[i]).normalized() + (p[i] - p[max(i - 1, 0)]).normalized(), r[i]) for i, q in enumerate(p)], n, caps)


def along(rows, x, z, n, caps=(True, True)): turned([((x, y, z), Y, r) for y, r in rows], n, caps)


def body():
    for s in (-1, 1):
        box((s * .62, s * .86), (-2.18, 2.18), (.72, .98))
        for y in (-2.05, .30, 2.05): box((s * .57, s * .91), (y - .17, y + .17), (.67, 1.03))
        for y in (-1.65, -.16, 1.74):                                                       # post, two bolts, shield
            foot, top = Vector((s * .77, y, .80)), Vector((s * .148, y, 2.525)); d = (top - foot).normalized(); n = Vector((s * d.z, 0, -s * d.x))
            beam(foot, top, Y, .27, .19)
            for k in (.17, .90): p = foot + (top - foot) * k + n * .095; turned([(p, n, .064), (p + n * .02, n, .06), (p + n * .05, n, .03)], 7, (False, True))
            p = foot + (top - foot) * .53 + n * .09; turned([(p, n, .254), (p + n * .06, n, .256), (p + n * .079, n, .235), (p + n * .113, n, 0)], 16, (False, False))
        for y in (-1.79, -.68, 1.51):                                                       # hanger and stub axle
            box((s * .73, s * .80), (y - .085, y + .085), (.42, .73)); turned([((s * x, y, .5), X, r) for x, r in ((.68, .09), (.93, .075))], 6, (True, False))
    for y in (-2.05, -.68, .30, 1.45, 2.05): box((-.63, .63), (y - .125, y + .125), (.73, .955))
    for x in (-.74, -.50, -.26, .26, .50, .74): along(((-3.05, 0), (-2.62, .074), (-2.565, .09), (-2.35, .087), (-2.26, .094), (-2.17 if abs(x) < .6 else -2.21, .098)), x, .85, 8, (False, False))
    along(((-2.06, .118), (1.96, .118)), 0, POLE_Z, 10, (False, False))
    for s, end in ((-1, -2.24), (1, 2.14)):                                                 # grapnel
        at = lambda x, o, z: Vector((x, end + s * o, POLE_Z + z))
        along(sorted((end + s * o, r) for o, r in ((-.202, .160), (-.145, .158), (.075, .150), (.10, .125), (.148, .035))), 0, POLE_Z, 10)
        for m in (-1, 1):
            tube([at(m * x, o, z) for x, o, z in ((.10, .06, .02), (.21, .08, .055), (.285, .11, .13), (.285, .15, .215), (.225, .19, .275), (.165, .21, .29))], [.058, .054, .048, .038, .023, 0], 5, (False, False))
            tube([at(m * x, o, z) for x, o, z in ((.05, .06, -.09), (.098, .12, -.18), (.085, .17, -.29))], [.045, .032, 0], 4, (False, False))


def log():
    along(((-3.0, .285), (-1.85, .29), (-.7, .284), (.4, .29), (1.542, .287), (1.543, .327), (1.628, .327), (1.632, .297), (1.91, .297), (1.913, .327), (1.997, .327), (1.998, .255), (2.434, .239)), 0, LOG_Z, 16, (False, True))


def sling():
    y = -1.07
    along(((y - .165, .13), (y - .13, .18), (y + .13, .18), (y + .165, .13)), 0, POLE_Z, 11, (False, False))
    along(((y - .165, .29), (y - .13, .353), (y + .13, .353), (y + .165, .29)), 0, LOG_Z, 14, (False, False))
    low = .285 + .012 + .036 * .9; knot = LOG_Z + low + .115
    for s in (-1, 1): tube([(s * .085, y + s * .09, POLE_Z - .12), (s * .05, y + s * .06, POLE_Z - .23), (s * .012, y + s * .044, POLE_Z - .42), (s * .012, y + s * .044, knot)], .039, 5, (False, False))
    turned([((0, y, knot + z), Z, r) for z, r in ((-.115, .062), (-.06, .099), (.055, .099), (.09, .062))], 8, (False, True), 1.38)
    for x, dy, far in ((.155, .12, .17), (-.14, -.12, .13)):
        z = LOG_Z - math.sqrt(low ** 2 - x ** 2); tube([(x * 1.5, y + dy * .6, z + .07), (x * 1.05, y + dy, z - .04), (x * .98, y + dy, z - .15), (x * .98, y + dy, z - .15 - far)], [.03, .03, .031, .05], 5, (False, True))


def wheel():
    ring = lambda rows, n, caps: turned([((x, -1.79, .5), X, r) for x, r in rows], n, caps)
    ring(((.92, .488), (.932, .501), (1.168, .501), (1.18, .488)), 24, (True, True))
    ring(((1.16, .137), (1.206, .137), (1.215, .125)), 10, (False, True)); ring(((1.21, .084), (1.33, .084), (1.34, .072)), 8, (False, True))


def cull():
    """Leave out faces that no ray leaves: they lie inside or against the rest of the part."""
    tree = BVHTree.FromBMesh(bm); rays = [Vector((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(5) for h in [.12 + .2 * j] for a in [2 * math.pi * k / 12 + j for k in range(12)]]; gone = []
    for f in bm.faces:
        turn = Z.rotation_difference(f.normal); m = f.calc_center_median(); co = [v.co for v in f.verts]
        spots = [m] + [m.lerp(p, k) for p in co + [(a + b) / 2 for a, b in zip(co, co[1:] + co[:1])] for k in (.5, .93)]
        if not any(tree.ray_cast(p + f.normal * .003, turn @ r)[0] is None for p in spots for r in rays): gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES'); return len(gone)


for part in parts:
    high = load_high(os.path.join(src, part + '-high.glb'))
    for im in bpy.data.images: im.name = 'source'                          # calm() looks for the light picture by its name
    bm = bmesh.new(); globals()[part](); bm.normal_update(); print(part, 'hidden faces', cull())
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(part + '_light'); bm.to_mesh(me); bm.free(); low = bpy.data.objects.new(part + '_light', me); bpy.context.scene.collection.objects.link(low)
    print('PLAN', part, sum(len(p.vertices) - 2 for p in me.polygons), flush=True)
    bake_from_high(high, low, out, 1024 if part == 'sling' else 2048, .022 if part == 'body' else .04, .085, angle=40); calm()        # the blue halves of the shields are inside out in the solid
    export(low, high, out, part + '-light')
