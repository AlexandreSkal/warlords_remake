"""Build the light cap, hammer and tongs of the Dwarven Smith from the high detail models (T206).

blender -b -P make_light_gear.py -- <cap|hammer|tongs> <high.glb> <out dir>

Few, planned faces measured on the high model, then its detail is baked with the
bake.py of the Dwarf Infantry (T165). Axes: front +X, up +Z.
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
from bake import bake_from_high, load_high, export

high = load_high(src)
tree = BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())
co = np.empty(len(high.data.vertices) * 3); high.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p)); mark = bm.faces.layers.int.new('mark')


def loft(rows, caps=(True, True), closed=True):
    """Rings joined in order."""
    rows = [[V(p) for p in r] for r in rows]; n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n if closed else n - 1): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps[0]: bm.faces.new(rows[0][::-1])
    if caps[1]: bm.faces.new(rows[-1])
    return rows


def disc(centre, axis, up, rings, seg):
    """Rings (radius, distance along axis) round an axis, the last one closed."""
    c, a, u = (np.array(v, float) for v in (centre, axis, up)); s = np.cross(a, u)
    loft([[c + a * d + r * (math.cos(t) * s + math.sin(t) * u) for t in (2 * math.pi * (i + .5) / seg for i in range(seg))] for r, d in rings], (False, True))


def hammer():
    ring = lambda z, r: [(r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), z) for a in (math.pi * (i + .5) / 4 for i in range(8))]
    loft([ring(z, r) for z, r in ((-.499, .046), (-.478, .064), (-.44, .069), (.275, .069))], (True, False))
    # head: a box with its twelve edges cut, as in the high model
    x0, x1, y0, y1, z0, z1, b = -.124, .124, -.288, .288, .262, .497, .024
    end = lambda y, k: [(x0 + k, y, z0 + b), (x0 + b, y, z0 + k), (x1 - b, y, z0 + k), (x1 - k, y, z0 + b),
                        (x1 - k, y, z1 - b), (x1 - b, y, z1 - k), (x0 + b, y, z1 - k), (x0 + k, y, z1 - b)]
    face = lambda y: [(x, y, z) for x, z in ((x0 + b, z0 + b), (x0 + b, z0 + b), (x1 - b, z0 + b), (x1 - b, z0 + b), (x1 - b, z1 - b), (x1 - b, z1 - b), (x0 + b, z1 - b), (x0 + b, z1 - b))]
    loft([face(y0), end(y0 + b, 0), end(y1 - b, 0), face(y1)])
    for s in (-1, 1): disc((s * .12, 0, .382), (s, 0, 0), (0, 0, 1), ((.052, 0), (.049, .014), (.036, .020)), 8)


def tongs():
    X = .027
    for s in (-1, 1):                                                      # one bar per side, from the tip to the rivet
        rows = [(-.499, .001, .040), (-.47, .001, .052), (-.41, .004, .076), (-.35, .026, .095), (-.29, .031, .102), (-.235, .015, .092), (-.18, .003, .074), (.09, .003, .075), (.205, .0, .068)]
        loft([[(-X, s * a, z), (X, s * a, z), (X, s * b, z), (-X, s * b, z)] for z, a, b in rows])
    # ring: inner and outer outline measured from its centre, open in the middle
    c = np.array([0, 0, .352]); seg = 12; angle = [2 * math.pi * i / seg - math.pi / 2 for i in range(seg)]; rows = []
    for a in angle:
        d = np.array([0, math.cos(a), math.sin(a)]); hit = tree.ray_cast(Vector(c), Vector(d))[0]; inner = (np.array(hit) - c) @ d
        outer = (np.array(tree.ray_cast(Vector(c + d * .6), Vector(-d))[0]) - c) @ d if math.sin(a) > -.95 else inner + .06
        if math.sin(a) < -.8: outer = max(outer, inner + .06)
        rows.append([c + d * inner * 1.02 + (-X, 0, 0), c + d * inner * 1.02 + (X, 0, 0), c + d * min(outer, .21) * 1.02 + (X, 0, 0), c + d * min(outer, .21) * 1.02 + (-X, 0, 0)])
    loft(rows + rows[:1], (False, False))
    for s in (-1, 1):
        plate = [np.array([s * .036, .075 * math.cos(t), .175 + .062 * math.sin(t)]) for t in (math.pi * (i + .5) / 4 for i in range(8))]
        loft([[p * (0, 1.0, 1) + (s * .02, 0, 0) for p in plate], plate], (False, True))
        disc((s * .034, 0, .178), (s, 0, 0), (0, 0, 1), ((.029, 0), (.019, .017)), 6)


def cap():
    seg = 20; A = [2 * math.pi * i / seg for i in range(seg)]; low_z, top = co[:, 2].min(), co[:, 2].max()
    lens = goggles()                                                       # taken out of the way when measuring the leather
    def radius(z, a):
        r = []
        for da in (-.06, 0, .06):
            for dz in (-.008, 0, .008):
                d = np.array([math.cos(a + da), math.sin(a + da), 0]); o = np.array([0, 0, z + dz]); far = None
                h = tree.ray_cast(Vector(o + d * 2), Vector(-d))[0]
                if h is None: continue
                p = np.array(h)
                if p[0] > .40 and any((p[1] - y) ** 2 + (p[2] - zz) ** 2 < (rr + .012) ** 2 for y, zz, rr in lens): p = None
                if p is not None: r.append(np.hypot(p[0], p[1]))
        return np.median(r) if r else None
    def ring(z):
        r = [radius(z, a) for a in A]; ok = [i for i in range(seg) if r[i]]
        return [np.interp(i, [j - seg for j in ok] + ok + [j + seg for j in ok], [r[j] for j in ok] * 3) for i in range(seg)]
    foot = []                                                              # the lower edge dips over the ears
    for a in A:
        d = np.array([math.cos(a), math.sin(a)]); s = co[(np.abs(co[:, 0] * -d[1] + co[:, 1] * d[0]) < .02) & (co[:, 0] * d[0] + co[:, 1] * d[1] > .3)]; foot.append(s[:, 2].min())
    strap = lambda x, up: np.interp(x, (-.45, .40), (-.185, -.135)) + up * .058       # the strap falls towards the back
    rows = []
    r0 = ring(-.30); rows.append([(r0[i] * math.cos(a), r0[i] * math.sin(a), foot[i]) for i, a in enumerate(A)])
    levels = {}
    for z in np.linspace(-.30, .30, 41): levels[z] = ring(z)
    zs = np.array(sorted(levels)); table = np.array([levels[z] for z in zs]); at = lambda i, z: np.interp(z, zs, table[:, i])
    for up in (-1, 1):
        rows.append([((k := at(i, z := strap(.45 * math.cos(a), up * .8)) + .004) * math.cos(a), k * math.sin(a), z) for i, a in enumerate(A)])
    for z in (.03, .13, .215, .285):
        rows.append([(at(i, z) * math.cos(a), at(i, z) * math.sin(a), z) for i, a in enumerate(A)])
    skin = loft(rows, (False, False)); bm.faces.ensure_lookup_table(); bm.faces[-seg * 2 - 5][mark] = 2      # plain leather at the side
    peak = V((0, 0, top - .004)); last = skin[-1]
    for i in range(seg): bm.faces.new((last[i], last[(i + 1) % seg], peak))
    # the edge turns under and the inside is open: room for the head
    edge = skin[0]; inner = [edge]
    for k, z in ((.90, -.31), (.80, .02)): inner.append([V((v.co.x * k, v.co.y * k, z)) for v in edge])
    for a, b in zip(inner, inner[1:]):
        for i in range(seg): j = (i + 1) % seg; bm.faces.new((a[j], a[i], b[i], b[j]))[mark] = 1
    bm.faces.new(inner[-1])[mark] = 1
    for y, z, r in lens:                                                   # brass rims with a sunk glass
        n = np.array([1., .10 * np.sign(y), 0]); n /= np.linalg.norm(n)
        disc((.415, y, z), n, (0, 0, 1), ((r, -.03), (r, .068), (r * .82, .082), (r * .80, .062)), 12)
    y = min(abs(l[0]) - l[2] for l in lens); z = np.mean([l[1] for l in lens])
    zb = co[(co[:, 0] > .43) & (np.abs(co[:, 1]) < .03) & (co[:, 2] > z - .06) & (co[:, 2] < z + .08)]; zb = zb[zb[:, 0] > zb[:, 0].max() - .02]; m = np.median(zb[:, 2])
    loft([[(.40, s, m - .017), (zb[:, 0].max(), s, m - .017), (zb[:, 0].max(), s, m + .017), (.40, s, m + .017)] for s in (-y - .012, y + .012)], (False, False))


def goggles():
    """Centre and radius of both brass rims, from the points that stand out in front."""
    p = co[co[:, 0] > .468]; found = []
    for s in (-1, 1):
        q = p[p[:, 1] * s > .06]; lo, hi = q.min(0), q.max(0); r = (hi[2] - lo[2]) / 2; found.append((s * (abs(q[:, 1]).max() - r), (lo[2] + hi[2]) / 2, r))
    print('goggles', np.round(found, 3).tolist()); return found


{'cap': cap, 'hammer': hammer, 'tongs': tongs}[piece]()
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new(piece + '_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new(piece + '_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, *{'cap': (.03, .06), 'hammer': (.012, .03), 'tongs': (.012, .03)}[piece], angle=40)
if piece == 'cap':                                                         # the high cap is solid: line the inside with leather from the dome
    uv = me.uv_layers.active.data; m = [d.value for d in me.attributes['mark'].data]
    good = np.array([uv[l].uv[:] for l in me.polygons[m.index(2)].loop_indices]); c = good.mean(0)
    for p in me.polygons:
        if m[p.index] == 1:
            for l, u in zip(p.loop_indices, good): uv[l].uv = c + (u - c) * .7
me.attributes.remove(me.attributes['mark'])
export(low, high, out, piece + '-light')
