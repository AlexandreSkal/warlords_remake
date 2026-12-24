"""Build the light hat, axe and shield of the Dwarf Infantry from the high detail models (T165).

blender -b -P make_light_gear.py -- <hat|axe|shield> <high.glb> <out dir>

Each piece is built from few, planned faces measured on the high detail model
(silhouette and ray casts), then colour, normal, roughness and metal are baked
onto one 1024 px texture set. Axes as in the high model: front +X, up +Z.
Writes <piece>-light.glb, <piece>-light.blend and prints STATS.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

piece, src, out = sys.argv[sys.argv.index('--') + 1:][:3]
os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bake import bake_from_high, load_high, export

high = load_high(src)
deps = bpy.context.evaluated_depsgraph_get()
tree = BVHTree.FromObject(high, deps)
co = np.empty(len(high.data.vertices) * 3); high.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0)


def ray(origin, direction):
    hit = tree.ray_cast(Vector(origin), Vector(direction).normalized())
    return None if hit[0] is None else np.array(hit[0])


bm = bmesh.new()
V = lambda p: bm.verts.new(tuple(p))
band = bm.faces.layers.int.new('band')      # strap faces: 10 * strap + 1 middle outer face, + 2 faces that borrow its leather, + 3 other outer faces


def grid(rows, close_u=False, flip=False):
    """Quads between rows of vertices."""
    for a, b in zip(rows, rows[1:]):
        n = len(a)
        for i in range(n if close_u else n - 1):
            q = [a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]
            q = [v for k, v in enumerate(q) if v not in q[:k]]
            if len(q) > 2: bm.faces.new(q[::-1] if flip else q)


def cap(ring, flip=False):
    bm.faces.new(ring[::-1] if flip else ring)


def hat():
    seg = 22
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    height = hi[2] - lo[2]
    def outer(z, a, spread=.09):
        """Mean radius around one direction, so single curls do not make spikes."""
        r = []
        for da in np.linspace(-spread, spread, 7):
            for dz in (-.015, 0, .015):
                d = np.array([math.cos(a + da), math.sin(a + da), 0])
                h = ray(np.array([cx, cy, z + dz * height]) + d * 2, -d)
                if h is not None: r.append(np.hypot(h[0] - cx, h[1] - cy))
        return np.percentile(r, 70) if r else .1
    angles = [2 * math.pi * i / seg for i in range(seg)]
    # brim bottom, brim middle, brim top, crease, then the dome
    rows = []
    for f in (.055, .15, .27, .345, .50, .66, .80, .915):
        rows.append([V((cx + outer(lo[2] + f * height, a) * math.cos(a), cy + outer(lo[2] + f * height, a) * math.sin(a), lo[2] + f * height)) for a in angles])
    grid(rows, True)
    top = V((cx, cy, hi[2] - .015 * height))
    for i in range(seg): bm.faces.new((rows[-1][i], rows[-1][(i + 1) % seg], top))
    # the brim turns under and the inside is open: room for the head
    inner = []
    for f, k in ((.02, .86), (.14, .78), (.60, .58)):
        inner.append([V((cx + (v.co.x - cx) * k, cy + (v.co.y - cy) * k, lo[2] + f * height)) for v in rows[0]])
    grid([rows[0]] + inner, True, True)
    cap(inner[-1], True)


def mask_yz(res=1400):
    y = ((co[:, 1] - lo[1]) / (hi[2] - lo[2]) * res).astype(int); z = ((co[:, 2] - lo[2]) / (hi[2] - lo[2]) * res).astype(int)
    m = np.zeros((res + 4, y.max() + 4), bool)
    for dy in range(3):
        for dz in range(3): m[z + dz, y + dy] = True
    return m, res / (hi[2] - lo[2])


def axe():
    H = hi[2] - lo[2]
    # haft axis and outline from slices well below the head
    low = co[(co[:, 2] > lo[2] + .15 * H) & (co[:, 2] < lo[2] + .55 * H)]
    cx, cy = (low[:, 0].min() + low[:, 0].max()) / 2, (low[:, 1].min() + low[:, 1].max()) / 2
    seg = 8
    def ring(z, scale=1, q=60, limit=None):
        pts = []
        for i in range(seg):
            a = 2 * math.pi * (i + .5) / seg; r = []
            for dz in np.linspace(-.012, .012, 5):
                for da in (-.15, 0, .15):
                    h = ray((cx, cy, z + dz * H), (math.cos(a + da), math.sin(a + da), 0))
                    # leave the haft: last surface crossed within reach
                    p = np.array([cx, cy, z + dz * H]); best = None
                    while h is not None and np.hypot(h[0] - cx, h[1] - cy) < (limit or .07):
                        best = np.hypot(h[0] - cx, h[1] - cy); h = ray(h + 1e-4 * np.array([math.cos(a + da), math.sin(a + da), 0]), (math.cos(a + da), math.sin(a + da), 0))
                    if best: r.append(best)
            rad = np.percentile(r, q) * scale if r else .04
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a), z))
        return [V(p) for p in pts]
    z = lambda f: lo[2] + f * H
    m, k = mask_yz()
    left = np.array([(np.flatnonzero(r)[0] if r.any() else 10 ** 6) for r in m])
    wide = left < np.median(left[int(.2 * len(left)):int(.5 * len(left))]) - .004 * k
    sock = np.flatnonzero(wide & (np.arange(len(left)) > .6 * len(left))); s0, s1 = sock[0] / k / H, sock[-1] / k / H
    foot = np.flatnonzero(wide & (np.arange(len(left)) < .2 * len(left))); f1 = foot[-1] / k / H
    haft_top = z(1) if s1 > .99 else None
    print('socket', s0, s1, 'foot', f1)
    r = [ring(z(.004)), ring(z(f1 - .004)), ring(z(f1 + .012)), ring(z(.42)), ring(z(s0 - .012))]
    grid(r, True); cap(r[0], True)
    a, b = ring(z(s0 + .015), 1, 55), ring(z(s1 - .012), 1, 55)
    grid([r[-1], a, b], True)
    top_z = max(p[2] for p in co[np.hypot(co[:, 0] - cx, co[:, 1] - cy) < .015])
    t = ring(z(s1 + .012), 1, 60); t2 = [V((v.co.x, v.co.y, top_z)) for v in t]
    grid([b, t, t2], True); cap(t2)
    # blade: a patch between the socket, the two outlines and the cutting edge
    root = max(v.co.y for v in a) - .006
    rc = int((root - lo[1]) * k) + 6
    cols = {c: np.flatnonzero(m[int(.5 * len(m)):, c]) + int(.5 * len(m)) for c in range(rc, m.shape[1]) if m[int(.5 * len(m)):, c].any()}
    cs = sorted(cols); tip_top = max(cs, key=lambda c: cols[c][-1]); tip_bot = min(cs, key=lambda c: cols[c][0])
    P = lambda c, row: np.array([lo[1] + c / k, lo[2] + row / k])
    def walk(pts, n):
        pts = np.array(pts); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        return lambda t: np.array([np.interp(t * d[-1], d, pts[:, i]) for i in (0, 1)])
    T = walk([P(c, cols[c][-1]) for c in cs if c <= tip_top], 0); B = walk([P(c, cols[c][0]) for c in cs if c <= tip_bot], 0)
    rr = [r_ for r_ in range(cols[tip_bot][0], cols[tip_top][-1] + 1) if m[r_].any()]
    E = walk([P(np.flatnonzero(m[r_])[-1], r_) for r_ in rr[::-1]], 0)
    R = lambda t: T(0) * (1 - t) + B(0) * t
    S = lambda s, t: (1 - t) * T(s) + t * B(s) + (1 - s) * R(t) + s * E(t) - ((1 - s) * (1 - t) * T(0) + s * (1 - t) * T(1) + (1 - s) * t * B(0) + s * t * B(1))
    us, ts = (0, .3, .58, .82, 1), np.linspace(0, 1, 8)
    def half(p, sign):
        x = []
        for dy in (-.008, 0, .008):
            for dz in (-.008, 0, .008):
                h = ray((cx + sign * .5, p[0] + dy, p[1] + dz), (-sign, 0, 0))
                if h is not None and abs(h[0] - cx) < .05: x.append(abs(h[0] - cx))
        return max(np.median(x) if x else .004, .004)
    edge = [V((cx, *S(1, t))) for t in ts]
    sides = []
    for sign in (1, -1):
        rows = [[V((cx + sign * half(S(u, t), sign) * (.75 if t in (0, 1) else 1), *S(u, t))) for t in ts] for u in us[:-1]] + [edge]
        grid(rows, False, sign < 0); sides.append(rows)
    for j, flip in ((0, False), (-1, True)):          # close the upper and lower outlines
        grid([[r_[j] for r_ in sides[0]], [r_[j] for r_ in sides[1]]], False, flip)
    grid([sides[1][0], sides[0][0]], False)


def shield():
    H, W = hi[2] - lo[2], hi[1] - lo[1]; cy = (lo[1] + hi[1]) / 2; mz = (lo[2] + hi[2]) / 2
    ys = np.array([-1, -.985, -.93, -.83, -.68, -.46, -.23, 0, .23, .46, .68, .83, .93, .985, 1]) * W / 2 * .995 + cy
    m, k = mask_yz()
    def ends(y):
        c = m[:, int(np.clip((y - lo[1]) * k, 2, m.shape[1] - 5))]; q = np.flatnonzero(c)
        return lo[2] + q[0] / k, lo[2] + q[-1] / k
    zs = [ends(y) for y in ys]
    def surf(y, sign, q):
        y = np.clip(y, lo[1] + .012, hi[1] - .012); x = []
        for z in np.linspace(mz - .3 * H, mz + .3 * H, 61):
            if sign < 0 and abs(z - mz) < .24 * H: continue      # strap, grip and bars
            h = ray((sign * 2, y, z), (-sign, 0, 0))
            if h is not None: x.append(h[0])
        return np.percentile(x, q)
    front = [surf(y, 1, 55) for y in ys]; back = [min(surf(y, -1, 45), f - .018) for y, f in zip(ys, front)]
    F = [[V((x, y, z)) for z in (a, a + .30 * (b - a), a + .70 * (b - a), b)] for x, y, (a, b) in zip(front, ys, zs)]
    K = [[V((x, y, z)) for z in (a, a + .30 * (b - a), a + .70 * (b - a), b)] for x, y, (a, b) in zip(back, ys, zs)]
    grid(F); grid(K, False, True)
    for j, flip in ((0, True), (3, False)): grid([[c[j] for c in F], [c[j] for c in K]], False, flip)
    for i, flip in ((0, False), (-1, True)): grid([F[i], K[i]], False, flip)
    # Strap and grip: bands standing off the back and arching along Z, so the
    # forearm passes sideways. Boxes (y0, y1, z0, z1) read from the high model.
    base = lambda y: np.interp(y, ys, back); strap = 0
    for y0, y1, z0, z1, n, th in ((.019, .157, -.071, .137, 5, .010), (-.113, -.083, -.105, .175, 7, .012)):
        inside = co[(co[:, 1] > y0) & (co[:, 1] < y1) & (co[:, 2] > z0) & (co[:, 2] < z1)]
        def top(y, z):                                     # how far the band stands off here
            near = inside[abs(inside[:, 2] - np.clip(z, z0 + .012, z1 - .012)) < .010]
            return min(np.percentile(near[:, 0], 3), base(y) - .006)
        zs_ = [z0 + (z1 - z0) * i / (n - 1) for i in range(n)]
        path = [(z0, True)] + [(z, False) for z in zs_] + [(z1, True)]
        first = len(bm.faces); rows = []
        for z, foot in path:                               # outer skin, and the inner one a leather thickness below
            zi = np.clip(z, z0 + th, z1 - th)
            o = [base(y) + .003 if foot else top(y, z) for y in (y0, y1)]
            u = [base(y) + .003 if foot else min(top(y, z) + th, base(y) + .003) for y in (y0, y1)]
            rows.append([V((o[0], y0, z)), V((o[1], y1, z)), V((u[1], y1, zi)), V((u[0], y0, zi))])
        grid(rows, True); bm.faces.ensure_lookup_table(); strap += 10
        for i, f in enumerate(bm.faces[first:]):           # four faces per step: outer, side, inner, side
            step, side = divmod(i, 4); middle = len(path) // 2 - 1
            if side == 0 and step == middle: f[band] = strap + 1
            elif side or step in (0, len(path) - 2): f[band] = strap + 2
            else: f[band] = strap + 3
        print('band stands off', round(float(base((y0 + y1) / 2) - min(r[0].co.x for r in rows)), 3))


{'hat': hat, 'axe': axe, 'shield': shield}[piece]()
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new(piece + '_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new(piece + '_light', me); bpy.context.scene.collection.objects.link(low)
tint = (66 / 77, 52 / 51, 43 / 34) if piece == 'hat' else None      # back to the colour of the approved hat
extrusion, reach = {'hat': (.035, .09), 'axe': (.02, .05), 'shield': (.052, .066)}[piece]
bake_from_high(high, low, out, 1024, extrusion, reach, tint)
def clean_boards(size=1024):
    """Behind the strap and the grip the high model has no paint: continue the planks from above the top bar."""
    me = low.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data
    where = np.full((size, size, 2), np.nan)
    for t in me.loop_triangles:
        if me.attributes['band'].data[t.polygon_index].value or t.normal.x > -.5: continue
        q = np.array([uv[l].uv[:] for l in t.loops]) * size; p = np.array([me.vertices[v].co[1:] for v in t.vertices])
        x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int) + 1
        gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, size)), np.arange(max(y0, 0), min(y1, size)))
        m = np.linalg.inv(np.vstack([q.T, [1, 1, 1]])); w = np.einsum('ij,jkl->ikl', m, np.stack([gx + .5, gy + .5, np.ones(gx.shape)]))
        ok = (w > -.02).all(0); where[gy[ok], gx[ok]] = np.einsum('ikl,ij->klj', w, p)[ok]
    known = ~np.isnan(where[..., 0]); n = 700; at = np.zeros((n + 1, n + 1, 2), int)
    cell = lambda y, z: (np.clip(((y + .5) * n).astype(int), 0, n), np.clip(((z + .5) * n).astype(int), 0, n))
    vy, vx = np.nonzero(known); at[cell(where[vy, vx, 0], where[vy, vx, 1])] = np.stack([vy, vx], 1)
    for y0, y1, z0, z1 in ((.0, .195, -.10, .165), (-.128, -.068, -.118, .185)):
        with np.errstate(invalid='ignore'):
            ty, tx = np.nonzero(known & (where[..., 0] > y0) & (where[..., 0] < y1) & (where[..., 1] > z0) & (where[..., 1] < z1))
        y, z = where[ty, tx].T; f = (z - z0) % .30; z2 = .26 + np.minimum(f, .30 - f)        # there and back over 15 cm of clean wood
        src = at[cell(y, z2)]; good = src.any(1)
        for im in [i for i in bpy.data.images if i.name.startswith('shield_light_') and i.name.rsplit('_')[-1] in ('color', 'normal', 'orm')]:
            a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size, size, 4)
            a[ty[good], tx[good]] = a[src[good, 0], src[good, 1]] * ((.6, .6, .6, 1) if 'color' in im.name else (1, 1, 1, 1))
            im.pixels.foreach_set(a.ravel()); im.update(); im.pack()


if piece == 'shield':
    clean_boards()
    tags = [d.value for d in low.data.attributes['band'].data]; uv = low.data.uv_layers.active.data
    for p in low.data.polygons:
        if tags[p.index] % 10 == 2:
            q = low.data.polygons[tags.index(tags[p.index] - 1)]; c = np.array([uv[l].uv[:] for l in q.loop_indices]); m = c.mean(0)
            for l, u in zip(p.loop_indices, c): uv[l].uv = m + (u - m) * .45
low.data.attributes.remove(low.data.attributes['band'])
export(low, high, out, piece + '-light')
