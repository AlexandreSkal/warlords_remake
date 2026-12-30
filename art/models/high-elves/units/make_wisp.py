"""Wisp and Ancient Wisp as solids, high detail and light (T694). No Tripo: glass that is seen through does not come out of a picture.

blender -b --factory-startup --python-exit-code 1 -P make_wisp.py -- <wisp|ancient-wisp> <out dir>
A shell of clear glass with veins, its far wall seen from inside (dark and solid, or the ball has no body), a core in the middle, a crystal of the team's blue over it, and nothing else: no metal (owner,
2026-12-30). Two materials on one picture: `solid` (core, crystal) and `glass` (alpha of the picture). The veins are noise in
space, so the ball has no seam. Longest side 1, front +X, up +Z, the foot of the ball at z = 0. Writes body-high.glb, body-light.glb.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
who, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True); old = who == 'ancient-wisp'; bpy.ops.wm.read_factory_settings(use_empty=True)
R = .405 if old else .385; CORE = R * (.52 if old else .31); GEM = R * (.25 if old else .37); C = np.array([0, 0, R]); rnd = np.random.default_rng(7 if old else 4)
W, H = 2048, 1024                                                       # the shell above, core and crystal side by side below


def noise(p, f, seed):
    """Gradient noise at the points p (n, 3), frequency f."""
    q = p * f + seed * 17.3; i = np.floor(q).astype(np.int64); t = q - i; s = t * t * t * (t * (t * 6 - 15) + 10); v = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                k = i + (a, b, c); h = (k[:, 0] * 374761393 + k[:, 1] * 668265263 + k[:, 2] * 2147483647 + seed * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16
                z = (h & 0xffff) / 32767.5 - 1; u = (h >> 16) / 65536 * 2 * math.pi; r = np.sqrt(np.maximum(0, 1 - z * z)); g = r * np.cos(u) * (t[:, 0] - a) + r * np.sin(u) * (t[:, 1] - b) + z * (t[:, 2] - c)
                v = v + g * np.where(a, s[:, 0], 1 - s[:, 0]) * np.where(b, s[:, 1], 1 - s[:, 1]) * np.where(c, s[:, 2], 1 - s[:, 2])
    return v
def cloud(p, f, seed, n=5): return sum(noise(p, f * 2 ** k, seed + k) * .55 ** k for k in range(n))
def ball(w, h):
    u, v = np.meshgrid((np.arange(w) + .5) / w * 2 * math.pi, (np.arange(h) + .5) / h * math.pi); return np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1).reshape(-1, 3)
def mix(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - a) * t[:, None]
def smooth(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


p = ball(W, H); warp = np.stack([cloud(p, 1.3, 20 + k, 3) for k in range(3)], -1); q = p + warp * (.75 if old else .6)
swirl = p @ np.array([[.3, .9, 0], [-.9, .3, 0], [0, 0, 1.]]) * (1, 1, 1.6)
ridge = lambda q, f, s, w: sum(np.clip(1 - np.abs(noise(q, f * 2 ** k, s + k)) * w, 0, 1) ** 2 * .6 ** k for k in range(4)) / 2.18
veil = smooth(cloud(q * (1, 1, 1.5), 1.6, 14), -.05, .5); streak = ridge(q * (1, 1, 1.7), 1.6, 3, 2.6); fine = ridge(q, 2.7, 9, 3.4); where_ = smooth(cloud(p, 1.2, 77, 2), -.25, .30)
if old:
    light = np.clip((smooth(streak, .34, .85) * 1.1 + veil * .45 + smooth(fine, .45, .9) * .4) * (.25 + .75 * where_), 0, 1); col = mix((22, 22, 25), (232, 234, 240), light); alpha = .16 + .80 * light
else:
    white, gold = np.clip((smooth(streak, .34, .85) + veil * .55) * (.2 + .8 * where_), 0, 1), smooth(fine, .42, .85) * (1 - .6 * where_); col = mix(mix((74, 67, 62), (240, 238, 232), white), (206, 152, 78), np.clip(gold - white * .6, 0, 1) * .9); alpha = .10 + .80 * np.maximum(white, gold * .85)
shell = np.concatenate([np.clip(col, 0, 255) / 255, np.clip(alpha, 0, .94)[:, None]], 1).reshape(H, W, 4)
p = ball(W // 2, H); q = p + np.stack([cloud(p, 1.6, 40 + k, 3) for k in range(3)], -1) * .5; a = cloud(q, 2.2, 50); b = cloud(q * (1, 1, 2.2), 3.5, 60)
if old: core = mix(mix((196, 74, 34), (120, 38, 24), smooth(a, .0, .4)), (232, 128, 66), smooth(b, .05, .45) * .8); core = mix(core, (222, 206, 200), smooth(1 - np.abs(cloud(q, 1.2, 70)) * 6, .55, 1) * .55)
else: core = mix(mix((222, 178, 104), (176, 128, 66), smooth(a, .02, .42)), (248, 222, 160), smooth(b, .05, .4) * .8)
core = np.concatenate([np.clip(core, 0, 255) / 255, np.ones((len(core), 1))], 1).reshape(H, W // 2, 4)
g = np.stack(np.meshgrid(np.arange(W // 2) / H, np.arange(H) / H), -1).reshape(-1, 2); g = np.concatenate([g, np.zeros((len(g), 1))], 1); a = cloud(g + cloud(g, 3, 80, 3)[:, None] * .2, 4, 85); face = (np.floor(g[:, 0] * 4) * 1.7 + np.floor(g[:, 1] * 2) * 2.3) % 1
gem = mix(mix((38, 76, 150), (22, 44, 98), smooth(a, 0, .4)), (150, 182, 226), smooth(1 - np.abs(cloud(g, 2.2, 90)) * 9, .6, 1) * .5) * (.86 + .3 * face)[:, None]
gem = np.concatenate([np.clip(gem, 0, 255) / 255, np.ones((len(gem), 1))], 1).reshape(H, W // 2, 4)
sheet = np.concatenate([shell, np.concatenate([core, gem], 1)], 0)[::-1].astype(np.float32)   # rows from below
img = bpy.data.images.new(who + '_color', W, 2 * H, alpha=True); img.alpha_mode = 'CHANNEL_PACKED'; img.pixels.foreach_set(sheet.ravel()); img.update(); img.pack()


def material(name, glass):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); x = t.nodes.new('ShaderNodeTexImage'); x.image = img; t.links.new(x.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .12 if glass else .38; b.inputs['Metallic'].default_value = 0
    if glass: t.links.new(x.outputs['Alpha'], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    m.use_backface_culling = True                                         # or the far wall would hide the core
    return m
MATS = [material('solid', False), material('glass', True)]
def sphere(bm, uv, r, n, m, box, mat, inward=False):
    P = [[bm.verts.new(C + r * np.array([math.cos(2 * math.pi * j / n) * math.sin(math.pi * i / m), math.sin(2 * math.pi * j / n) * math.sin(math.pi * i / m), math.cos(math.pi * i / m)])) for j in range(n if 0 < i < m else 1)] for i in range(m + 1)]
    for i in range(m):
        for j in range(n):
            k = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; k = [c for c in k if not (c[0] == 0 and c[1] == j + 1) and not (c[0] == m and c[1] == j + 1)]
            k = k[::-1] if inward else k; f = bm.faces.new([P[a][b % len(P[a])] for a, b in k]); f.smooth = True; f.material_index = mat
            for l, (a, b) in zip(f.loops, k): u = (b + (.5 if a in (0, m) else 0)) / n; l[uv].uv = (box[0] + u * box[2], box[1] - a / m * box[3])
def make(name, fine):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    sphere(bm, uv, CORE, *((48, 24) if fine else (16, 9)), (.002, .498, .496, .496), 0)
    z = 2 * R + GEM * .94; g = GEM * .98; X = [bm.verts.new((g * math.cos(a), g * math.sin(a), z)) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]; top, low = bm.verts.new((0, 0, z + GEM)), bm.verts.new((0, 0, z - GEM))
    for i in range(4):
        for tip, up in ((top, 1), (low, 0)):
            f = bm.faces.new((X[i], X[(i + 1) % 4], tip) if up else (X[(i + 1) % 4], X[i], tip)); x0 = .5 + i * .125; c = ((.01, .02), (.115, .02), (.0625, .23)); y0 = .25 * up
            for l, k in zip(f.loops, c): l[uv].uv = (x0 + k[0], y0 + k[1])
    sphere(bm, uv, R, *((96, 48) if fine else (32, 16)), (0, .999, 1, .498), 1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); sphere(bm, uv, R * .985, *((96, 48) if fine else (32, 16)), (0, .999, 1, .498), 0, True); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for m in MATS: me.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=f'{out}/{name}.glb', use_selection=True, export_format='GLB'); me.calc_loop_triangles(); print('STATS', who, name, len(me.loop_triangles), 'triangles', [round(v, 3) for v in o.dimensions]); return o
make('body-high', True).hide_render = True; make('body-light', False); bpy.ops.wm.save_as_mainfile(filepath=f'{out}/body-light.blend')
