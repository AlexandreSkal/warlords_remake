"""Build the light helm and poleaxe of the Dwarf Lord from the high detail models (T210).

blender -b -P make_light_gear.py -- <helmet|poleaxe> <high.glb> <out dir>

Few, planned faces measured on the high model, then its detail is baked with the
bake.py of the Dwarf Infantry (T165). Axes: front +X, up +Z; the blades point to +Y and -Y.
Writes <piece>-light.glb, <piece>-light.blend and prints STATS.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

piece, src, out = sys.argv[sys.argv.index('--') + 1:][:3]
os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, load_high, export

high = load_high(src)
tree = BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())
bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p)); hair = bm.faces.layers.int.new('hair')


def ray(origin, direction):
    h = tree.ray_cast(Vector(origin), Vector(direction).normalized())[0]; return None if h is None else np.array(h)


def skin(rows, loop=True):
    """Quads between rows of points; returns the rows of vertices."""
    rows = [[V(p) for p in r] for r in rows]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a) if loop else len(a) - 1): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    return rows


def fan(ring, p):
    c = V(p)
    for i in range(len(ring)): bm.faces.new((ring[i], ring[(i + 1) % len(ring)], c))


def plate(outline, front, back):
    """Flat piece with an outline; front and back give the two points of each corner."""
    a, b = [V(front(*q)) for q in outline], [V(back(*q)) for q in outline]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[j], a[i], b[i], b[j]))


def helmet():
    seg, cx, ax, ay = 16, .070, .2185, .188                                # brow band: centre and half sizes
    A = [2 * math.pi * (i + .5) / seg for i in range(seg)]
    ring = lambda z, k: [(cx + ax * k * math.cos(t), ay * k * math.sin(t), z) for t in A]
    r = skin([ring(.20, .70), ring(.03, .90), ring(.018, 1), ring(.080, 1), ring(.084, .955), ring(.150, .89), ring(.200, .765), ring(.236, .56)])
    fan(r[-1], (cx, 0, .254)); fan(r[0], (cx, 0, .215))
    def half(x, z, q=50):                                                     # half width of the hair at a point of the side view
        w = [abs(h[1]) for s in (1, -1) for dx in (-.012, 0, .012) for dz in (-.012, 0, .012) if (h := ray((x + dx, s, z + dz), (0, -s, 0))) is not None]
        return np.percentile(w, q) if w else .02
    def reach(p, d):                                                       # last hair met from outside along the middle
        h = [np.dot(q - p, d) for y in (-.03, 0, .03) if (q := ray(p + d * 1.2 + np.array([0, y, 0]), -d)) is not None]; return np.median(h)
    rows = []; F = (.02, .45, .86)
    def section(p0, p1, foot=.94):                                                 # eight points round the hair between its inner and outer edge
        at = [p0 + (p1 - p0) * f for f in F]; w = [half(*(p0 + (p1 - p0) * max(f, .20))[[0, 2]], 50 if foot > .9 else 8) * k for f, k in zip(F, (foot, 1, 1))]
        rows.append([p0] + [q + np.array([0, b, 0]) for q, b in zip(at, w)] + [p1] + [q - np.array([0, b, 0]) for q, b in zip(at[::-1], w[::-1])])
    c = np.array([cx, 0, .06])
    for deg in (16, 26, 38, 54, 72, 90, 107, 124, 140, 156):                        # crest, seen from the middle of the skull
        t = math.radians(deg); d = np.array([math.cos(t), 0, math.sin(t)]); inner = 1 / math.hypot(d[0] / .185, d[2] / .163)
        section(c + d * inner, c + d * reach(c, d), {16: .3, 26: .6}.get(deg, .94))
    for z in (.07, -.04, -.16, -.28, -.40):                                # mane
        x1 = np.median([ray((-1, y, z), (1, 0, 0))[0] for y in (-.05, 0, .05)]); back = np.median([h[0] for y in (-.05, 0, .05) if (h := ray((.0, y, z), (-1, 0, 0))) is not None])
        section(np.array([max(min(back, -.05), -.13) if z < .02 else -.12, 0, z]), np.array([x1, 0, z]))
    first = set(bm.faces); v = skin(rows); fan(v[0], np.mean(rows[0], 0)); fan(v[-1], np.mean(rows[-1], 0))
    x0, x1, w = rows[-1][0][0], rows[-1][4][0], rows[-1][2][1]
    for i, tip in enumerate((-.462, -.496, -.478, -.499, -.466)):          # five locks hang from the end
        y, h = w * (i - 2) * .40, w * .23
        fan([V(q) for q in ((x0, y - h, -.39), (x1, y - h, -.39), (x1, y + h, -.39), (x0, y + h, -.39))], ((x0 + x1) / 2 - .022, y * 1.04, tip))
    for f in set(bm.faces) - first: f[hair] = 1
    side = [(.105, .03), (.119, -.022), (.125, -.177), (.168, -.237), (.230, -.258), (.262, -.237), (.262, -.076), (.223, -.062), (.189, -.022), (.215, .03)]
    for s in (1, -1):                                                      # cheek plates
        def at(x, z, inside):
            x, z = np.clip(x, .13, .252), np.clip(z, -.245, .0); z = min(z, -.09) if x > .2 else z
            o = ray((x, s, z), (0, -s, 0)); return o[1] - s * (.024 if inside else 0)
        plate(side, lambda x, z: (x, at(x, z, False), z), lambda x, z: (x, at(x, z, True), z))
    front = lambda z: np.median([ray((1, y, z), (-1, 0, 0))[0] for y in (-.012, .012)])
    plate([(-.025, .118), (-.019, -.04), (0, -.071), (.019, -.04), (.025, .118)], lambda y, z: (front(np.clip(z, -.03, .10)), y, z), lambda y, z: (front(np.clip(z, -.03, .10)) - .038, y, z))


def poleaxe():
    seg = 8; A = [2 * math.pi * (i + .5) / seg for i in range(seg)]; k = 1.05                     # eight sides cut the circle: a little wider
    ring = lambda z, r: [(r * k * math.cos(t), r * k * math.sin(t), z) for t in A]
    r = skin([ring(-.499, .0245), ring(-.468, .0255), ring(-.466, .0225), ring(0, .0225), ring(.425, .0225), ring(.455, .0205), ring(.490, .0130)])
    fan(r[0], (0, 0, -.5)); fan(r[-1], (0, 0, .5))
    sock = [(.031, .0265), (-.031, .0265), (-.031, -.0265), (.031, -.0265)]; a = skin([[(x, y, z) for x, y in sock] for z in (.314, .424)])
    bm.faces.new(a[0]); bm.faces.new(a[1])
    top = np.array([(.020, .419), (.052, .430), (.069, .454), (.072, .497)]); bottom = np.array([(.020, .317), (.055, .2975), (.077, .263), (.0925, .2225), (.094, .174)])
    edge = np.array([(.072, .497), (.108, .476), (.1425, .435), (.1675, .379), (.1735, .325), (.155, .266), (.13, .212), (.094, .174)])   # read from the front view
    def walk(p):
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; return lambda t: np.array([np.interp(t * d[-1], d, p[:, i]) for i in (0, 1)])
    T, B, E = walk(top), walk(bottom), walk(edge); R = lambda t: T(0) * (1 - t) + B(0) * t
    S = lambda u, t: (1 - t) * T(u) + t * B(u) + (1 - u) * R(t) + u * E(t) - ((1 - u) * ((1 - t) * T(0) + t * B(0)) + u * ((1 - t) * T(1) + t * B(1)))
    us, ts = (0, .35, .72, 1), np.linspace(0, 1, 8)
    for s in (1, -1):
        def half(q):
            x = [abs(h[0]) for g in (1, -1) for dy in (-.006, 0, .006) if (h := ray((g, s * (q[0] + dy), q[1]), (-g, 0, 0))) is not None and abs(h[0]) < .03]
            return max(np.median(x) if x else .003, .003)
        rim = [V((0, s * S(1, t)[0], S(1, t)[1])) for t in ts]; faces = []
        for g in (1, -1): faces.append([[V((g * half(S(u, np.clip(t, .04, .96))), s * S(u, t)[0], S(u, t)[1])) for t in ts] for u in us[:-1]] + [rim])
        for rows in faces:
            for a, b in zip(rows, rows[1:]):
                for i in range(len(ts) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        for j in (0, -1):                                                  # upper and lower outlines
            for a, b, c, d in zip(faces[0], faces[0][1:], faces[1], faces[1][1:]):
                q = [a[j], b[j], d[j], c[j]]; bm.faces.new([v for i, v in enumerate(q) if v not in q[:i]])


{'helmet': helmet, 'poleaxe': poleaxe}[piece]()
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new(piece + '_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new(piece + '_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, *{'helmet': (.03, .07), 'poleaxe': (.012, .03)}[piece])
if piece == 'helmet':                                                      # Tripo made the horsehair stronger than the approved blue
    root = os.path.dirname(os.path.abspath(__file__))
    while not os.path.exists(os.path.join(root, 'content/art/unit-standard.json')): root = os.path.dirname(root)
    pic = bpy.data.images.load(os.path.join(root, 'content/art/dwarves/dwarf-lord/views/helmet/v001/left.png')); f = _pixels(pic)[..., :3]
    img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3]
    n = a.shape[0]; uv = me.uv_layers.active.data; hairy = np.zeros((n, n), bool); me.calc_loop_triangles(); tag = [d.value for d in me.attributes['hair'].data]
    for t in me.loop_triangles:                                            # texels of crest and mane
        if not tag[t.polygon_index]: continue
        q = np.array([uv[l].uv[:] for l in t.loops]) * n; m = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 3, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, n)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = 2.5 / max(np.ptp(q[:, 0]), np.ptp(q[:, 1]), 1)
        hairy[y0:y1, x0:x1] |= (np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])) > -d).all(0)
    ratio = lambda x: (x[..., 2] - x[..., 0]) / np.maximum(x[..., 2], .04); blue = lambda x: np.clip((ratio(x) - .14) / .1, 0, 1)
    want, have = f[blue(f) == 1].mean(0), c[blue(c) == 1].mean(0); print('blue', have.round(3), 'to', want.round(3)); w = blue(c)[..., None]
    new = np.clip(c * (1 - w) + (want + (c - have) * .9) * w, 0, 1); lost = hairy & (ratio(c) < .42); new[lost] = want * .72; a[..., :3] = new; print('hair without picture', int(lost.sum()), 'of', int(hairy.sum())); img.pixels.foreach_set(a.ravel()); img.update(); img.pack(); bpy.data.images.remove(pic)
    orm = next(i for i in bpy.data.images if i.name.endswith('_orm')); b = _pixels(orm); b[hairy, 1] = np.maximum(b[hairy, 1], .75); b[hairy, 2] = 0    # hair is never metal
    orm.pixels.foreach_set(b.ravel()); orm.update(); orm.pack()
me.attributes.remove(me.attributes['hair'])
export(low, high, out, piece + '-light')
