"""Light parts of the Battering Ram: planned faces with the sizes of its solid, detail baked from it (T352).

blender -b --factory-startup -P make_light.py -- <dir with *-high.glb> <out dir> [part,part]

Sizes come from art/concepts/dwarves/asba/build_parts.py, shapes and the culling of hidden faces from the
Ballista (T311). Same places as the solid (1 = a wheel diameter, 0.68 m; front -Y, ground 0), so the parts
fit without moving them. The head is made by make_light_head.py. Writes <part>-light.glb and .blend, prints STATS.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../dwarf-infantry/light'), os.path.join(HERE, '../../../daemons/daemon/light')]
from bake import bake_from_high, export, load_high, unwrap
from reduce import calm

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; os.makedirs(out, exist_ok=True)
parts = args[2].split(',') if len(args) > 2 else ['body', 'log', 'sling', 'wheel']
code = open(os.path.join(HERE, '../../ballista/light/make_light.py')).read()
shapes = code[code.index('X, Y, Z ='):code.index('def body():')] + code[code.index('def cull():'):code.index('for part in parts:')]
exec(compile(shapes, 'ballista/make_light.py', 'exec'))                    # box, turned, tube, rod, dome, cull; they draw in bm
LOG_Z, POLE_Z = 1.42, 2.57


def body():
    for s in (-1, 1):
        box((s * .62, s * .86), (-2.18, 2.18), (.72, .98))
        for y in (-2.05, .30, 2.05): box((s * .575, s * .905), (y - .165, y + .165), (.675, 1.025))
        for y in (-1.65, -.16, 1.74):                                      # frames with bolts and shields
            foot, top = Vector((s * .77, y, .80)), Vector((s * .148, y, 2.525)); d = (top - foot).normalized(); n = Vector((s * d.z, 0, -s * d.x))
            solid([p + Y * .135 * i + n * .095 * j for p in (foot, top) for i in (-1, 1) for j in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
            for k in (.17, .90): dome(foot + (top - foot) * k + n * .095, n, .058, .85, 5)
            p = foot + (top - foot) * .53 + n * .09; turned([(p + n * h, n, r) for h, r in ((0, .256), (.062, .256), (.079, .234), (.106, .10))], 14)
        for y in (-1.79, -.68, 1.51):                                      # hangers
            box((s * .73, s * .80), (y - .085, y + .085), (.46, .74)); rod((s * .70, y, .5), (s * .83, y, .5), .105, 8); rod((s * .82, y, .5), (s * .90, y, .5), .062, 5)
    for y in (-2.05, -.68, .30, 1.45, 2.05): box((-.64, .64), (y - .125, y + .125), (.73, .955))
    for x in (-.74, -.50, -.26, .26, .50, .74):
        y0 = -2.215 if abs(x) > .6 else -2.175
        turned([((x, y, .85), -Y, r) for y, r in ((y0 + .01, .100), (-2.345, .080), (-2.352, .090), (-2.560, .090), (-2.610, .072), (-3.05, .004))], 7)
    turned([((0, y, POLE_Z), Y, .118) for y in (-2.1, 2.0)], 10, caps=False)
    for s, end in ((-1, -2.24), (1, 2.14)):                                # grapnels
        o = Y * s; c = Vector((0, end, POLE_Z)); turned([(c + o * h, o, r) for h, r in ((-.20, .162), (-.15, .160), (.07, .152), (.10, .124))], 10); dome(c + o * .10, o, .062, .8, 6)
        for m in (-1, 1):
            tube([c + Vector((m * x, 0, z)) + o * h for x, h, z in ((.10, .06, .02), (.21, .08, .055), (.285, .11, .13), (.285, .15, .215), (.225, .19, .275), (.165, .21, .29))], [.058, .054, .048, .038, .023, .006], 5)
            tube([c + Vector((m * x, 0, z)) + o * h for x, h, z in ((.05, .06, -.09), (.105, .135, -.20), (.085, .17, -.29))], [.045, .026, .005], 4)


def log():
    turned([((0, y, LOG_Z), Y, r) for y, r in ((-2.95, .274), (-1.9, .278), (-.6, .272), (.5, .280), (1.56, .274))], 14, caps=False)
    turned([((0, y, LOG_Z), Y, r) for y, r in ((1.543, .255), (1.548, .327), (1.622, .327), (1.628, .298), (1.912, .298), (1.918, .327), (1.992, .327), (1.998, .254), (2.41, .243), (2.434, .230))], 14)


def sling():
    y = -1.07; turned([((0, y + d, POLE_Z), Y, r) for d, r in ((-.165, .138), (-.135, .183), (.135, .183), (.165, .138))], 12, caps=False)
    turned([((0, y + d, LOG_Z), Y, r) for d, r in ((-.165, .312), (-.135, .360), (.135, .360), (.165, .312))], 14, caps=False)
    for s in (-1, 1): tube([(s * .10, y + s * .10, POLE_Z - .08), (s * .055, y + s * .062, POLE_Z - .22), (s * .014, y + s * .044, POLE_Z - .42), (s * .014, y + s * .044, 1.83)], .040, 5)
    ring = [(.098 * math.cos(a), y + .137 * math.sin(a)) for a in (math.pi / 4 * k for k in range(8))]; n = 8       # lashing over the log
    solid([(*p, z) for z in (1.775, 1.925) for p in ring], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)])
    for x, dy, far in ((.155, .12, .17), (-.14, -.12, .13)):               # loose ends
        z = LOG_Z - math.sqrt(.329 ** 2 - x ** 2); tube([(x * 1.5, y + dy * .6, z + .07), (x, y + dy, z - .06), (x, y + dy, z - .15), (x, y + dy, z - .14 - far)], [.028, .030, .034, .052], 4)


def wheel():
    ring = lambda rows, n: turned([((x, -1.79, .5), X, r) for x, r in rows], n)
    ring(((.92, .499), (1.166, .503), (1.18, .488)), 24); ring(((.884, .13), (.93, .135)), 8); ring(((1.17, .135), (1.222, .131)), 12); ring(((1.21, .084), (1.338, .078)), 8)
    for i in range(8):
        a = math.pi / 8 + math.pi / 4 * i; dome((1.172, -1.79 + .31 * math.sin(a), .5 + .31 * math.cos(a)), X, .036, .85, 4, .55)


for part in parts:
    high = load_high(os.path.join(src, part + '-high.glb')); bm = bmesh.new(); globals()[part](); bm.normal_update(); print(part, 'hidden faces', cull())
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(part + '_light'); bm.to_mesh(me); bm.free(); low = bpy.data.objects.new(part + '_light', me); bpy.context.scene.collection.objects.link(low)
    unwrap(low, 40, .004); bake_from_high(high, low, out, 1024 if part == 'sling' else 2048, .03, .075, angle=40)
    if part == 'sling': calm()                                             # between the turns of rope the relief points away
    export(low, high, out, part + '-light')
