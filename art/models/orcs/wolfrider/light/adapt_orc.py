"""The rider of the wolf, made from the high detail body of the Orc (T677). No Tripo run.

    blender -b --factory-startup --python-exit-code 1 -P adapt_orc.py -- <orc body-high.glb> <out.glb>

Leaner waist, the long points of the mail cut to an even ragged hem, a brown leather band on the right wrist in place of the
cloth, a little more shaft on the boots, amber eyes, duller olive skin and a more worn blue. Front +X, his left +Y, 1 tall.
"""
import math, sys
import bpy, bmesh
import numpy as np

src, dst = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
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
N = img['color'].size[0]; ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def tables():
    global co, uv, tri, loops
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(float); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float)
    me.calc_loop_triangles(); n = len(me.loop_triangles); tri = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3); loops = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', loops); loops = loops.reshape(-1, 3)


def texels(keep):
    """Rows, columns and place of every texel of these triangles, a little over their edges."""
    R, C, P = [], [], []
    for t in np.flatnonzero(keep):
        q = uv[loops[t]] * N; x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 1; gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); M = np.vstack([q.T, [1, 1, 1]]); d = abs(np.linalg.det(M))
        if d < 1e-9: continue
        b = np.einsum('ij,jkl->ikl', np.linalg.inv(M), np.stack([gx, gy, np.ones(gx.shape)])); near = (b * (d / np.linalg.norm(q[[1, 2, 0]] - q[[2, 0, 1]], axis=1))[:, None, None]).min(0) > -1.2
        R.append(np.clip(gy[near].astype(int), 0, N - 1)); C.append(np.clip(gx[near].astype(int), 0, N - 1)); P.append(b[:, near].T @ co[tri[t]])
    return np.concatenate(R), np.concatenate(C), np.concatenate(P)


# --- the points of the mail, before and behind: cut to the height of the rest, ragged ------------------------------------
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); L = bm.loops.layers.uv.active;
line = lambda y: -.105 - .013 * abs(((y * 34 + .3 * math.sin(y * 90)) % 1) * 2 - 1)                  # from here down the cloth hangs free of the thighs
low = [v for v in bm.verts if v.co.z < line(v.co.y) and -.185 < v.co.z and abs(v.co.y) < .075 and abs(v.co.x) > .05]; ok = set(low); gone = set()
for sign in (1, -1):
    tip = min((v for v in low if v.co.x * sign > .04 and abs(v.co.y) < .03), key=lambda v: v.co.z); todo = [tip]; gone.add(tip)
    while todo:
        for e in todo.pop().link_edges:
            for v in e.verts:
                if v in ok and v not in gone: gone.add(v); todo.append(v)
print('points of the mail: vertices', len(gone), 'x', round(min(v.co.x for v in gone), 3), round(max(v.co.x for v in gone), 3), 'y', round(min(v.co.y for v in gone), 3), round(max(v.co.y for v in gone), 3))
bmesh.ops.delete(bm, geom=list(gone), context='VERTS'); edge = [e for e in bm.edges if e.is_boundary]
new = bmesh.ops.triangulate(bm, faces=bmesh.ops.holes_fill(bm, edges=edge, sides=0)['faces'])['faces']
rim = min((v for v in bm.verts if abs(v.co.y) < .03 and .085 < v.co.x and -.09 < v.co.z < -.06), key=lambda v: abs(v.co.y) + abs(v.co.z + .075)).link_loops[0][L].uv.copy()      # the rim takes one place of the mail
for f in new:
    for l in f.loops: l[L].uv = rim
print('closed with', len(new), 'open', sum(e.is_boundary for e in bm.edges)); bm.to_mesh(me); bm.free(); tables()

# --- colours -------------------------------------------------------------------------------------------------------------
c = px['color'][..., :3]; r, g, b = c[..., 0], c[..., 1], c[..., 2]; grey = (c @ np.array([.3, .59, .11], np.float32))[..., None]
skin = (ramp(g / np.maximum(r, .02), 1.02, 1.12) * ramp(g / np.maximum(b, .02), 1.25, 1.5))[..., None]; blue = ramp(b / np.maximum(r, .02), 1.15, 1.4)[..., None] * ramp(b / np.maximum(g, .02), 1.05, 1.2)[..., None]
c = c * (1 - skin) + (grey + (c - grey) * .82) * np.array([1.02, .965, .92]) * skin; c = c * (1 - blue) + (grey + (c - grey) * .80) * np.array([1.02, 1, .98]) * blue

mid = co[tri].mean(1); R, C, P = texels((abs(mid[:, 1]) < .05) & (mid[:, 2] > .400) & (mid[:, 2] < .435) & (mid[:, 0] > .05)); q = c[R, C]; iris = (q[:, 0] > 1.6 * q[:, 1]) & (q[:, 0] > .35); v = q[iris][:, :1]
c[R[iris], C[iris]] = np.clip(v * np.array([1.08, .62, .12]), 0, 1); print('iris texels', int(iris.sum()), P[iris].mean(0).round(3))

# --- the band on the right wrist -----------------------------------------------------------------------------------------
R, C, P = texels((mid[:, 1] < -.33) & (mid[:, 1] > -.43)); q = c[R, C]; pale = (q[:, 0] > 1.04 * q[:, 1]) & (q[:, 2] > .6 * q[:, 0]) & (q[:, 0] > .5) & (abs(P[:, 1] + .384) < .034); y0, y1 = np.percentile(P[pale, 1], (1, 99)); y0 -= .0015; y1 += .0015; print('cloth from', y0.round(4), 'to', y1.round(4))
w = np.flatnonzero((co[:, 1] > y0 - .006) & (co[:, 1] < y1 + .006)); p = co[w]; y = p[:, 1]; line = [np.polyfit(y, p[:, k], 1) for k in (0, 2)]; polar = lambda p: (np.hypot(*(d := np.stack([p[:, 0] - np.polyval(line[0], p[:, 1]), p[:, 2] - np.polyval(line[1], p[:, 1])], 1)).T), np.arctan2(d[:, 1], d[:, 0]))
rad, th = polar(p); half = (y1 - y0) / 2; s = (y - y0) / half - 1; F = lambda t, s: np.stack([h * s ** j for j in range(2) for h in [np.ones(len(t))] + [f(t * k) for k in (1, 2, 3) for f in (np.cos, np.sin)]], 1)
inside = abs(s) < .9; k = np.linalg.lstsq(F(th[inside], s[inside]), rad[inside], rcond=None)[0]; skin_r = F(th, np.sign(s) * np.minimum(abs(s), 1)) @ k
rim = np.exp(-((abs(s) - .84) / .09) ** 2) * .0011; to = skin_r + .0012 + rim; on = 1 - ramp(abs(s), .97, 1.12); new_r = rad * (1 - on) + to * on; f = new_r / np.maximum(rad, 1e-6)
for a, j in ((0, 0), (2, 1)): base = np.polyval(line[j], y); co[w, a] = base + (p[:, a] - base) * f
rng = np.random.default_rng(3); cells = rng.random((24, 64))
def noise(u, v, n):
    x, y = (u % 1) * n, (v % 1) * n / 3; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = ramp(x - i, 0, 1), ramp(y - j, 0, 1); G = lambda i, j: cells[j % 24, (i % n) % 64]; return (G(i, j) * (1 - a) + G(i + 1, j) * a) * (1 - b) + (G(i, j + 1) * (1 - a) + G(i + 1, j + 1) * a) * b
near = (P[:, 1] > y0 - .014) & (P[:, 1] < y1 + .009); R, C, P = R[near], C[near], P[near]; rad, th = polar(P); s = (P[:, 1] - y0) / half - 1; u = th / 2 / math.pi; band = abs(s) < 1.0
grain = .55 * noise(u, s * .3 + .5, 24) + .3 * noise(u, s * .5 + .4, 48) + .15 * noise(u, s + .2, 64); leather = np.array([.300, .185, .125]) * (.62 + .76 * grain)[:, None]
leather *= (1 - .55 * np.exp(-((abs(s) - .70) / .05) ** 2) - .45 * ramp(abs(s), .90, 1.0) + .22 * np.exp(-((abs(s) - .84) / .07) ** 2))[:, None]      # a groove inside the rim, a worn rim, a dark edge
turn = (u * 12) % 1 - .5; size = np.hypot(turn / 12 * 2 * math.pi * .036, s * half); stud = size < .0024; ring = (size < .0036) & ~stud
leather[ring] *= .45; leather[stud] = np.array([.42, .39, .36]) * (1.15 - size[stud] / .0024 * .55)[:, None]
c[R[band], C[band]] = leather[band]; px['orm'][R[band], C[band], :3] = (1, .72, 0); px['orm'][R[band & stud], C[band & stud], :3] = (1, .5, .6); px['normal'][R[band], C[band], :3] = (.5, .5, 1)
off = ~band; q = px['color'][R, C]; green = (q[:, 1] > 1.03 * q[:, 0]) & (q[:, 1] > 1.25 * q[:, 2]) & (q[:, 1] > .22); bad = off & ((q[:, 2] > .66 * q[:, 1]) | (q[:, 1] < .22)); good = np.flatnonzero(off & green)      # skin beside it, where the cloth left its colour
for i in np.flatnonzero(bad): j = good[np.argmin(((P[good] - P[i]) ** 2 * (1, .2, 1)).sum(1))]; c[R[i], C[i]] = c[R[j], C[j]]
print('band texels', int(band.sum()), 'skin mended', int(bad.sum()))

# --- leaner, and the shaft of the boots ----------------------------------------------------------------------------------
z = co[:, 2]; trunk = (abs(co[:, 1]) < .21) & (z < .26); lean = np.interp(z, [-.24, -.10, -.02, .08, .15, .24], [0, .55, 1, 1, .75, 0]) * trunk
co[:, 1] *= 1 - .09 * lean; co[:, 0] = .004 + (co[:, 0] - .004) * (1 - .12 * lean); co[:, 2] = np.interp(z, [-1, -.44, -.345, -.215, 1], [-1, -.44, -.318, -.215, 1])
me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update(); px['color'][..., :3] = np.clip(c, 0, 1)
for k, i in img.items(): i.pixels.foreach_set(px[k].ravel()); i.update(); i.pack()
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
for p in me.polygons: p.use_smooth = True
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_tangents=False); print('SAVED', len(me.polygons))
