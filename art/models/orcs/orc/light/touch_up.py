"""Paint what Tripo left dull on the high detail body of the Orc: eyes, tips of the tusks, stains of ear and wrist cloth (T668).

    blender -b --factory-startup --python-exit-code 1 -P touch_up.py -- <in.glb> <out.glb> [eyes]

`eyes`: only the eyes and the hem of the hood, for the light model, where the bake broke them.

Eyes after the approved concept (`concept/character` character-front.png): amber iris, black pupil, a dark line under the lid.
Places are read off a front view of the model, 1 tall, front +X: y to his left, z up.
"""
import os, sys
import bpy, bmesh
import numpy as np

ONLY = 'eyes' in sys.argv; src, dst = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world.identity(); me = o.data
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


def texels(keep):
    """Rows, columns and place in the world of every texel of these triangles, with one texel of margin."""
    R, C, P = [], [], []
    for t in np.flatnonzero(keep):
        q = uv[loops[t]] * N; x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 1; gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); M = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(M)) < 1e-9: continue
        b = np.einsum('ij,jkl->ikl', np.linalg.inv(M), np.stack([gx, gy, np.ones(gx.shape)])); high_ = abs(np.linalg.det(M)) / np.linalg.norm(q[[1, 2, 0]] - q[[2, 0, 1]], axis=1); near = (b * high_[:, None, None]).min(0) > -1.2; R.append(np.clip(gy[near].astype(int), 0, N - 1)); C.append(np.clip(gx[near].astype(int), 0, N - 1)); P.append(b[:, near].T @ co[tri[t]])
    return np.concatenate(R), np.concatenate(C), np.concatenate(P)


at = np.zeros((len(co), 3)); at[tri.ravel()] = px['color'][(uv[loops.ravel(), 1] * N).astype(int) % N, (uv[loops.ravel(), 0] * N).astype(int) % N, :3]; ivory = (at[:, 0] > .6) & (at[:, 0] > 1.12 * at[:, 1])      # before anything is painted
soft = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
UNIT = .09 / 500                                                  # one step of the view the lids were read from: 500 steps for .09, middle at y 0, z .40
LIDS = {-1: dict(x=(72, 95, 125, 160, 190), top=(131, 122, 119, 128, 148), low=(137, 158, 169, 166, 154), iris=(130, 144)),
        1: dict(x=(325, 352, 390, 420, 448), top=(149, 130, 119, 121, 130), low=(155, 163, 167, 159, 137), iris=(385, 143))}
for side, e in LIDS.items():
    r, c, p = texels((abs(mid[:, 1] - side * .024) < .018) & (abs(mid[:, 2] - .419) < .012) & (mid[:, 0] > .05) & (face[:, 0] > -.2))
    x, y = 250 + p[:, 1] / UNIT, 250 - (p[:, 2] - .40) / UNIT; top, low = np.interp(x, e['x'], e['top']), np.interp(x, e['x'], e['low']); span = soft(x, e['x'][0] - 2, e['x'][0] + 6) * soft(-x, -e['x'][-1] - 2, -e['x'][-1] + 6)
    inside = span * soft(y, top - 2, top + 2) * soft(-y, -low - 2, -low + 2); d = np.hypot(x - e['iris'][0], y - e['iris'][1])
    white = np.array([.50, .40, .29]) * (1 - .45 * soft(d, 25, 60))[:, None]                      # dirty, darker to the corners
    amber = np.array([.42, .15, .03]) + (np.array([.88, .47, .10]) - np.array([.42, .15, .03])) * (soft(y, 128, 160) * soft(-d, -21, -9))[:, None]
    k = soft(-d, -25, -22)[:, None]; col = white * (1 - k) + amber * k; k = (soft(d, 18, 21) * soft(-d, -25, -22))[:, None]; col = col * (1 - .75 * k); k = soft(-d, -10.5, -8)[:, None]; col = col * (1 - k) + np.array([.02, .012, .01]) * k
    k = soft(-np.hypot(x - e['iris'][0] + 8, y - e['iris'][1] + 8), -5, -3)[:, None]; col = col * (1 - .6 * k) + .6 * k
    col = col * (1 - .55 * soft(-(y - top), -12, -2))[:, None]                                                                                       # shadow of the lid
    a = px['color'][r, c, :3]; line = span * np.maximum(soft(-abs(y - top), -5, -2), .6 * soft(-abs(y - low), -4, -1.5)); a = a * (1 - inside[:, None]) + col * inside[:, None]; a = a * (1 - .8 * line[:, None]) + np.array([.07, .05, .03]) * .8 * line[:, None]
    px['color'][r, c, :3] = a; w = inside[:, None]; px['orm'][r, c, 1:3] = px['orm'][r, c, 1:3] * (1 - w) + np.array([.45, 0]) * w; px['normal'][r, c, :3] = px['normal'][r, c, :3] * (1 - w) + np.array([.5, .5, 1]) * w; print('eye', side, int((inside > .5).sum()), 'texels')


def stain(keep, bad, name, like=None):
    """Texels that are off get the usual colour round them, with a soft edge."""
    r, c, _ = texels(keep); a = px['color'][r, c, :3]; k = bad(a); good = np.median(a[~k if like is None else like(a)], 0); wide = np.zeros((N, N), np.float32); wide[r[k], c[k]] = 1
    for _ in range(4): wide = np.maximum(wide, .25 * (np.roll(wide, 1, 0) + np.roll(wide, -1, 0) + np.roll(wide, 1, 1) + np.roll(wide, -1, 1)) * 1.6).clip(0, 1)
    w = wide[r, c][:, None]; grey = np.clip(a.mean(1, keepdims=True) / good.mean(), .6 if like is None else .8, 1.15); px['color'][r, c, :3] = a * (1 - w) + good * grey * w; print(name, int(k.sum()), 'of', len(k), 'texels', good.round(2))


if ONLY:                                                             # the bake met the neck through the hem of the hood
    stain((abs(mid[:, 1]) > .064) & (abs(mid[:, 1]) < .11) & (mid[:, 2] > .33) & (mid[:, 2] < .39) & (mid[:, 0] < .03) & (face[:, 2] > .35), lambda a: (a[:, 1] > .97 * a[:, 0]) & (a[:, 2] < .97 * a[:, 1]), 'hood', lambda a: a[:, 2] > 1.05 * a[:, 1])
else:
    stain((abs(mid[:, 1]) > .06) & (abs(mid[:, 1]) < .13) & (mid[:, 2] > .385) & (mid[:, 2] < .48), lambda a: (a[:, 1] > .60) & (a[:, 1] > 1.25 * a[:, 2]), 'ears')
    cloth = (mid[:, 1] < -.361) & (mid[:, 1] > -.393) & (mid[:, 2] > .2)
    stain(cloth, lambda a: a[:, 2] < .80 * a[:, 1], 'wrist cloth', lambda a: (a.min(1) > .45) & (a[:, 0] > a[:, 1]))

    for side in (-1, 1):                                             # what is above the narrowest place of a tusk goes into its tip
        near = ivory & (abs(co[:, 1] - side * .036) < .012) & (co[:, 0] > .07) & (co[:, 2] > .37); ring = near & (abs(co[:, 2] - .3915) < .0012); tip = near & (co[:, 2] > .3915) & (co[:, 2] < .400); spot = co[ring].mean(0) + (0, 0, .0012); print('tusk', side, int(ring.sum()), int(tip.sum()), spot.round(4))
        for i in np.flatnonzero(tip): me.vertices[i].co = spot
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=[] if ONLY else bm.edges, dist=1e-6); bm.to_mesh(me); bm.free()
for k, i in img.items(): i.pixels.foreach_set(px[k].ravel()); i.update(); i.pack()
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_tangents=False, export_image_format='AUTO'); print('SAVED', len(me.loop_triangles))
