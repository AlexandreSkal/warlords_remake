"""Light parts of the Catapult: planned faces with the sizes of its solid, detail baked from it (T501).

blender -b --factory-startup -P make_light.py -- <dir with *-high.glb> <out dir> [part,part] [plan]

Sizes come from art/concepts/dwarves/asca/build_machine.py; shapes as in ../../asba/light/make_light.py.
Same places as the solid (1 = a wheel diameter, 0.70 m; front -Y, ground 0), so the parts fit without
moving them. Flat rivets exist only in the pictures. `plan` counts triangles without baking.
Writes <part>-light.glb and .blend, prints STATS.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../dwarf-infantry/light')]
from bake import bake_from_high, export, load_high

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; os.makedirs(out, exist_ok=True)
parts = args[2].split(',') if len(args) > 2 else ['body', 'arm', 'weight', 'sling', 'ball', 'winch', 'wheel']
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); bm = high = None
arm_z = lambda y: 3.16 - .15 * (y + .5)
PIN = Vector((0, -1.38, arm_z(-1.38) - .02)); TIP = Vector((0, 2.74, arm_z(2.74) - .10)); NECK = TIP - Z * .56


def solid(verts, faces):
    """Add one shape and wind it outwards."""
    v = [bm.verts.new(p) for p in verts]; f = [bm.faces.new([v[i] for i in q]) for q in faces]; bmesh.ops.recalc_face_normals(bm, faces=f); return f


def box(x, y, z): solid([(a, b, c) for a in sorted(x) for b in sorted(y) for c in z], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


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


def turned(rows, n, caps=(True, True)):
    """Rings (centre, axis, radius) joined to a skin; radius 0 is a point. Flat sides cut the circle half in, half out."""
    k = .5 * (1 + 1 / math.cos(math.pi / n)); v, rings, side = [], [], None
    for c, t, r in rows:
        t = Vector(t).normalized(); side = side or t.cross(Z if abs(t.z) < .9 else X); side = (side - t * side.dot(t)).normalized(); up = t.cross(side); at = len(v)
        if r: v += [Vector(c) + k * r * (math.cos(2 * math.pi * (i + .5) / n) * side + math.sin(2 * math.pi * (i + .5) / n) * up) for i in range(n)]
        else: v.append(Vector(c))
        rings.append([at + i for i in range(n)] if r else [at] * n)
    f = [tuple(dict.fromkeys((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))) for a, b in zip(rings, rings[1:]) for i in range(n)]
    solid(v, f + [tuple(q) for q, cap in zip((rings[0], rings[-1]), caps) if cap and q[0] != q[1]])


def across(rows, y, z, n, caps=(True, True)): turned([((x, y, z), X, r) for x, r in rows], n, caps)


def dome(at, normal, r, high, n):
    d = Vector(normal).normalized(); at = Vector(at); turned([(at - d * .004, d, r), (at + d * high * r * .75, d, r * .6)], n, (False, True))


def ring(points, r, n):
    """A closed round bar through points."""
    p = [Vector(q) for q in points]; m = len(p); mid = sum(p, Vector()) / m; v = []
    flat = (p[0] - mid).cross(p[m // 4] - mid).normalized()
    for q in p:
        d = (q - mid).normalized(); v += [q + 1.12 * r * (d * math.cos(a) + flat * math.sin(a)) for a in (2 * math.pi * (k + .5) / n for k in range(n))]
    solid(v, [(n * i + k, n * i + (k + 1) % n, n * ((i + 1) % m) + (k + 1) % n, n * ((i + 1) % m) + k) for i in range(m) for k in range(n)])


def body():
    cy, cz = -.45, .62
    for s in (-1, 1):
        box((s * .72, s * 1.02), (-1.90, 1.90), (.55, .85))
        for y in (-1.38, 1.38):
            across(((s * .74, .085), (s * 1.28, .085)), y, .5, 8, (False, False)); box((s * .75, s * 1.0), (y - .16, y + .16), (.38, .60))
        moon = [(cy + .885 * math.cos(math.pi * i / 16), cz + .735 * math.sin(math.pi * i / 16)) for i in range(17)]        # half-moon plate with its boss
        prism(sorted((s * 1.02, s * 1.155)), [(cy + .885, .42)] + moon + [(cy - .885, .42)]); dome((s * 1.15, cy, .90), (s, 0, 0), .078, .5, 8)
        t = sorted((s * .73, s * 1.0)); prism(t, [(-.72, 3.2), (-.28, 3.2), (-.22, 2.45), (-.16, 1.97), (-.82, 1.97), (-.78, 2.45)])
        for (a, b), (c, d) in (((-.82, -.66), (-1.30, -1.05)), ((-.645, -.50), (-.80, -.57)), ((-.48, -.335), (-.33, -.10)), ((-.32, -.16), (.15, .40))): prism(t, [(a, 2.03), (b, 2.03), (d, .84), (c, .84)])
        for z, lo, hi in ((1.95, -.905, -.07), (2.44, -.805, -.195)): box((s * .70, s * 1.03), (lo, hi), (z - .055, z + .055))
        prism(sorted((s * .685, s * 1.045)), [(-.80, 3.36), (-.745, 3.16), (-.255, 3.16), (-.20, 3.36), (-.285, 3.73), (-.715, 3.73)])                # cap
        for y, z in ((-.635, 3.335), (-.365, 3.335), (-.60, 3.575), (-.40, 3.575)): dome((s * 1.04, y, z), (s, 0, 0), .062, .95, 6)
        across(((s * .99, .235), (s * 1.225, .235), (s * 1.24, .218)), -.5, 2.95, 16); across(((s * 1.2, .13), (s * 1.32, .13)), -.5, 2.95, 10, (False, True))
        hollow = [(.68 + .197 * math.sin(math.radians(d)), 1.07 - .197 * math.cos(math.radians(d))) for d in (-54, -27, 0, 27, 54)]; prism(sorted((s * .78, s * .96)), [(.52, .84)] + hollow + [(.84, .84)])
    across(((-1.0, .118), (1.0, .118)), -.5, 2.95, 10, (False, False))
    for x in (-.36, .36): across(((x - .065, .185), (x + .065, .185)), -.5, 2.95, 12)
    for y in (-1.10, -.36, .28): box((-.73, .73), (y - .11, y + .11), (.60, .83))
    for s in (-1, 1):
        box((-.72, .72), (s * 1.52, s * 1.84), (.76, 1.12)); prism((-.72, .72), [(s * 1.80, 1.135), (s * 1.92, 1.135), (s * 1.99, .46), (s * 2.20, .30), (s * 2.16, .235), (s * 1.89, .40), (s * 1.82, .46)])
        for q in (-1, 1):
            prism(sorted((q * .69, q * 1.20)), [(s * 1.50, 1.22), (s * 1.955, 1.22), (s * 1.975, 1.195), (s * 2.07, .45), (s * 2.30, .285), (s * 2.255, .21), (s * 1.94, .37), (s * 1.50, .53)])
            if s > 0 or q > 0:                                               # no ring in front on the left of the picture
                x, y, r = q * .945, 1.97 + .10 * (1.22 - 1.10) / (1.22 - .45), .155; box((x - .07, x + .07), (s * (y - .03), s * (y + .115)), (1.06, 1.13))
                ring([(x + r * math.sin(a), s * (y + .088 + .0175 * (1 - math.cos(a))), 1.055 - r + r * math.cos(a)) for a in (2 * math.pi * k / 10 for k in range(10))], .036, 4)


def arm():
    beam = lambda y0, y1, w, h: prism((-w, w), [(y0, arm_z(y0) - h), (y1, arm_z(y1) - h), (y1, arm_z(y1) + h), (y0, arm_z(y0) + h)])
    beam(.70, 2.25, .088, .10); beam(-1.45, .76, .12, .132); beam(2.20, 2.66, .12, .132); a = arm_z
    for i in range(9): y = -1.18 + .23 * i; dome((0, y, a(y) + .130), (0, .15, 1), .034, .8, 5)
    prism((-.065, .065), [(2.28, a(2.28) + .10), (2.36, a(2.36) + .25), (2.46, a(2.46) + .315), (2.60, a(2.60) + .30), (2.60, a(2.60) + .235), (2.52, a(2.52) + .21), (2.56, a(2.56) + .10)])
    prism((-.075, .075), [(2.60, a(2.6) + .09), (2.80, a(2.8) + .03), (2.86, a(2.86) - .03), (2.80, a(2.8) - .10), (2.60, a(2.6) - .11)])
    ring([TIP + Vector((0, .055 * math.sin(q), -.045 + .055 * math.cos(q))) for q in (2 * math.pi * k / 8 for k in range(8))], .018, 4)
    for s in (-1, 1): across(((s * .165, .168), (s * .235, .168)), PIN.y, PIN.z, 12); across(((s * .30, .085), (s * .40, .085)), PIN.y, PIN.z, 10, (False, True))
    across(((-.31, .14), (-.295, .152), (.295, .152), (.31, .14)), PIN.y, PIN.z, 12)


def rocks(keep):
    """The stones of the high model, each one reduced on its own; what lies under the stone floor is left out."""
    b = bmesh.new(); b.from_mesh(high.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); left = set(b.verts); made = 0
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().link_edges:
                w = [v for v in e.verts if v in left]; left.difference_update(w); todo += w; part += w
        if len(part) != 642: continue                                       # an icosphere of rock()
        faces = list({f for v in part for f in v.link_faces}); at = {v: i for i, v in enumerate(part)}
        me = bpy.data.meshes.new('rock'); me.from_pydata([v.co for v in part], [], [[at[v] for v in f.verts] for f in faces]); o = bpy.data.objects.new('rock', me); bpy.context.scene.collection.objects.link(o)
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = keep / len(faces); q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        fs = [tuple(p.vertices) for p in q.polygons if (q.vertices[p.vertices[0]].co + q.vertices[p.vertices[1]].co + q.vertices[p.vertices[2]].co - 3 * LOW).dot(OUT) / 3 > -.075]
        used = sorted({i for f in fs for i in f}); new = {i: k for k, i in enumerate(used)}; v = [bm.verts.new(q.vertices[i].co) for i in used]
        for f in fs: bm.faces.new([v[new[i]] for i in f])
        bpy.data.objects.remove(o); made += 1
    b.free(); assert made == 11, made


LOW, HIGH = Vector((0, -1.90, 2.50)), Vector((0, -1.235, 2.975)); UP = (HIGH - LOW).normalized(); OUT = Vector((0, -UP.z, UP.y)); LONG = (HIGH - LOW).length


def weight():
    W, F = .56, .615; wide = lambda z: W * (1 - .24 * (max(0, 2.46 - z) / .54) ** 2.4); m = 14
    line = [(-1.18 - .66 * math.cos(math.pi * i / m), 2.52 - .605 * math.sin(math.pi * i / m)) for i in range(m + 1)] + [(-.505, 2.56), (-1.19, 2.985)]; n = len(line)
    v = [(s * wide(z), y, z) for s in (-1, 1) for y, z in line]; half = m // 2; f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    for k in (0, n): f += [(k + i, k + i + 1, k + m - i - 1, k + m - i) for i in range(half - 1)] + [(k + half - 1, k + half, k + half + 1), (k, k + m, k + m + 1, k + m + 2)]
    solid(v, f)

    def slab(x, lo, hi, d0, d1): prism(sorted(x), [(p.y, p.z) for p in (LOW + UP * lo + OUT * d0, LOW + UP * hi + OUT * d0, LOW + UP * hi + OUT * d1, LOW + UP * lo + OUT * d1)])
    slab((-F, F), -.02, .13, -.07, .055); slab((-F, F), LONG - .11, LONG + .02, -.07, .055)
    for s in (-1, 1):
        slab((s * (F - .15), s * F), .0, LONG, -.065, .062)
        for d in (.06, .24, .42, .60, .76): dome(LOW + UP * d + OUT * .06 + X * s * (F - .075), OUT, .030, .8, 4)
        box((s * (W - .03), s * (W + .045)), (-1.88, -.47), (2.465, 2.565)); strap(sorted((s * (W - .03), s * (W + .045))), [(-.49, 2.54), (-1.13, 2.965), (-1.22, 2.965)], -.085)
        across(((s * (W - .02), .125), (s * (W + .085), .125)), -1.18, 2.80, 14, (False, True)); across(((s * (W + .08), .078), (s * (W + .135), .078)), -1.18, 2.80, 8, (False, True))
        hook = [(PIN.y + .176 * math.cos(a), PIN.z + .176 * math.sin(a)) for a in (math.radians(200 - 26 * k) for k in range(11))]; strap(sorted((s * .165, s * .235)), [(-1.365, 2.955), (-1.45, 3.07)] + hook, .028)
    box((-F, F), (-.55, -.46), (2.465, 2.565)); rocks(ROCK)


def sling():
    H, R = 1.36, .345; drop = lambda t: R * max(0, math.sin(math.pi * t ** 1.62)) ** .80 + .035 * (1 - t) ** 3
    def gap(t): f = (t - .17) / (.945 - .17); return 0 if not 0 < f < 1 else 1.12 * math.sin(math.pi * f ** 1.1) ** .55
    ts, cols = (.0, .09, .17, .25, .36, .48, .60, .71, .81, .89, .945, .985), 10; v = []; m = len(ts)
    for side in (1, -1):                                                     # outer and inner skin, thicker at the hem
        for t in ts:
            w = gap(t)
            for j in range(cols + 1):
                a = math.pi / 2 + w + (2 * math.pi - 2 * w) * j / cols; hem = .031 if j in (0, cols) and w else .0185; r = max(drop(t) * 1.015 + side * hem, .004); v.append(NECK + Vector((r * math.cos(a), r * math.sin(a), -H * t)))
    at = lambda k, i, j: k * m * (cols + 1) + i * (cols + 1) + j; f = []
    for i in range(m - 1):
        f += [(at(0, i, j), at(0, i + 1, j), at(0, i + 1, j + 1), at(0, i, j + 1)) for j in range(cols)]
        if 2 <= i <= 9:
            f += [(at(1, i, j), at(1, i, j + 1), at(1, i + 1, j + 1), at(1, i + 1, j)) for j in range(cols)]
            f += [(at(0, i, 0), at(1, i, 0), at(1, i + 1, 0), at(0, i + 1, 0)), (at(0, i, cols), at(0, i + 1, cols), at(1, i + 1, cols), at(1, i, cols))]
    f.append(tuple(at(0, m - 1, j) for j in range(cols))); verts = [bm.verts.new(p) for p in v]
    for q in f: bm.faces.new([verts[i] for i in q])
    bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    top = TIP - Z * .085; turned([(top + Z * .008, Z, .033), (NECK + Z * .04, Z, .033)], 6, (True, False)); turned([(NECK + Z * d, Z, r) for d, r in ((.062, .04), (.05, .056), (-.05, .066), (-.062, .05))], 8, (True, False))
    ring([top + Vector((0, .03 * math.sin(a), .025 + .035 * math.cos(a))) for a in (2 * math.pi * k / 6 for k in range(6))], .015, 3)


def ball():
    c, r = NECK + Vector((0, .055, -1.36 * .735)), .272; k = 7; turned([(c + Z * r * math.cos(math.pi * i / k), Z, 0 if i in (0, k) else r * 1.01 * math.sin(math.pi * i / k)) for i in range(k + 1)], 12)


def winch():
    for s in (-1, 1):
        c = lambda *rows, n=12, caps=(True, True): across([(s * x, r) for x, r in rows], .68, 1.07, n, caps)
        c((.77, .19), (.97, .19)); c((1.0, .225), (1.25, .225), n=14); c((1.22, .115), (1.36, .115), n=8, caps=(False, True)); c((.028, .172), (.56, .172)); c((.555, .182), (.60, .182))
        p = lambda z: Vector((s * .87, .68, z)); turned([(p(z), Z, r) for z, r in ((1.2, .058), (1.285, .056), (1.29, .034), (1.80, .034))], 5, (False, False)); turned([(p(z), Z, r) for z, r in ((1.80, .03), (1.835, .06), (1.875, .06), (1.91, .025))], 6)
    across(((-1.24, .11), (1.24, .11)), .68, 1.07, 10, (False, False))


def wheel():
    y, z, i = -1.38, .5, 1.27; c = lambda rows, n, caps: across([(i + x, r) for x, r in rows], y, z, n, caps)
    c(((0, .484), (.016, .501), (.524, .501), (.54, .484), (.54, .406), (.516, .396)), WHEEL, (True, True)); c(((-.03, .15), (.005, .15)), 10, (True, False)); c(((.51, .105), (.585, .105), (.60, .088)), 10, (False, True))
    pin = Vector((0, math.cos(.45), math.sin(.45))); mid = Vector((i + .605, y, z)); turned([(mid + pin * d, pin, r) for d, r in ((-.215, 0), (-.07, .042), (.07, .042), (.215, 0))], 6)
    for k in range(12): a = math.pi / 12 + math.pi / 6 * k; dome((i + .538, y + .44 * math.sin(a), .5 + .44 * math.cos(a)), X, .025, .8, 4)


ROCK, WHEEL = 36, 24


def cull():
    """Leave out faces that no ray leaves: they lie inside or against the rest of the part."""
    tree = BVHTree.FromBMesh(bm); rays = [Vector((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(5) for h in [.12 + .2 * j] for a in [2 * math.pi * k / 12 + j for k in range(12)]]; gone = []
    for f in bm.faces:
        turn = Z.rotation_difference(f.normal); m = f.calc_center_median(); co = [v.co for v in f.verts]
        spots = [m] + [m.lerp(p, k) for p in co + [(a + b) / 2 for a, b in zip(co, co[1:] + co[:1])] for k in (.5, .93)]
        if not any(tree.ray_cast(p + f.normal * .003, turn @ r)[0] is None for p in spots for r in rays): gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES'); return len(gone)


REACH = {'body': (.04, .085), 'weight': (.04, .10), 'sling': (.035, .08)}   # how far out a ray starts and how far it goes
for part in parts:
    high = load_high(os.path.join(src, part + '-high.glb')); bm = bmesh.new(); globals()[part](); bm.normal_update()
    if part != 'sling': print(part, 'hidden faces', cull())                  # the pouch is a thin skin
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(part + '_light'); bm.to_mesh(me); bm.free(); low = bpy.data.objects.new(part + '_light', me); bpy.context.scene.collection.objects.link(low)
    print('PLAN', part, sum(len(p.vertices) - 2 for p in me.polygons), flush=True)
    if args[3:] == ['plan']: continue
    bake_from_high(high, low, out, 2048 if part in ('body', 'weight', 'wheel') else 1024, *REACH.get(part, (.04, .085)), angle=46); export(low, high, out, part + '-light')
