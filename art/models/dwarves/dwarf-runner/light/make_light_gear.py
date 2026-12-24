"""Build the light satchel and rope of the Dwarf Runner from the high detail models (T166).

blender -b -P make_light_gear.py -- <satchel|rope> <high.glb> <out dir>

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
lo, hi = co.min(0), co.max(0); H = hi[2] - lo[2]; cy = (lo[1] + hi[1]) / 2
bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p)); Z = lambda f: lo[2] + f * H


def ray(o, d):
    h = tree.ray_cast(Vector(o), Vector(d).normalized())[0]
    return None if h is None else np.array(h)


def side_x(sign, ys, z, q=50):
    """X of the front (+1) or back (-1) surface at height z, over some y."""
    x = [h[0] for y in ys for dz in (-.006, 0, .006) if (h := ray((sign * 2, y, z + dz), (-sign, 0, 0))) is not None]
    return np.percentile(x, q) if x else None


def loft(rows):
    """Closed rings from bottom to top, both ends capped."""
    rows = [[V(p) for p in r] for r in rows]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])


def box(x0, x1, y, half, z0, z1):
    loft([[(x0, y - half, z), (x1, y - half, z), (x1, y + half, z), (x0, y + half, z)] for z in (z0, z1)])


def tab(half, bottom, rest, th):
    """Strap on the back that turns over into an open belt loop; rest is the height where the piece begins below the loop."""
    ys = [cy - .4 * half, cy, cy + .4 * half]
    up = [Z(bottom)] + list(np.linspace(Z(rest) - .02 * H, hi[2] - .035 * H, 4))
    down = up[:0:-1]
    path = [(side_x(-1, ys, z), z) for z in up]
    front = [(side_x(1, ys, z), z) for z in down if z > Z(rest) + .005 * H]
    a, b = path[-1][0], front[0][0]
    path += [(a + (b - a) * k, hi[2] - .002 * H) for k in (.28, .72)] + front
    path.append((path[-1][0] - .004, Z(rest) - .03 * H))
    p = np.array(path); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    inner = p + np.stack([t[:, 1], -t[:, 0]], 1) * th
    inner[:2, 0] = p[:2, 0] + 2.5 * th                                   # the sewn part reaches into the piece: no gap
    loft([[(a[0], cy - half, a[1]), (a[0], cy + half, a[1]), (b[0], cy + half, b[1]), (b[0], cy - half, b[1])] for a, b in zip(p, inner)])
    print('loop', p.round(3).tolist())


def satchel():
    top, rows = .838, []
    for f in (.003, .02, .06, .12, .20, .32, .45, .60, .70, .775, .815, top):
        z = Z(f); s = co[(abs(co[:, 2] - z) < .008 * H)]
        w = min(np.percentile(abs(s[:, 1] - cy), 99.5), hi[1] - cy)
        free = [cy + k * w for k in (-.72, -.08, 0, .08, .72)]            # between the straps
        xf = side_x(1, free, z); xb = side_x(-1, [cy + k * w for k in (-.7, -.5, .5, .7)], z)
        c = .012 if 0 < f < top else .02
        rows.append([(xb, cy - w + c, z), (xb, cy + w - c, z), (xb + c, cy + w, z), (xf - c, cy + w, z), (xf, cy + w - 2 * c, z),
                     (xf, cy, z), (xf, cy - w + 2 * c, z), (xf - c, cy - w, z), (xb + c, cy - w, z)])
    loft(rows)
    for y in (cy - .193, cy + .193):                                       # straps, and the buckles over them
        at = lambda f, q=60: side_x(1, [y - .03, y, y + .03], Z(f), q)
        base = min(np.interp(Z(f), [r[0][2] for r in rows], [r[5][0] for r in rows]) for f in (.15, .64)) - .01
        zs = (.142, .30, .47, .652); xs = [at(.18), at(.27), at(.50), at(.62)]
        loft([[(base, y - .06, Z(f)), (x, y - .055, Z(f)), (x, y + .055, Z(f)), (base, y + .06, Z(f))] for f, x in zip(zs, xs)])
        bx = np.percentile([side_x(1, [y - .075, y + .075], Z(f), 60) for f in (.34, .38, .42)], 60)
        box(base, bx, y, .086, Z(.303), Z(.467))
    tab(.097, .552, .835, .016)


def rope():
    seg = 14; cx = (np.percentile(co[:, 0], 2) + np.percentile(co[:, 0], 98)) / 2
    s = co[abs(co[:, 2] - Z(.35)) < .02]; a, b = (s[:, 0].max() - s[:, 0].min()) / 2, (s[:, 1].max() - s[:, 1].min()) / 2
    cx = (s[:, 0].max() + s[:, 0].min()) / 2
    def ring(z, q=62):
        n = co[abs(co[:, 2] - z) < .01 * H]; n = n[abs(n[:, 1] - cy) > .05] if z > Z(.6) else n
        w = min(np.percentile(abs(n[:, 1] - cy), 97), b * 1.03) if len(n) else .02
        r = []
        for i in range(seg):
            t = 2 * math.pi * (i + .5) / seg; c, s_ = math.cos(t), math.sin(t)
            e = np.array([a * math.copysign(abs(c) ** .6, c), w * math.copysign(abs(s_) ** .8, s_)])       # rounded box
            k = []
            for dz in (-.012, -.004, .004, .012):
                for da in (-.12, 0, .12):
                    d = np.array([e[0] * math.cos(da) - e[1] * math.sin(da), e[0] * math.sin(da) + e[1] * math.cos(da), 0])
                    if d[0] < 0 and abs(d[1]) < .05 and z > Z(.6): continue       # the strap on the back
                    h = ray(np.array([cx, cy, z + dz * H]) + d * 5, -d)
                    if h is not None: k.append(np.hypot(h[0] - cx, h[1] - cy) / np.hypot(*e))
            g = np.clip(np.percentile(k, q), .55, 1.12) if k else 1
            r.append((cx + e[0] * g, cy + e[1] * g, z))
        return r
    bottom, top = ring(Z(.022)), ring(Z(.905))
    ends = lambda r, z, k: [(cx + (p[0] - cx) * k, cy + (p[1] - cy) * k, z) for p in r]
    loft([ends(bottom, Z(.002), .6), bottom] + [ring(Z(f)) for f in (.06, .13, .30, .50, .583)]
         + [ring(Z(f), 70) for f in (.594, .672)] + [ring(Z(f)) for f in (.684, .78, .86)] + [top, ends(top, Z(.927), .6)])
    tab(.042, .603, .925, .009)


{'satchel': satchel, 'rope': rope}[piece]()
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new(piece + '_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new(piece + '_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, .018, .05)
export(low, high, out, piece + '-light')
