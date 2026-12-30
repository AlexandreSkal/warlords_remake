"""Mend the high detail body of the Ogre that Tripo made (T678): eyes, a crack and false wounds in the tunic, the blue of the cloth,
the lining of the shoulder flaps, and the hide of his skin, which Tripo left smooth: creases of the approved views and rings round the joints.

    blender -b --factory-startup --python-exit-code 1 -P mend_body.py -- <in.glb> <out.glb> [<views/body dir>|eyes|ends=<raw.glb>]

`eyes`: only the eyes, for the light model, whose bake softens them. `ends`: a second, quick pass over the first: the hanging ends of the flaps are
cloth, the torn marks under his arms, a smear on the chest and the blur on the rump go, and the forehead is again that of the raw model (the views do not lie on it). Front +X, up +Z, y to his left, 1 wide.
Eyes after the approved concept (`concept/character` character-front.png): amber iris, black pupil, dark lids.
"""
import sys
import bpy
import numpy as np

src, dst, *more = sys.argv[sys.argv.index('--') + 1:]; ONLY, ENDS = 'eyes' in more, any(m.startswith('ends=') for m in more)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world.identity(); me = o.data
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
bs = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def behind(sock):
    n = sock.links[0].from_node
    while n.type != 'TEX_IMAGE': n = next(i for i in n.inputs if i.links).links[0].from_node
    return n.image


img = dict(color=behind(bs.inputs['Base Color']), orm=behind(bs.inputs['Roughness']), normal=behind(bs.inputs['Normal'])); px = {}
for k, i in img.items(): a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); px[k] = a.reshape(i.size[1], i.size[0], 4)
N = img['color'].size[0]; assert all(tuple(i.size) == (N, N) for i in img.values())
co = np.array([v.co for v in me.vertices]); uv = np.array([l.uv for l in me.uv_layers.active.data]); me.calc_loop_triangles()
tri = np.array([t.vertices for t in me.loop_triangles]); loops = np.array([t.loops for t in me.loop_triangles]); mid = co[tri].mean(1); face = np.array([t.normal for t in me.loop_triangles])
soft = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def texels(keep):
    """Rows, columns and place in the world of every texel of these triangles, with a texel of margin."""
    R, C, P, T = [], [], [], []
    for t in np.flatnonzero(keep):
        q = uv[loops[t]] * N; x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 1; gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); k = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(k)) < 1e-9: continue
        b = np.einsum('ij,jkl->ikl', np.linalg.inv(k), np.stack([gx, gy, np.ones(gx.shape)])); tall = abs(np.linalg.det(k)) / np.linalg.norm(q[[1, 2, 0]] - q[[2, 0, 1]], axis=1); near = (b * tall[:, None, None]).min(0) > -1.2
        R.append(np.clip(gy[near].astype(int), 0, N - 1)); C.append(np.clip(gx[near].astype(int), 0, N - 1)); P.append(b[:, near].T @ co[tri[t]]); T.append(np.full(int(near.sum()), t))
    texels.of = np.concatenate(T); return np.concatenate(R), np.concatenate(C), np.concatenate(P)


# the lids, read off a front view .06 wide of 1800 steps, its middle at y 0, z .34
STEP = .06 / 1800
LIDS = {1: dict(x=(1235, 1330, 1430, 1520, 1612), top=(436, 398, 352, 316, 298), low=(442, 494, 508, 478, 352), iris=(1432, 424)),
        -1: dict(x=(208, 300, 400, 500, 612), top=(300, 316, 356, 398, 434), low=(352, 470, 506, 500, 444), iris=(404, 428))}
for side, e in ({} if ENDS else LIDS).items():
    r, c, p = texels((abs(mid[:, 1] - side * .0165) < .017) & (abs(mid[:, 2] - .341) < .010) & (mid[:, 0] > .03) & (face[:, 0] > .1) & (face[:, 2] > -.55))
    x, y = 900 + p[:, 1] / STEP, 450 - (p[:, 2] - .34) / STEP; top, low = np.interp(x, e['x'], e['top']), np.interp(x, e['x'], e['low']); span = soft(x, e['x'][0] - 5, e['x'][0] + 25) * soft(-x, -e['x'][-1] - 5, -e['x'][-1] + 25)
    inside = span * soft(-y, -low - 9, -low + 7) * soft(y, top - 30, top - 14); around = soft(-np.hypot((x - np.mean(e['x'])) / 270, (y - 410) / 150), -1.1, -.75); d = np.hypot(x - e['iris'][0], y - e['iris'][1])
    skin = np.array([.215, .222, .275]); a = px['color'][r, c, :3]; grey = np.clip(a.mean(1, keepdims=True) / .30, .75, 1.05)
    a = a * (1 - around[:, None]) + skin * grey * around[:, None]                                  # what Tripo smeared round them
    white = np.array([.34, .22, .13]) * (1 - .5 * soft(d, 80, 190))[:, None]
    glow = np.array([.62, .36, .04]) + (np.array([1., .74, .18]) - np.array([.62, .36, .04])) * (soft(y, e['iris'][1] - 45, e['iris'][1] + 55) * soft(-d, -82, -35))[:, None]
    k = soft(-d, -94, -82)[:, None]; col = white * (1 - k) + glow * k; k = (soft(d, 70, 82) * soft(-d, -94, -84))[:, None]; col = col * (1 - .7 * k)
    k = soft(-d, -40, -31)[:, None]; col = col * (1 - k) + np.array([.02, .012, .012]) * k;
    col = col * (1 - .5 * soft(-(y - top), -40, -8))[:, None]                                      # shadow of the brow
    line = span * .75 * soft(-abs(y - low), -17, -5); a = a * (1 - inside[:, None]) + col * inside[:, None]; a = a * (1 - line[:, None]) + np.array([.07, .06, .08]) * line[:, None]
    px['color'][r, c, :3] = a; w = np.maximum(inside, .0)[:, None]; px['orm'][r, c, 1:3] = px['orm'][r, c, 1:3] * (1 - w) + np.array([.42, 0]) * w; px['normal'][r, c, :3] = px['normal'][r, c, :3] * (1 - w) + np.array([.5, .5, 1]) * w; print('eye', side, int((inside > .5).sum()), 'texels')

if ENDS:
    import bmesh
    from mathutils.kdtree import KDTree
    # the ends of the flaps, by place: the left one before him lies on the tunic; of those behind only the tips are not blue
    x, y, z = mid.T; side = abs(y); line = .132 + (.045 - x) * .55 + .008 * soft(-z, -.130, -.106)
    front = (z > .0975) & (z < .160) & (x > .022) & (x < .060) & (side > line) & (side < .20); back = (z > .120) & (z < .146) & (x < -.0965) & (side > .128) & (side < .20)
    r, c, p = texels(front | back); n = face[texels.of]; a = px['color'][r, c, :3]; ratio = a[:, 2] / np.maximum(a[:, 0], .02); inner = soft(-(n * p * (1, 1, 0)).sum(1) / np.hypot(p[:, 0], p[:, 1]), -.1, .1)
    dark = np.array([.112, .182, .290]); k = np.maximum(inner, soft(-ratio, -1.75, -1.55))[:, None]; px['color'][r, c, :3] = a * (1 - k) + dark * (1 + .25 * np.clip(a.mean(1, keepdims=True) / .30 - 1, -.5, .5)) * k; print('flap ends', int((k > .5).sum()), 'texels')
    # before him: worn blue outside down to the edge, dark inside
    r, c, p = texels((abs(mid[:, 1]) > .112) & (abs(mid[:, 1]) < .22) & (z > .0975) & (z < .235) & (x > .010)); n = face[texels.of]; a = px['color'][r, c, :3]; ratio = a[:, 2] / np.maximum(a[:, 0], .02); lum = a.mean(1)
    out = soft(n[:, 0] * .77 + n[:, 1] * np.sign(p[:, 1]) * .64, .0, .25); blue = soft(ratio, 1.38, 1.50); good = (out > .9) & (blue > .9); cloth = np.median(a[good & (lum > np.quantile(lum[good], .4))], 0); print('cloth outside', cloth.round(3))
    k = (out * blue * soft(-lum, -cloth.mean() * .93, -cloth.mean() * .80))[:, None]; wear = 1 + .015 * np.sin(p[:, 2:] * 900 + 2 * np.sin(p[:, :1] * 500)) * np.sin(p[:, 1:2] * 700); px['color'][r, c, :3] = a * (1 - k) + cloth * wear * k

    def clone(near, share, shift, name):
        """The hide `shift` away goes over the place, colour and relief."""
        r, c, p = texels(near); w = share(p); a, b = px['color'][r, c, :3].copy(), px['normal'][r, c, :3].copy(); tree = KDTree(len(p)); [tree.insert(q, i) for i, q in enumerate(p)]; tree.balance(); do = np.flatnonzero(w > .02)
        q = np.array([tree.find(p[i] + shift)[1] for i in do]); k = w[do, None]; px['color'][r[do], c[do], :3] = a[do] * (1 - k) + a[q] * k; px['normal'][r[do], c[do], :3] = b[do] * (1 - k) + b[q] * k; print(name, len(do), 'texels')
    clone((x > .04) & (y > .06) & (y < .142) & (z > .07) & (z < .185) & (face[:, 0] > .1), lambda p: soft(-np.hypot(p[:, 1] - .114, p[:, 2] - .155), -.017, -.009), np.array([0, -.010, -.050]), 'chest')
    clone((x < -.04) & (y > -.115) & (y < .05) & (z > -.17) & (z < .018), lambda p: soft(-abs(p[:, 1] - .003), -.040, -.022) * soft(-p[:, 2], -.012, .0) * soft(p[:, 2], -.066, -.046), np.array([0, -.062, 0]), 'rump')
    # the forehead of the raw model, and irises between its orange and amber
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=next(m[5:] for m in more if m.startswith('ends='))); new = [i for i in bpy.data.objects if i not in old]; bs2 = next(i for i in next(i for i in new if i.type == 'MESH').data.materials[0].node_tree.nodes if i.type == 'BSDF_PRINCIPLED'); raw = {}
    for q, name in (('color', 'Base Color'), ('normal', 'Normal')): im = behind(bs2.inputs[name]); v = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(v); raw[q] = v.reshape(N, N, 4)
    for i in new: bpy.data.objects.remove(i)
    r, c, p = texels((x > .02) & (side < .06) & (z > .345) & (z < .400)); k = (soft(-abs(p[:, 1]), -.050, -.036) * soft(p[:, 2], .3485, .3545))[:, None]
    for q in raw: px[q][r, c, :3] = px[q][r, c, :3] * (1 - k) + raw[q][r, c, :3] * k
    r, c, p = texels((x > .03) & (side < .035) & (z > .330) & (z < .352)); a = px['color'][r, c, :3]; k = (soft(a[:, 0] / np.maximum(a[:, 2], .02), 1.6, 2.4) * soft(a[:, 0], .30, .45))[:, None]; px['color'][r, c, :3] = a * (1 - k) + a * (1, .90, .90) * k; print('forehead and irises', int((k > .5).sum()), 'texels')
    # his side under the arm, laid flat
    pit = lambda p: soft(p[:, 0], -.080, -.066) * soft(-p[:, 0], -.040, -.030) * soft(p[:, 2], .108, .118) * soft(-p[:, 2], -.205, -.185) * (abs(p[:, 1]) > .10) * soft(-abs(p[:, 1]), -.185, -.170)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.verts.ensure_lookup_table(); was = np.array([v.co for v in bm.verts]); own = np.flatnonzero((pit(was) > .5) & (was[:, 2] > .135)); vs = [bm.verts[i] for i in own]
    for _ in range(80): bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    tree = KDTree(len(own)); [tree.insert(was[i], k) for k, i in enumerate(own)]; tree.balance(); now = np.array([v.co for v in me.vertices])
    for i in np.flatnonzero((pit(now) > .45) & (now[:, 2] > .134)):
        _, k, d = tree.find(now[i])
        if d < 1e-5: me.vertices[i].co = vs[k].co
    bm.free(); r, c, p = texels(pit(mid) > .01); a = px['color'][r, c, :3]; ratio = a[:, 2] / np.maximum(a[:, 0], .02)
    w = pit(p) * soft(ratio, 1.10, 1.17) * soft(-ratio, -1.62, -1.50); wide = np.median(a[w > .8], 0); k = w[:, None]; grain = 1 + .05 * np.sin(p[:, :1] * 400 + 3 * np.sin(p[:, 2:] * 170)) * np.sin(p[:, 2:] * 330)
    px['color'][r, c, :3] = a * (1 - k) + wide * grain * k; px['normal'][r, c, :3] = px['normal'][r, c, :3] * (1 - k) + np.array([.5, .5, 1]) * k; print('side under the arms', len(vs), 'points', int((w > .5).sum()), 'texels', wide.round(3))

if not ONLY and not ENDS:
    # the cloth only: skin in the shadow of the tunic is as blue
    where = np.zeros((N, N), bool); r, c, _ = texels((abs(mid[:, 1]) > .115) & (abs(mid[:, 1]) < .27) & (mid[:, 2] > 0) | (mid[:, 2] < -.03) & (mid[:, 2] > -.24)); where[r, c] = True
    a = px['color'][..., :3]; ratio = a[..., 2] / np.maximum(a[..., 0], .02); lum = a @ np.array([.3, .59, .11], np.float32)
    k = where * soft(ratio, 1.42, 1.58) * soft(a[..., 2], .14, .24); sure = k > .9; to = np.array([0x30, 0x50, 0x7A]) / 255; base = np.median(lum[sure]); middle = np.median(a[sure], 0); print('cloth', int(sure.sum()), 'texels, middle', middle.round(2))
    px['color'][..., :3] = np.clip(a * (1 + k[..., None] * (to / middle - 1)), 0, 1)
    from mathutils import Vector
    from mathutils.kdtree import KDTree

    def tree_of(p):
        t = KDTree(len(p)); [t.insert(q, i) for i, q in enumerate(p)]; t.balance(); return t

    def cover(near, share, shift, name):
        """The hide beside a fault, `shift` away, goes over it; the relief there is laid flat."""
        import bmesh
        r, c, p = texels(near(mid)); tree = tree_of(p); a = px['color'][r, c, :3].copy(); w = share(p)
        for i in np.flatnonzero(w > 0): q = tree.find(p[i] + shift)[1]; px['color'][r[i], c[i], :3] = a[i] * (1 - w[i]) + a[q] * w[i]; px['normal'][r[i], c[i], :3] = px['normal'][r[i], c[i], :3] * (1 - w[i]) + np.array([.5, .5, 1]) * w[i]
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); was = np.array([v.co for v in bm.verts]); inside = np.flatnonzero(near(was) & (share(was) > .1)); bm.verts.ensure_lookup_table(); vs = [bm.verts[i] for i in inside]    # welded, or the seam of the picture opens
        for _ in range(60): bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        tree = tree_of(was[inside]); now = np.array([v.co for v in me.vertices])
        for i in np.flatnonzero(near(now) & (share(now) > .08)):
            _, k, d = tree.find(now[i])
            if d < 1e-5: me.vertices[i].co = vs[k].co
        bm.free(); print(name, int((w > .5).sum()), 'texels,', len(vs), 'points')

    # a crack down the right side of the tunic, from the armhole to the rope; a torn patch on the belly and two chips over the knot
    off = lambda p: abs(p[:, 0] + .0255 + .006 * soft(p[:, 2], .07, .115)); ball = lambda y, z, r: (lambda p: soft(-np.hypot(p[:, 1] - y, p[:, 2] - z), -r, -r * .7) * (p[:, 0] > .05))
    cover(lambda p: (p[:, 1] < -.10) & (off(p) < .035) & (p[:, 2] > .037) & (p[:, 2] < .122), lambda p: soft(-off(p), -.0062, -.003), Vector((.0125, 0, 0)), 'crack')
    for y, z, r, d in ((.043, .086, .027, (0, .052, .004)), (-.013, -.008, .016, (0, -.006, .034)), (.048, -.006, .018, (0, .006, .036))):
        cover(lambda p: (p[:, 0] > .05) & (np.hypot(p[:, 1] - y, p[:, 2] - z) < r + .062) & (p[:, 2] > -.028 + .25 * abs(p[:, 1])), ball(y, z, r), Vector(d), 'patch')
    co = np.array([v.co for v in me.vertices]); mid = co[tri].mean(1)

    # the lining of the front flaps under his arms: dark cloth, not skin
    r, c, p = texels((abs(mid[:, 1]) > .115) & (abs(mid[:, 1]) < .215) & (mid[:, 0] > .012) & (mid[:, 2] > .085) & (mid[:, 2] < .225)); a = px['color'][r, c, :3]; ratio = a[:, 2] / np.maximum(a[:, 0], .02)
    k = (soft(p[:, 0], .017, .023) * soft(ratio, 1.02, 1.12) * soft(-ratio, -1.62, -1.45))[:, None]; g = np.clip(a.mean(1, keepdims=True) / .31, .6, 1.2); px['color'][r, c, :3] = a * (1 - k) + np.array([.130, .205, .315]) * g * k; print('lining', int((k > .5).sum()), 'texels')

    # --- hide ---------------------------------------------------------------------------------------------------------------
    def blur(a, s):
        """Gaussian of `s` pixels by the spectrum."""
        n, m_ = a.shape; f = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(n)[:, None] ** 2 + np.fft.rfftfreq(m_)[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * f, s=a.shape)

    def noise(p, seed):
        """Smooth noise in space, -1 to 1."""
        g = np.random.default_rng(seed).uniform(-1, 1, (32, 32, 32)); i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); out = 0
        for d in np.ndindex(2, 2, 2): out = out + g[tuple((i + d).T % 32)] * np.prod(np.where(d, f, 1 - f), axis=1)
        return out

    SKIN = (abs(mid[:, 1]) > .15) | (mid[:, 2] < -.17) | (mid[:, 2] > .20)
    r, c, p = texels(SKIN); n = face[texels.of]; a = px['color'][r, c, :3]; ratio = a[:, 2] / np.maximum(a[:, 0], .02); bright = a.mean(1)
    skin = soft(ratio, 1.10, 1.17) * soft(-ratio, -1.50, -1.42) * soft(bright, .15, .21) * soft(p[:, 2], -.36, -.33); y = abs(p[:, 1])
    for s, zs in ((1, .341), (-1, .341)): skin = skin * soft(np.hypot((p[:, 1] - s * .0165) / 1.4, p[:, 2] - zs), .006, .011)
    M_ = np.zeros((N, N)); M_[r, c] = skin; even = np.zeros((N, N, 3)); full = blur(M_, 9) + 1e-6
    for q in range(3): even[..., q] = blur(px['color'][..., q] * M_, 9) / full
    k = (skin * soft(y, .17, .19) * soft(-y, -.375, -.36))[:, None]; a = a * (1 - k) + even[r, c] * k                       # scratches on the arms go
    # what the views draw: their light and dark finer than 12 pixels, where they and the model both have skin
    drawn, weight = np.zeros(len(r)), np.zeros(len(r))
    for name, way, side in (('front', (1, 0, 0), 1), ('back', (-1, 0, 0), -1), ('left', (0, 1, 0), 0), ('right', (0, -1, 0), 0)):
        im = bpy.data.images.load(__import__('os').path.abspath(__import__('os').path.join(more[0], name + '.png'))); S = im.size[0]; v = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(v); v = v.reshape(S, S, 4)[..., :3].astype(float)
        ink = v.min(2) < .86; rows = np.flatnonzero(ink.sum(1) > 6); K = (rows[-1] - rows[0]) / (co[:, 2].max() - co[:, 2].min()); body = ink[rows[0]:rows[0] + int(.3 * K)]; cols = np.flatnonzero(body.sum(0) > 6); mid_ = (cols[0] + cols[-1]) / 2
        low = p[:, 1] * side if side else p[:, 0] * (-1 if name == 'left' else 1); feet = co[co[:, 2] < co[:, 2].min() + .3]; at = (feet[:, 1].min() + feet[:, 1].max()) / 2 * side if side else (feet[:, 0].min() + feet[:, 0].max()) / 2 * (-1 if name == 'left' else 1)
        u = np.clip((mid_ + (low - at) * K).round().astype(int), 0, S - 1); w_ = np.clip((rows[0] + (p[:, 2] - co[:, 2].min()) * K).round().astype(int), 0, S - 1)
        l = v.mean(2); same = ((v[..., 2] > 1.10 * v[..., 0]) & (v[..., 2] < 1.55 * v[..., 0]) & (l > .08) & ink).astype(float); sure = np.clip((blur(same, 5) - .8) / .15, 0, 1); d = np.clip(blur(l, .8) / (blur(l * same, 12) / (blur(same, 12) + 1e-3) + 1e-3) - 1, -.45, .35) * sure
        g = np.clip(n @ np.array(way) - .35, 0, 1) * sure[w_, u]; drawn += d[w_, u] * g; weight += g
    drawn = drawn / np.maximum(weight, 1e-3) * np.clip(weight * 3, 0, 1); print('creases of the views on', f'{(weight * skin > .1).sum() / (skin > .5).sum():.0%}', 'of the skin')
    # rings round the joints, a net of fine folds and pores everywhere
    bump = lambda x, at, wide: np.exp(-((x - at) / wide) ** 2); limb = (y > .155) & (p[:, 2] > .05); turn = noise(p * 28, 1)[:, None] * .5
    ring = lambda q, seed: np.clip(1 - np.abs(noise(q, seed)) * 3.6, 0, 1)
    arms = ring(p * (24, 150, 24) + turn * 2, 2) * (.22 + 1.0 * bump(y, .275, .022) + .9 * bump(y, .352, .012) + .6 * bump(y, .415, .012) + .55 * bump(y, .468, .010) + .5 * bump(y, .20, .02))
    legs = ring(p * (24, 24, 130) + turn * 2, 3) * (.25 + .9 * bump(p[:, 2], -.205, .018) + .8 * bump(p[:, 2], -.268, .014)); head = ring(p * (22, 22, 120) + turn * 2, 4) * (.10 + .8 * soft(-p[:, 2], -.268, -.245) + .5 * bump(p[:, 2], .372, .012) * (y < .05))
    net = ring(p * 85 + turn * 3, 5) * ring(p * 60 + turn, 6); fold = np.where(limb, arms, np.where(p[:, 2] < 0, legs, head)); calm = np.where(limb | (p[:, 2] < 0), 1, .55)
    height = (.75 * drawn - .22 * np.clip(fold, 0, 1) - .10 * net * calm + .035 * noise(p * 420, 7)) * skin; tone = 1 + (.055 * noise(p * 17, 8) + .035 * noise(p * 60, 9)) * skin
    px['color'][r, c, :3] = np.clip(a * (tone * np.clip(1 + .95 * height, .55, 1.25))[:, None], 0, 1)
    # the same folds in the relief: slope of the height along the picture, in its own measure of space
    H_ = np.zeros((N, N)); H_[r, c] = height; W_ = np.zeros((N, N)); W_[r, c] = 1; H_ = np.where(W_ > 0, H_, blur(H_, 3) / (blur(W_, 3) + 1e-3)); H_ = blur(H_, .8)
    q3, p3 = uv[loops] * N, co[tri]; far = np.linalg.norm(p3[:, 1] - p3[:, 0], axis=1) / np.maximum(np.linalg.norm(q3[:, 1] - q3[:, 0], axis=1), 1e-6); texel = float(np.median(far[SKIN])); DEEP = .0042
    gx, gy = np.gradient(H_, axis=1)[r, c] * DEEP / texel, np.gradient(H_, axis=0)[r, c] * DEEP / texel; t = px['normal'][r, c, :3] * 2 - 1; t[:, 0] -= np.clip(gx, -.8, .8) * skin; t[:, 1] -= np.clip(gy, -.8, .8) * skin; px['normal'][r, c, :3] = t / np.linalg.norm(t, axis=1, keepdims=True) * .5 + .5; print('skin', int((skin > .5).sum()), 'texels of', round(texel * 1e3, 2), 'thousandths')
for k, i in img.items(): i.pixels.foreach_set(px[k].ravel()); i.update(); i.pack()
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_image_format='AUTO'); print('SAVED', len(me.loop_triangles))
