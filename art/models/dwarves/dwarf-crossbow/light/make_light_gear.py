"""Build the light hat, quiver and crossbow of the Dwarf Crossbow from the high detail models (T203).

blender -b -P make_light_gear.py -- <helmet|quiver|crossbow> <high.glb> <out dir>

Few, planned faces measured on the high model, then its detail is baked with the
bake.py of the Dwarf Infantry (T165). Axes: front +X, up +Z; the crossbow lies as
in its views, front end up and the string side to +X.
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
co = np.empty(len(high.data.vertices) * 3); high.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p)); mark = bm.faces.layers.int.new('mark')


def loft(rows, caps=(True, True)):
    """Closed rings joined in order."""
    rows = [[V(p) for p in r] for r in rows]; faces = []
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); faces.append(bm.faces.new((a[i], a[j], b[j], b[i])))
    if caps[0]: bm.faces.new(rows[0][::-1])
    if caps[1]: bm.faces.new(rows[-1])
    return faces


def box(x0, x1, y0, y1, z0, z1):
    loft([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)])


def tube(path, side, half):
    """Four-sided bar along points of the plane across `side`; half is its half thickness."""
    p = np.array(path, float); side = np.array(side, float); rows = []
    for i in range(len(p)):
        a = p[i] - p[max(i - 1, 0)]; b = p[min(i + 1, len(p) - 1)] - p[i]
        a, b = (v / (np.linalg.norm(v) or 1) for v in (a, b)); t = a + b; t /= np.linalg.norm(t)
        n = np.cross(side, t); k = half / max(np.dot(t, b if i == 0 else a), .5)
        rows.append([p[i] + n * k + side * half, p[i] + n * k - side * half, p[i] - n * k - side * half, p[i] - n * k + side * half])
    loft(rows)


def cut(lo, hi, near, axis=1, reach=.006):
    s = co[(abs(co[:, axis] - near) < reach) & np.all((co > lo) & (co < hi), 1)]; return s.min(0), s.max(0)


def crossbow():
    rows = []                                                              # stock, from butt to front end
    for z in (-.485, -.42, -.36, -.27, -.17, -.05, .15, .385):
        a, b = cut((-1, -.12, -1), (1, .12, 1), z, 2) if z < .1 else cut((-1, -.09, -1), (.098, .09, 1), z, 2)
        back = {-.485: -.1, -.42: -.099, -.36: -.083, -.27: -.045, -.17: -.02}.get(z, -.018)     # the trigger hides it in the slices
        y0, y1 = (a[1], b[1]) if z < .1 else (-.0625 - .02 * (z - .15), .067 + .02 * (z - .15))
        rows.append([(back, y0, z), (.097, y0, z), (.097, y1, z), (back, y1, z)])
    loft(rows)
    plate = lambda x: co[(co[:, 0] > x) & (abs(co[:, 1]) < .06) & (co[:, 2] > .18)] if x > 0 else co[(co[:, 0] < x) & (abs(co[:, 1]) < .06) & (co[:, 2] > .2)]
    for x0, x1, p in ((.09, .108, plate(.103)), (-.030, -.01, plate(-.024))): box(x0, x1, p[:, 1].min(), p[:, 1].max(), p[:, 2].min(), p[:, 2].max())
    for s in (-1, 1):
        bar = []
        for y in (.055, .13, .20, .265, .305, .342):
            a, b = cut((.03, -1, .17), (.12, 1, .40), s * max(y, .095))
            bar.append([(.042, s * y, a[2]), (.098, s * y, a[2]), (.098, s * y, b[2]), (.042, s * y, b[2])])
        loft(bar); a, b = cut((.03, -1, .1), (.12, 1, .25), s * .345, 1, .012)
        box(a[0], b[0], *sorted((s * .325, s * .355)), a[2], b[2])
    a, b = cut((.08, -1, .1), (.12, 1, .17), .2)
    c = (a + b) / 2; r = (b[2] - a[2]) * .5
    loft([[(c[0] + r * math.cos(t), y, c[2] + r * math.sin(t)) for t in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)] for y in (-.33, .33)], (False, False))
    tube([(.038, -.074, .33), (.038, -.077, .46), (.038, -.055, .488), (.038, .059, .488), (.038, .081, .46), (.038, .078, .33)], (1, 0, 0), .0115)
    box(-.032, -.012, -.022, .026, -.085, -.03)                            # trigger and its plate
    tube([(-.022, .002, -.052), (-.05, .002, -.068), (-.061, .002, -.11), (-.068, .002, -.215), (-.082, .002, -.275), (-.104, .002, -.325)], (0, 1, 0), .010)
    loft([[(x, .002 + r * math.cos(t), -.148 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)] for x, r in ((.09, .019), (.112, .013))])


def quiver():
    seg = 10; A = [2 * math.pi * (i + .5) / seg for i in range(seg)]
    ring = lambda z, r: [(r * math.cos(a), r * math.sin(a), z) for a in A]; k = 1.02    # ten sides cut the circle: a little wider
    loft([ring(z, r * k) for z, r in ((-.498, .138), (-.48, .149), (-.437, .149), (-.428, .142), (.198, .147), (.208, .157), (.275, .157), (.287, .148))])
    for z0, z1 in ((-.435, -.255), (.055, .215)):                          # loops for the strap
        s = co[(co[:, 0] < -.147) & (abs(co[:, 1]) < .06) & (co[:, 2] > z0) & (co[:, 2] < z1)]
        a, b = s.min(0), s.max(0); box(a[0] + .003, -.13, a[1], b[1], a[2], b[2])
    faces = loft([ring(z, r * k) for z, r in ((.283, .135), (.335, .160), (.395, .173), (.45, .150))], (False, False))
    for f in faces: f[mark] = 5
    for f in faces[seg:2 * seg]: f[mark] = 1
    top = [v for v in bm.verts if abs(v.co.z - .45) < 1e-4]; c = V((0, 0, .435)); top.sort(key=lambda v: math.atan2(v.co.y, v.co.x))
    for i in range(seg): bm.faces.new((top[i], top[(i + 1) % seg], c))[mark] = 2
    # shafts: eight measured round the edge, four in the middle, which the high model leaves empty
    tips = co[co[:, 2] > .47]; ang = np.arctan2(tips[:, 1], tips[:, 0])
    for i in range(8):
        a = 2 * math.pi * i / 8; near = tips[abs((ang - a + math.pi) % (2 * math.pi) - math.pi) < .22]; m = near[np.argmin(abs(np.arctan2(near[:, 1], near[:, 0]) - a))]
        grp = tips[np.hypot(tips[:, 0] - m[0], tips[:, 1] - m[1]) < .022]; m = (grp.min(0) + grp.max(0)) / 2
        shaft(m[0], m[1], .499, .0155, 3)
    for x, y, z in ((.062, .02, .492), (-.02, .066, .478), (-.065, -.018, .496), (.018, -.064, .484)): shaft(x, y, z, .0165, 4)


def shaft(x, y, z, r, m):
    a = math.atan2(y, x)
    ring = lambda h: [(x + r * 1.25 * math.cos(a + t), y + r * 1.25 * math.sin(a + t), h) for t in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
    before = set(bm.faces); loft([ring(z - .065), ring(z)], (False, True))
    for f in set(bm.faces) - before: f[mark] = m


def helmet():
    centre = (0., 0.)
    tears = [math.radians(d) for d in tear_angles()]; print('tears at', [round(math.degrees(t)) for t in tears])
    A = [2 * math.pi * i / 18 for i in range(18)]
    A = [a for a in A if all(abs(a - t % (2 * math.pi)) > .13 for t in tears)] + [t % (2 * math.pi) + d for t in tears for d in (-.075, 0, .075)]
    A.sort(); n = 7; tops, unders = [], []
    for a in A:
        d = np.array([math.cos(a), math.sin(a)]); torn = any(abs(a - t % (2 * math.pi)) < 1e-6 for t in tears)
        radius = np.hypot(co[:, 0], co[:, 1]); off = np.abs(co[:, 0] * -d[1] + co[:, 1] * d[0]); front = co[:, 0] * d[0] + co[:, 1] * d[1] > 0
        edge = np.percentile(radius[front & (off < .03)], 99.7)
        prof = {}
        for s in (1, -1):
            pts = []
            for r in np.linspace(.0, edge * .985, 60):
                z = [h.z for e in (-.02, 0, .02) if (h := tree.ray_cast(Vector((d[0] * r - d[1] * e, d[1] * r + d[0] * e, s)), Vector((0, 0, -s)))[0])]
                if z: pts.append((r, np.median(z)))
            prof[s] = np.array(pts)
        p = prof[1]; way = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, way[-1], n + 1)[1:]
        row = [(np.interp(w, way, p[:, 0]), np.interp(w, way, p[:, 1])) for w in q]
        u = prof[-1]; rim = (edge, (row[-1][1] + u[-1][1]) / 2)
        if torn: row[-1] = (edge * .87, np.interp(edge * .87, p[:, 0], p[:, 1])); rim = (edge * .87, np.interp(edge * .87, u[:, 0], u[:, 1]))
        else: row[-1] = (edge * .985, row[-1][1])
        at = lambda r, z: V((d[0] * r, d[1] * r, z)); tops.append([at(*x) for x in row] + [at(*rim)])
        way = np.r_[0, np.cumsum(np.hypot(*np.diff(u, axis=0).T))]
        unders.append([at(np.interp(way[-1] * k, way, u[:, 0]), np.interp(way[-1] * k, way, u[:, 1])) for k in (.78, .52, .26)])
    top = V((0, 0, np.median([h.z for x in (-.02, 0, .02) if (h := tree.ray_cast(Vector((x, 0, 1)), Vector((0, 0, -1)))[0])])))
    low = V((0, 0, tree.ray_cast(Vector((0, 0, -1)), Vector((0, 0, 1)))[0].z))
    for i in range(len(A)):
        a, b = tops[i] + unders[i], tops[(i + 1) % len(A)] + unders[(i + 1) % len(A)]
        bm.faces.new((top, a[0], b[0])); bm.faces.new((low, b[-1], a[-1]))
        for j in range(len(a) - 1): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))


def tear_angles():
    """Directions in which the edge of the brim is cut in: the approved hat has its tear at the front right."""
    ang = np.degrees(np.arctan2(co[:, 1], co[:, 0])); r = np.hypot(co[:, 0], co[:, 1])
    deg = np.arange(-180, 180); reach = np.array([r[abs((ang - d + 180) % 360 - 180) < .6].max() for d in deg])
    smooth = np.array([np.median(np.take(reach, range(i - 9, i + 10), mode='wrap')) for i in range(360)]); dip = 1 - reach / smooth
    print('deepest notches', [(int(deg[i]), round(float(dip[i]), 3)) for i in np.argsort(-dip)[:6]])
    return [TEAR]


def root():
    d = os.path.dirname(os.path.abspath(__file__))
    while not os.path.exists(os.path.join(d, 'content/art/unit-standard.json')): d = os.path.dirname(d)
    return d


TEAR = -52.
FEATHERS = (900, 1220, 240, 515)                                           # left, right, top, bottom in views/quiver v001 front, feather centre to feather centre
{'crossbow': crossbow, 'quiver': quiver, 'helmet': helmet}[piece]()
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new(piece + '_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new(piece + '_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, *{'crossbow': (.012, .03), 'quiver': (.02, .05), 'helmet': (.05, .12)}[piece])

if piece == 'quiver':                                                      # what the high model has no picture for borrows it from a neighbour
    uv = me.uv_layers.active.data; m = [d.value for d in me.attributes['mark'].data]; by = lambda k: [p for p in me.polygons if m[p.index] == k]
    img = next(i for i in bpy.data.images if i.name.endswith('_color')); nrm = next(i for i in bpy.data.images if i.name.endswith('_normal'))
    a, b = _pixels(img), _pixels(nrm); n = a.shape[0]
    pic = bpy.data.images.load(os.path.join(root(), 'content/art/dwarves/dwarf-crossbow/views/quiver/v001/front.png')); f = _pixels(pic)[::-1, :, :3]
    for p in by(1) + by(2) + by(5):                                        # a ring of bolts is mostly gaps: draw the approved feathers round it instead
        q = np.array([uv[l].uv for l in p.loop_indices]) * n; at = np.array([me.vertices[k].co for k in p.vertices])
        for i in range(1, len(q) - 1):
            t = np.array([q[0], q[i], q[i + 1]]); m3 = np.vstack([t.T, [1, 1, 1]])
            if abs(np.linalg.det(m3)) < 1e-6: continue
            x0, y0 = np.maximum(np.floor(t.min(0)).astype(int) - 3, 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int) + 3, n)
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            w = np.einsum('ij,jkl->ikl', np.linalg.inv(m3), np.stack([gx, gy, np.ones(gx.shape)])); ok = (w > -.05).all(0)
            x, y, z = np.einsum('ikl,ij->jkl', w, at[[0, i, i + 1]])[:, ok]; r = np.hypot(x, y); flat = m[p.index] == 2
            u = np.abs((np.arctan2(y, x) / (2 * math.pi) * 6) % 2 - 1)       # six strips, every other one mirrored: no seam
            v = np.clip((.15 - r) / .15 * .8 if flat else (.45 - z) / .165, 0, 1)
            a[y0:y1, x0:x1][ok, :3] = f[(FEATHERS[2] + v * (FEATHERS[3] - FEATHERS[2])).astype(int), (FEATHERS[0] + u * (FEATHERS[1] - FEATHERS[0])).astype(int)] * (.72 if flat else 1)
            b[y0:y1, x0:x1][ok, :3] = (.5, .5, 1)
    for im, v in ((img, a), (nrm, b)): im.pixels.foreach_set(v.ravel()); im.update(); im.pack()
    bpy.data.images.remove(pic)
    side = lambda k, up: [p for p in by(k) if (abs(p.normal.z) > .5) == up]
    for up in (False, True):
        good = side(3, up)
        for i, p in enumerate(side(4, up)):
            q = good[i % len(good)]
            for l, s in zip(p.loop_indices, q.loop_indices): uv[l].uv = uv[s].uv
if piece == 'helmet':                                                      # Tripo made the felt much bluer than the approved picture
    img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); grey = a[..., :3] @ np.array([.3, .59, .11], np.float32)
    a[..., :3] = np.clip((grey[..., None] + (a[..., :3] - grey[..., None]) * .44) * .98, 0, 1); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
if 'mark' in me.attributes: me.attributes.remove(me.attributes['mark'])
export(low, high, out, piece + '-light')
