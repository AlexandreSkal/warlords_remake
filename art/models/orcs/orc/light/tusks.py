"""The tusks of the Orc as shapes of their own (T668): reduced with the head they broke into splinters.

    blender -b --factory-startup --python-exit-code 1 -P tusks.py -- out <high.glb> <high without tusks.glb> <rings.json>
    blender -b --factory-startup --python-exit-code 1 -P tusks.py -- in  <body.glb> <body with tusks.glb> <rings.json>

`out` measures both on the high detail model, takes them off and closes the skin. `in` puts them back as curved cones of 5 sides
on the light model, painted in an empty place of its picture. Front +X, y to his left, z up, 1 tall.
"""
import json, sys
import bpy, bmesh
import numpy as np

mode, src, dst, rings = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world.identity(); me = o.data
bs = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def picture(sock):
    n = sock.links[0].from_node
    while n.type != 'TEX_IMAGE': n = next(i for i in n.inputs if i.links).links[0].from_node
    a = np.empty(n.image.size[0] * n.image.size[1] * 4, np.float32); n.image.pixels.foreach_get(a); return n.image, a.reshape(n.image.size[1], n.image.size[0], 4)


FROM, TO = .3645, .3925                                               # from the gum to the tip, height
if mode == 'out':
    col = picture(bs.inputs['Base Color'])[1]; N = len(col); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); uv = bm.loops.layers.uv.active; seen = {}; made = []
    for v in bm.verts:
        if v.co.x > .06 and .355 < v.co.z < .402 and .015 < abs(v.co.y) < .055 and v.link_loops: q = v.link_loops[0][uv].uv; seen[v] = col[int(q.y * N) % N, int(q.x * N) % N, :3]
    for side in (-1, 1):
        p = np.array([v.co for v, c in seen.items() if v.is_valid and c[0] > .6 and c[0] > 1.12 * c[1] and .0225 < side * v.co.y < .043]); out = []
        for z in np.linspace(FROM, TO - .003, 6):
            q = p[abs(p[:, 2] - z) < .0035]
            if len(q) < 4: continue
            a, b = np.percentile(side * q[:, 1], (4, 96)); r = (b - a) / 2; out.append([float(np.percentile(q[:, 0], 96) - r), float(side * (a + b) / 2), float(z), float(r)])
        t = np.array(out); z = t[:, 2]; t = np.stack([np.polyval(np.polyfit(z, t[:, k], 2), z) for k in range(4)], 1); t[:, 2] = z; t[:, 3] = np.minimum.accumulate(t[:, 3]); made.append(t.tolist()); print('tusk', side, len(p), t.round(4).tolist())
        gone = [v for v in seen if v.is_valid and v.co.z > FROM and v.co.z < .398 and (lambda c, r: np.hypot(v.co.x - c[0], v.co.y - c[1]) < r * 1.2 + .0012)([np.interp(v.co.z, z, t[:, k]) for k in (0, 1)], np.interp(v.co.z, z, t[:, 3]))]
        bmesh.ops.delete(bm, geom=gone, context='VERTS'); print('taken off', len(gone))
    skin = min(next(q for k in (1.05, .97) if (q := [v for v in seen if v.is_valid and v.link_loops and seen[v][1] > k * seen[v][0] and seen[v][1] > .25])), key=lambda v: abs(v.co.z - .385) + abs(abs(v.co.y) - .046)).link_loops[0][uv].uv.copy()
    edge = [e for e in bm.edges if e.is_boundary]; new = bmesh.ops.holes_fill(bm, edges=edge, sides=0)['faces']; new = bmesh.ops.triangulate(bm, faces=new)['faces'];
    for f in new:
        for l in f.loops: l[uv].uv = skin
    print('closed with', len(new), 'open', sum(e.is_boundary for e in bm.edges)); bm.to_mesh(me); bm.free(); json.dump(made, open(rings, 'w'))
else:
    images = [picture(bs.inputs[k]) for k in ('Base Color', 'Roughness', 'Normal')]; N = len(images[0][1]); me.calc_loop_triangles(); uv = np.array([l.uv for l in me.uv_layers.active.data]); used = np.zeros((N, N), bool)
    for t in me.loop_triangles:
        q = uv[list(t.loops)] * N; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 3, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 4; gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); M = np.vstack([q.T, [1, 1, 1]]); d = abs(np.linalg.det(M))
        if d < 1e-6: continue
        b = np.einsum('ij,jkl->ikl', np.linalg.inv(M), np.stack([gx + .5, gy + .5, np.ones(gx.shape)])); k = (b * (d / np.linalg.norm(q[[1, 2, 0]] - q[[2, 0, 1]], axis=1))[:, None, None]).min(0) > -3; used[np.clip(gy[k], 0, N - 1), np.clip(gx[k], 0, N - 1)] = True
    total = np.pad(used.cumsum(0).cumsum(1), ((1, 0), (1, 0))); W = H = None
    for H, W in ((256, 160), (160, 256), (192, 128), (128, 192), (128, 80), (80, 128), (96, 64), (64, 96), (64, 48), (48, 64)):
        free = np.argwhere(total[H:, W:] - total[:-H, W:] - total[H:, :-W] + total[:-H, :-W] == 0)
        if len(free): break
    else: raise SystemExit('no empty place in the picture for the tusks')
    r, c = free[0]; print('place in the picture', r, c, H, W); up = np.linspace(0, 1, H)[:, None]; side = np.linspace(0, 1, W)[None]
    grain = np.random.default_rng(1).normal(size=(1, W)); grain = np.convolve(np.tile(grain[0], 3), np.ones(7) / 7, 'same')[W:2 * W][None]; dirt = np.clip((.66 - up) / .66, 0, 1) ** 1.3
    ivory = np.array([.80, .66, .47]) * (1 + .05 * grain * (1 - up))[..., None] * (1 + .10 * up[..., None]); ivory = ivory * (1 - .62 * dirt[..., None]) + np.array([.24, .15, .09]) * .62 * dirt[..., None]
    images[0][1][r:r + H, c:c + W, :3] = np.clip(ivory, 0, 1); images[1][1][r:r + H, c:c + W, :3] = (1, .48, 0); images[2][1][r:r + H, c:c + W, :3] = (.5, .5, 1)
    bm = bmesh.new(); bm.from_mesh(me); lay = bm.loops.layers.uv.active; SIDES, THICK, TIP = 5, .0074, .3965          # 5 sides look thinner than the round, and the two measured ones differ a little
    for t in json.load(open(rings)):
        t = np.array(t); t = np.r_[[t[0] + (-.003, 0, -.005, 0)], t[[0, 2, 4]]]; t[:, 3] = THICK * np.array([1, 1, .76, .40]); h = np.linspace(0, 1, 4); out = np.sign(t[0, 1]); t[:, 1] += out * .0035 * h ** 2; t[:, 0] += .0045 * np.sin(np.pi * h) - .002; top = t[-1] + (-.0035, -out * .001, 0, 0); top[2] = TIP
        ring = [[bm.verts.new((x + k * np.cos(a), y + k * np.sin(a), z)) for a in np.arange(SIDES) * 2 * np.pi / SIDES] for x, y, z, k in t]; tip = bm.verts.new(top[:3]); place = lambda i, j: ((c + 5 + (W - 10) * i / SIDES) / N, (r + 5 + (H - 10) * j) / N); high = np.append((t[:, 2] - t[0, 2]) / (TIP - t[0, 2]), 1)
        for j in range(len(t)):
            for i in range(SIDES):
                n = (i + 1) % SIDES; q = [(ring[j][i], place(i, high[j])), (ring[j][n], place(i + 1, high[j]))] + ([(ring[j + 1][n], place(i + 1, high[j + 1])), (ring[j + 1][i], place(i, high[j + 1]))] if j + 1 < len(t) else [(tip, place(i + .5, 1))]); f = bm.faces.new([v for v, _ in q]); f.smooth = True
                for l, (_, at) in zip(f.loops, q): l[lay].uv = at
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for i, a in images: i.pixels.foreach_set(a.ravel()); i.update(); i.pack()
me.calc_loop_triangles(); bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_tangents=False, export_image_format='AUTO'); print('SAVED', len(me.loop_triangles))
