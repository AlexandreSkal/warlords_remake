"""Light parts of the Gobshooter: planned faces with the sizes of its solid, detail baked from it (T675).

blender -b --factory-startup -P make_light.py -- <dir with *-high.glb> <out dir> [part,part] [--shape]

Shapes and bake are those of the Dwarf Ballista (../../../dwarves/ballista/light/make_light.py); places come from
art/concepts/orcs/gobshooter/machine_plan.py. Metres, front -Y, ground 0. --shape: no bake, only counts.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BALLISTA = os.path.join(HERE, '../../../dwarves/ballista/light/make_light.py')
args = sys.argv[sys.argv.index('--') + 1:]; SHAPE = '--shape' in args; args = [a for a in args if a != '--shape']
src, out = args[:2]; parts = args[2].split(',') if len(args) > 2 else ['body', 'bow', 'winch', 'wheel', 'seat']; sys.argv = ['x', '--', src, out]
code = open(BALLISTA).read(); shapes, tail = code.split('\ndef body():')[0], code[code.index('\ndef cull():'):code.index('\nfor part in parts:')]
wanted = parts; __file__ = BALLISTA; exec(compile(shapes + '\n' + tail, BALLISTA, 'exec')); parts = wanted
sys.path[:0] = [os.path.join(HERE, '../../../../concepts/orcs/gobshooter')]
from machine_plan import *
V = Vector


def cull():
    """As that of the Ballista, but it looks at a point for every 4 cm of a face and into its corners: a long strip that shows only in its middle must stay."""
    tree = BVHTree.FromBMesh(bm); rays = [V((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(5) for h in [.12 + .2 * j] for a in [2 * math.pi * k / 12 + j for k in range(12)]]; gone = []
    for f in bm.faces:
        turn = Z.rotation_difference(f.normal); ways = [turn @ r for r in rays]; co = [v.co for v in f.verts]; m = f.calc_center_median(); spots = [m] + [m.lerp(p, k) for p in co for k in (.5, .93, .985)]
        for a, b, c in [(co[0], co[i], co[i + 1]) for i in range(1, len(co) - 1)]:
            n = min(max(2, math.ceil(max((a - b).length, (b - c).length, (c - a).length) / .04)), 60); spots += [a + (b - a) * ((i + .33) / n) + (c - a) * ((j + .33) / n) for i in range(n) for j in range(n - i)]
        if not any(tree.ray_cast(p + f.normal * .003, r)[0] is None for p in spots for r in ways): gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES'); return len(gone)


def along(x_z, y0, y1):
    """An outline in (x, z) drawn out along y."""
    n = len(x_z); solid([(x, y, z) for y in (y0, y1) for x, z in x_z], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)])


def body():
    b, g, top = BEAM + .012, GROOVE - .006, TOP + RAIL
    along([(-b, LOW), (b, LOW), (b, top), (g, top), (g, FLOOR), (-g, FLOOR), (-g, top), (-b, top)], NOSE + .1, TAIL - .03)
    for s in (-1, 1):
        for y, LOZENGE in zip(LOZENGES, PLATES):
            c = (TOP + LOW) / 2 - .035
            prism(sorted((s * (BEAM - .01), s * (BEAM + .024))), [(y + a, c + b) for a, b in LOZENGE])
        strap(sorted((s * .112, s * .193)), [(BOW_Y + GRIP, TOP), (BOW_Y + GRIP, BOW_Z + GRIP), (BOW_Y - GRIP, BOW_Z + GRIP), (BOW_Y - GRIP, BOW_Z - GRIP), (NOSE - .030, BOW_Z - GRIP - .02), (NOSE - .030, LOW - .06)][::-1], .032)
        prism(sorted((s * CHEEK, s * (CHEEK + .045))), CHEEKS); prism(sorted((s * .075, s * .118)), LEG)
        rod((s * (AXLE - .05), WHEEL_Y, R), (s * (WHEEL_IN + .01), WHEEL_Y, R), .141, 8); y, z = WINCH; rod((s * (CHEEK + .03), y, z), (s * (CHEEK + .060), y, z), .085, 8)
    box((-BEAM - .035, BEAM + .035), (NOSE - .035, NOSE + .20), (LOW - .035, TOP - .02), .012); box((-.100, .100), (NOSE - .075, NOSE - .02), (LOW + .005, TOP - .055))
    rod((-.170, NOSE - .110, .790), (.170, NOSE - .110, .790), .046, 6); rod((0, NOSE - .06, LOW + .115), (0, NOSE - .125, LOW + .115), .054, 6)
    for s in (-1, 1): tube([V((s * x, NOSE + y, z)) for x, y, z in ((.150, -.045, .895), (.135, -.140, .850), (.110, -.158, .765), (.088, -.098, .708))], [.040, .036, .030, .014], 4); tube([V((s * x, NOSE + y, z)) for x, y, z in ((.142, -.035, .500), (.105, -.122, .552), (.066, -.100, .640))], [.034, .028, .011], 4)
    box((-AXLE, AXLE), (WHEEL_Y - .10, WHEEL_Y + .10), (R - .095, R + .095)); box((-BEAM - .06, BEAM + .06), (WHEEL_Y - .125, WHEEL_Y + .125), (R - .12, LOW + .10))
    box((-.095, .095), (1.50, 1.56), (.02, .56)); box((-.20, .20), (1.40, 1.80), (0, .035)); box((-CHEEK, CHEEK), (1.60, 1.70), (TOP - .01, TOP + .15)); box((-BEAM - .016, BEAM + .016), (TAIL - .05, TAIL + .016), (LOW - .012, TOP + .02)); rod((-CHEEK, 1.12, TOP + .06), (CHEEK, 1.12, TOP + .06), .032, 5)


def winch():
    y, z = WINCH; rod((-CHEEK, y, z), (CHEEK, y, z), .134, 12)
    for s in (-1, 1):
        o = [(y + r * math.cos(a), z + r * math.sin(a)) for k in range(TEETH) for f, r in ((-.14, .86 * GEAR_R), (.18, GEAR_R), (.54, GEAR_R)) for a in [2 * math.pi * (k + f) / TEETH]]
        prism(sorted((s * GEAR_X, s * (GEAR_X + .062))), o); turned([((s * x, y, z), (s, 0, 0), r) for x, r in ((GEAR_X + .06, .080), (GEAR_X + .095, .076))], 9)
        rod((s * .20, y, z), (s * .28, y, z), .042, 6)
    rod((-GEAR_X - .118, y, z), (-GEAR_X - .05, y, z), .042, 6); rod((GEAR_X + .05, y, z), (CRANK_X, y, z), .042, 6)
    turned([((x, y, z), X, r) for x, r in ((CRANK_X - .050, .060), (CRANK_X + .050, .058))], 8); a, b = V((CRANK_X, y, z)), V((CRANK_X, y + .10, z - .30))
    rod(a, b, .034, 5); rod(b - V((.048, 0, 0)), b + V((.050, 0, 0)), .047, 6); turned([(b + V((x, 0, 0)), X, r) for x, r in ((.04, .036), (.25, .036), (.253, .046), (.285, .044))], 6)


def wheel():
    w, o = WHEEL_IN, WHEEL_OUT; ring = lambda rows, n: turned([((x, WHEEL_Y, R), X, r) for x, r in rows], n)
    ring(((w - .012, R - .075), (w - .008, R), (o + .008, R), (o + .012, R - .066), (o - .030, R - .076)), 26)                 # the grooves of the tread are in the picture
    ring(((w - .02, .148), (w + .01, .150)), 9); ring(((o - .032, .172), (o + .016, .168), (o + .020, .122), (o + .035, .118), (o + .036, .072), (o + .112, .068)), 11)


def bow():
    limb = spline(LIMB, 12); line = [V(p[:3]) for p in limb]; thick = [p[3] for p in limb]; pick = [0, 12, 22, 32, 42, 52, 62, 72]; mirror = lambda p: V((-p.x, p.y, p.z))
    tube([mirror(line[i]) for i in pick[:0:-1]] + [line[i] for i in pick], [thick[i] for i in pick[:0:-1]] + [thick[i] for i in pick], 8)
    box((-.237, .237), (BOW_Y - GRIP, BOW_Y + GRIP), (BOW_Z - GRIP, BOW_Z + GRIP))
    for m in (lambda p: p, mirror):
        p = [m(q) for q in line]; bound = [i for i, q in enumerate(line) if BOUND[0] <= q.x <= BOUND[1]]; at = [bound[round(k * (len(bound) - 1) / 4)] for k in range(5)]; e0, e1 = (p[at[0]] - p[at[1]]).normalized(), (p[at[-1]] - p[at[-2]]).normalized()
        tube([p[at[0]] + e0 * .045] + [p[i] for i in at] + [p[at[-1]] + e1 * .020], [thick[at[0]] + .005] + [thick[i] + .036 for i in at] + [thick[at[-1]] + .005], 10)
        d = (p[-1] - p[-3]).normalized(); turned([(m(KNOB) + d * BALL * h, d, BALL * r) for h, r in ((-.97, .22), (-.66, .75), (0, 1.0), (.62, .78), (.96, .25))], 9)
        turned([(p[-1] + d * k, d, r) for k, r in ((-.050, .060), (-.030, .083), (.016, .078), (.024, .055))], 8)
        a, b = m(TIP), m(RING); t = (b - a).normalized(); tube([a - t * .01, a + t * .09, b - t * .09, b], [.036, STRING + .003, STRING + .003, .034], 5)


def seat():
    g = seat_shell(3, 5); keep = (0, 1, 2, 4, 6, 7, 8); g = [[V(r[j]) for j in keep] for r in g]; n, m = len(g), len(keep); thick = .038; v, f = [], []
    def normal(i, j):
        a, b = g[min(i + 1, n - 1)][j] - g[max(i - 1, 0)][j], g[i][min(j + 1, m - 1)] - g[i][max(j - 1, 0)]; return b.cross(a).normalized()
    for k in (1, -1): v += [g[i][j] + normal(i, j) * thick * .5 * k * (1.35 if i in (0, n - 1) or j in (0, m - 1) else 1) for i in range(n) for j in range(m)]
    for i in range(n - 1):
        for j in range(m - 1): q = [i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]; f += [tuple(q), tuple(a + n * m for a in q)]
    edge = [i * m for i in range(n)] + [(n - 1) * m + j for j in range(1, m)] + [i * m + m - 1 for i in range(n - 2, -1, -1)] + list(range(m - 2, 0, -1)); f += [(a, b, b + n * m, a + n * m) for a, b in zip(edge, edge[1:] + edge[:1])]
    solid(v, f)
    c = cloth_sheet(3, 9); rows = (2, 3, 5, 7, 8); k = len(rows); v = [V(c[i][j]) + V((0, d, 0)) for d in (-.007, .008) for i in rows for j in range(3)]; q = lambda i, j: i * 3 + j; f = []
    for i in range(k - 1):
        for j in range(2): a = [q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)]; f += [tuple(a), tuple(x + 3 * k for x in a)]
    edge = [q(i, 0) for i in range(k)] + [q(k - 1, 1)] + [q(i, 2) for i in range(k - 1, -1, -1)] + [1]; f += [(a, b, b + 3 * k, a + 3 * k) for a, b in zip(edge, edge[1:] + edge[:1])]; solid(v, f)
    rod((-.30, BACK_TOP[0] + .012, BACK_TOP[1] + .020), (.30, BACK_TOP[0] + .012, BACK_TOP[1] + .020), .027, 6)
    box((-.215, .215), (SEAT_Y - .22, SEAT_Y + .24), (TOP + RAIL + .004, SEAT_Z + .01)); box((-GROOVE + .012, GROOVE - .012), (SEAT_Y - .24, SEAT_Y + .24), (FLOOR + .006, SEAT_Z - .02))
    for s in (-1, 1): p = V((s * (RING.x - .012), RING.y, RING.z)); turned([(p - Z * .013, Z, .046), (p + Z * .013, Z, .046)], 6); box(sorted((s * .235, s * .29)), (RING.y - .02, RING.y + .02), (RING.z - .02, RING.z + .02))
    a, b = V((0, SEAT_Y + .27, TOW_Z)), V((0, WINCH[0] - .07, WINCH[1] - .085)); t = (b - a).normalized(); tube([a - t * .05, a + t * .12, b], [.044, .036, .022], 5)


if __name__ == '__main__':
    total = 0
    for part in parts:
        if SHAPE: bpy.ops.wm.read_factory_settings(use_empty=True)
        else: high = load_high(os.path.join(src, part + '-high.glb'))
        bm = bmesh.new(); globals()[part](); bm.normal_update(); gone = cull(); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); me = bpy.data.meshes.new(part + '_light'); bm.to_mesh(me); bm.free(); low = bpy.data.objects.new(part + '_light', me); bpy.context.scene.collection.objects.link(low)
        n = sum(len(p.vertices) - 2 for p in me.polygons); total += n * (2 if part == 'wheel' else 1); print('PART', part, n, 'triangles, hidden faces', gone)
        if not SHAPE: bake_from_high(high, low, out, 2048 if part == 'body' else 1024, .045 if part == 'seat' else .022, .11 if part == 'seat' else .07, angle=40); export(low, high, out, part + '-light')
    print('MACHINE', total)
