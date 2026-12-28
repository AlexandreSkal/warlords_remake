"""Light standard, hammer and head band of the Dwarf Hero: planned faces, detail baked from the high models (T579).

blender -b --factory-startup -P make_light_gear.py -- <dir with *-high.glb> <out dir> [piece,piece] [plan]

Sizes come from art/concepts/dwarves/dwarf-hero/views/build_parts.py: metres, front -Y, each piece as in its
high model. The cloth follows the same functions. Rivets, stitches and bevels exist only in the pictures.
`plan` counts triangles without baking. Writes <piece>-light.glb and .blend, prints STATS.
"""
import ast, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../dwarf-infantry/light'))
from bake import bake_from_high, export, load_high

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; os.makedirs(out, exist_ok=True)
pieces = args[2].split(',') if len(args) > 2 else ['standard', 'hammer', 'headband']; plan = 'plan' in args
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); bm = None

# The shapes of the cloth and of the ring, taken from the script that made the approved views
want = {'PX', 'H', 'T', 'up', 'BAR', 'HALF', 'K', 'RX', 'SLOPE', 'lerp', 'smooth', 'banner', 'tail', 'ring'}
path = os.path.join(HERE, '../../../../concepts/dwarves/dwarf-hero/views/build_parts.py')
def names(n): return {n.name} if isinstance(n, ast.FunctionDef) else {q.id for t in n.targets for q in ast.walk(t) if isinstance(q, ast.Name)} if isinstance(n, ast.Assign) else set()
C = {'math': math, 'Vector': Vector}
exec(compile(ast.Module([n for n in ast.parse(open(path).read()).body if names(n) & want], []), path, 'exec'), C)


def solid(verts, faces):
    """Add one shape and wind it outwards."""
    v = [bm.verts.new(p) for p in verts]; f = [bm.faces.new([v[i] for i in q]) for q in faces]; bmesh.ops.recalc_face_normals(bm, faces=f)


def rings(rows, caps=(True, True), leave=()):
    """Rows of points joined to a skin; a row of one point is a tip; `leave` skips sides."""
    n = max(map(len, rows)); v, at = [], []
    for r in rows: at.append([len(v) + i for i in range(n)] if len(r) > 1 else [len(v)] * n); v += r
    f = [tuple(dict.fromkeys((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))) for a, b in zip(at, at[1:]) for i in range(n) if i not in leave]
    solid(v, f + [tuple(q) for q, cap in zip((at[0], at[-1]), caps) if cap and q[0] != q[1]])


def turned(at, axis, rows, n, caps=(True, True), turn=.5):
    """(distance along the axis, radius); flat sides cut the circle half in, half out."""
    t = Vector(axis).normalized(); a = (Z if abs(t.z) < .9 else X); a = (a - t * a.dot(t)).normalized(); b = t.cross(a); k = .5 * (1 + 1 / math.cos(math.pi / n))
    rings([[Vector(at) + t * d + k * r * (math.cos(w) * a + math.sin(w) * b) for w in (2 * math.pi * (i + turn) / n for i in range(n))] if r else [Vector(at) + t * d] for d, r in rows], caps)


def cloth(point, us, vs, thick):
    """Two faces that share their rim, each half the thickness from the middle."""
    n, m = len(us), len(vs); q = [[Vector(point(u, v)) for u in us] for v in vs]; v, ids = [], {}
    for s in (-1, 1):
        for j in range(m):
            for i in range(n):
                rim = i in (0, n - 1) or j in (0, m - 1)
                if rim and s > 0: ids[s, j, i] = ids[-1, j, i]; continue
                ids[s, j, i] = len(v); v.append(q[j][i] + Y * (0 if rim else s * thick / 2))
    solid(v, [tuple(ids[s, *k] for k in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))) for s in (-1, 1) for j in range(m - 1) for i in range(n - 1)])


def standard():
    up, BAR, K = C['up'], C['BAR'], C['K']
    turned((0, 0, .18), Z, [(0, .029), (1.93, .029)], 6, (False, False))
    turned((0, 0, 0), Z, [(0, 0), (.166, .032), (.186, .0335)], 6, (False, True))
    for s in (-1, 1):
        a, b = (Vector((s * x, 0, z)) for x, z in BAR); d = (b - a).normalized()
        turned(a - d * .03, d, [(0, .0185), ((b - a).length + .02, .0185)], 6, (False, False))
        turned(b, d, [(-.036, .019), (-.012, .028), (.014, .026), (.029, 0)], 6, (False, False))
    top, side = up(80), up(106)
    face = [(0, top), (.160, side), (.072, up(209)), (-.072, up(209)), (-.160, side)]
    rings([[Vector((x, 0, z)) for x, z in face], [Vector((x, -.066, z)) for x, z in face], [Vector((x * .92, -.072, 2.232 + (z - 2.232) * .92)) for x, z in face]], (False, True))
    rear = [((0, top), .050), ((.160, side), .034), ((.036, 2.060), .040), ((-.036, 2.060), .040), ((-.160, side), .034)]
    rings([[Vector((x, 0, z)) for (x, z), _ in rear], [Vector((x, d, z)) for (x, z), d in rear], [Vector((x * .55, d + .016, 2.20 + (z - 2.20) * .86)) for (x, z), d in rear]], (False, True))
    turned((0, -.070, up(146)), -Y, [(0, .056), (.030, .045), (.050, 0)], 8, (False, False))
    cloth(C['banner'], (-1, -.72, -.46, -.22, 0, .22, .46, .72, 1), (0, .10, .24, .40, .56, .72, .87, 1), .011)
    turned((0, -.006, K), Z, [(-.046, .042), (-.024, .062), (.024, .062), (.046, .042)], 8, (False, False))
    cloth(C['tail'], (-1, 0, 1), (0, .22, .48, .74, 1), .012)


def hammer():
    q, w = lambda x: (1853 - x) / 1614, lambda y: (1022 - y) / 1614; mid = q(252); half = (q(138) - q(367)) / 2; h = half * .96
    sq = lambda x, u, s: [Vector((x, -s, mid - u)), Vector((x, s, mid - u)), Vector((x, s, mid + u)), Vector((x, -s, mid + u))]
    rings([sq(w(1306), .1075, .095), sq(w(1242), .1055, .0935), sq(w(1118), .063, .061)], (True, False))
    rings([sq(w(1120), half, h), sq(w(902), half, h)])
    turned((w(904), 0, mid), X, [(0, .0265), (.012, .0245), (w(623) - w(904), 0)], 6, (False, False))
    turned((0, 0, 0), Z, [(0, .0335), (.040, .0345)], 6)
    turned((0, 0, .040), Z, [(0, .0279), (q(457) - .040, .0279)], 6, (False, False))
    turned((0, 0, q(457)), Z, [(0, .0350), (.062, .0350)], 8, (True, False))
    for s in (-1, 1): turned((0 + w(1010), s * h, mid), (0, s, 0), [(0, .0345), (.009, .0325), (.020, 0)], 8, (False, False))


def headband():
    ring = C['ring']; H, T = C['H'], C['T'] + .0015; n = 22; at = [2 * math.pi * (i + .5) / n for i in range(n)]
    # outside, upper edge, inside; the lower edge is never seen
    rings([[ring(a, T * 1.0 + .0006, -H / 2) for a in at], [ring(a, T + .0006, H / 2) for a in at], [ring(a, .0006, H / 2) for a in at], [ring(a, .0006, -H / 2) for a in at]], (False, False))
    for s in (-1, 1):
        a = s * 1.33; out_ = (ring(a, 1, 0) - ring(a, 0, 0)).normalized(); to = (ring(a + .01, 0, 0) - ring(a - .01, 0, 0)).normalized(); to.z = 0; top = ring(a, .0015, H / 2 - .010); rows = []
        for f, wide, bow in ((0, .0150, 0), (.55, .0145, .0005), (.85, .0125, -.0020), (1, .0090, -.0045)):
            c = top - Z * .124 * f + out_ * bow; rows.append([c + to * (e * wide) + out_ * d for e, d in ((-1, 0), (1, 0), (1, .0055), (-1, .0055))])
        rings(rows, (True, True))


def part(lo, hi):
    """The part of the standard a loose shape belongs to, by its box; the same for the high and the light one."""
    x, z = (lo.x + hi.x) / 2, (lo.z + hi.z) / 2
    if hi.x - lo.x > .8: return 'banner'
    if hi.z - lo.z > 1.5: return 'pole'
    if hi.z < .19: return 'spike'
    if hi.z < 1.40: return 'tail' if hi.z - lo.z > .3 else 'knot'
    if abs(x) > .2: return 'left' if x > 0 else 'right'
    return 'boss' if hi.x - lo.x < .15 else 'yoke'


def apart(ob):
    """Move the parts of the standard away from each other, so that no ray meets a neighbour; returns the shifts."""
    order = ['pole', 'spike', 'left', 'right', 'yoke', 'boss', 'banner', 'knot', 'tail']; key = lambda co: tuple(round(c, 5) for c in co)
    b = bmesh.new(); b.from_mesh(ob.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); seen, where, found = set(), {}, set()
    for v in b.verts:
        if v in seen: continue
        todo, shape = [v], []; seen.add(v)
        while todo:
            a = todo.pop(); shape.append(a.co.copy())
            for e in a.link_edges:
                o = e.other_vert(a)
                if o not in seen: seen.add(o); todo.append(o)
        name = part(*(Vector([f(c[i] for c in shape) for i in range(3)]) for f in (min, max))); found.add(name)
        for co in shape: where[key(co)] = 3 * order.index(name)
    b.free(); assert found == set(order), (ob.name, set(order) - found)
    move = np.zeros((len(ob.data.vertices), 3)); near = lambda co: next(where[k] for k in (key(co + Vector((i, j, l)) * 1e-5) for i in (0, -1, 1) for j in (0, -1, 1) for l in (0, -1, 1)) if k in where)
    move[:, 0] = [near(v.co) for v in ob.data.vertices]; shift(ob, move); return move


def shift(ob, move):
    a = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', a); ob.data.vertices.foreach_set('co', a + move.ravel()); ob.data.update()


for piece in pieces:
    if plan: bpy.ops.wm.read_factory_settings(use_empty=True)
    else: high = load_high(os.path.join(src, piece + '-high.glb'))
    bm = bmesh.new(); globals()[piece](); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=[])
    print('PLAN', piece, sum(len(f.verts) - 2 for f in bm.faces), flush=True)
    if plan: continue
    me = bpy.data.meshes.new(piece + '_light'); bm.to_mesh(me); bm.free(); low = bpy.data.objects.new(piece + '_light', me); bpy.context.scene.collection.objects.link(low)
    if piece == 'standard':
        # the folds of the light cloth lie up to 4 cm from the real ones: rays start well outside, with the parts apart
        apart(high); move = apart(low); bake_from_high(high, low, out, 1024, .045, .100, angle=42); shift(low, -move)
    else: bake_from_high(high, low, out, 1024, .010, .030, angle=42)
    export(low, high, out, piece + '-light')
