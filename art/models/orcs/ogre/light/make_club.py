"""The club of the Ogre as a solid, high detail and light, painted by its approved views (T678). No Tripo.

    blender -b --factory-startup --python-exit-code 1 -P make_club.py -- <views/club dir> <out dir>

The outline of the bare wood was read on views/club, between the spikes; the drawn spikes are painted over with wood beside them and
stand on it as stones of their own, where front.png and left.png show them, and spread alike on the sides nobody drew.
1 long, head up (+Z), broad side to +X, origin at the middle. Writes club-high.glb, club-light.glb and .blend.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export

views, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
X0, X1, L = 82, 1896, 1886.                                                   # pixels: knob, end of the wood, whole length with the last stone
PROFILE = np.array([(82, 0, 0), (86, 32, 30), (100, 62, 58), (128, 87, 83), (162, 96, 92), (195, 85, 81), (232, 73, 70), (234, 77, 73), (400, 72, 69), (592, 67, 64), (597, 59, 56), (700, 60, 58), (800, 66, 62), (900, 80, 75),
                    (1000, 103, 96), (1100, 130, 112), (1200, 158, 128), (1300, 176, 142), (1400, 190, 153), (1550, 206, 163), (1700, 205, 160), (1790, 176, 140), (1845, 130, 108), (1880, 76, 66), (1893, 34, 30), (1896, 0, 0)], float)
DRAWN = {'front': [(1145, 935, 70), (1135, 895, 60), (1330, 985, 74), (1195, 1105, 70), (1383, 1172, 74), (1560, 1056, 74), (1712, 940, 74), (1722, 1170, 72), (1490, 865, 74), (1300, 850, 62), (1460, 810, 60), (1640, 810, 74), (1810, 850, 66), (1880, 905, 50),
                   (1890, 1015, 74), (1885, 1130, 60), (1820, 1200, 40), (1725, 1255, 50), (1570, 1250, 68), (1370, 1240, 58), (1205, 1230, 64), (1062, 1170, 58)],
         'left': [(1285, 962, 78), (1495, 875, 72), (1712, 897, 72), (1560, 1080, 76), (1172, 1110, 62), (1355, 1160, 70), (1700, 1180, 72), (1870, 990, 72), (1145, 880, 58), (1310, 860, 52), (1460, 840, 50), (1655, 830, 66), (1800, 880, 56), (1880, 925, 40),
                  (1920, 1010, 60), (1870, 1120, 50), (1820, 1160, 40), (1525, 1205, 60), (1150, 1160, 40), (1300, 1170, 30)]}
# where the stones stand: pixel along the club, degrees round it (0 = front, 90 = the upper edge of front.png)
STONES = [(1145, 52), (1330, 18), (1195, -22), (1383, -42), (1560, -4), (1712, 29), (1722, -43), (1490, 60), (1300, 98), (1460, 118), (1645, 92), (1062, -88), (1203, -95), (1370, -98), (1570, -88), (1727, -100),
          (1150, 142), (1255, -150), (1335, 165), (1440, -142), (1545, 158), (1590, -170 + 30), (1690, -178), (1705, 134)]
RIM = [(1800, a) for a in (62, 2, -62, -118, 176, 116)]                       # round the end, leaning forward, and one on the tip


def picture(name):
    im = bpy.data.images.load(os.path.abspath(os.path.join(views, name + '.png'))); n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(n, n, 4)[::-1, :, :3].copy()


def bare(name):
    """The drawing with wood in place of each stone: the best clean disc of the same picture, turned grain on grain."""
    a = picture(name); src = a.copy(); y, x = np.mgrid[0:2048, 0:2048]; bad = a.min(2) > .86
    for cx, cy, r in DRAWN[name]: bad |= (x - cx) ** 2 + (y - cy) ** 2 < r * r
    whole = np.cumsum(np.cumsum(np.pad(bad, ((1, 0), (1, 0))).astype(int), 0), 1); rng = np.random.default_rng(3); done = ~bad
    # strokes along the grain, three pixels high, taken from where the wood is clean
    good = [(px, py) for px in range(1080, 1840, 6) for py in range(840, 1240, 4) if whole[py + 14, px + 46] - whole[py, px + 46] - whole[py + 14, px] + whole[py, px] == 0]
    assert len(good) > 30, 'no clean wood'; acc, w = np.zeros_like(a), np.zeros(a.shape[:2])
    wx = np.hanning(48)[1:-1]; wy = np.hanning(16)[1:-1]; k = np.outer(wy, wx) + 1e-4
    for py in range(740, 1310, 6):
        for px in range(1000 - rng.integers(20), 1960, 18):
            if not bad[py:py + 14, px:px + 46].any(): continue
            gx, gy = good[rng.integers(len(good))]; p = src[gy:gy + 14, gx:gx + 46]; acc[py:py + 14, px:px + 46] += p * k[..., None]; w[py:py + 14, px:px + 46] += k
    fill = acc / np.maximum(w, 1e-6)[..., None]; use = bad & (w > 0); a[use] = fill[use]
    soft = np.stack([a[..., c] for c in range(3)], 2); print(name, 'clean places', len(good)); return soft


def centre(name):
    """The middle of the wood: measured on the bare handle, read on the head, where stones break the outline."""
    ink = picture(name).min(2) < .80; at = [(x, float(np.nonzero(ink[:, x])[0][[0, -1]].mean())) for x in range(100, 1000, 25)]; return at + {'front': [(1200, 1050), (1550, 1032), (1896, 1015)], 'left': [(1200, 1019), (1550, 1020), (1896, 1010)]}[name]


CENTRE = {k: centre(k) for k in ('front', 'left')}
wide = lambda px, k: np.interp(px, PROFILE[:, 0], PROFILE[:, k])
wood = {k: bare(k) for k in ('front', 'left')}
S = 2048; H = 1700                                                            # picture: the wood below, the stones in the band above
v, u = np.mgrid[0:H, 0:S]; px = X0 + (v + .5) / H * (X1 - X0); q = (u + .5) / S * 2 * math.pi
def sample(k, side, half): c = np.interp(px, *zip(*CENTRE[k])); y = c - side * half * .93; return wood[k][np.clip(y.round().astype(int), 0, 2047), np.clip(px.round().astype(int), 0, 2047)]
f = np.clip((np.abs(np.cos(q)) - .55) / .3, 0, 1); f = (f * f * (3 - 2 * f))[..., None]
sheet = np.ones((S, S, 4), np.float32); sheet[:H, :, :3] = np.clip(sample('front', np.sin(q), wide(px, 1)) * f + sample('left', -np.cos(q), wide(px, 2)) * (1 - f), 0, 1)
FACES = [('front', 1712, 938, 60), ('front', 1560, 1056, 58), ('front', 1192, 1104, 56), ('left', 1290, 958, 60), ('front', 1330, 985, 58)]   # stones drawn from above
B = S - H - 8
for i, (k, cx, cy, r) in enumerate(FACES):
    y, x = np.mgrid[0:B, 0:B] / B * 2 - 1; d = np.hypot(x, y); s = np.minimum(1, .97 / np.maximum(d, 1e-6)); a = picture(k); p = a[(cy + y * s * r).round().astype(int), (cx + x * s * r).round().astype(int)]
    g = p.mean(2, keepdims=True); sheet[H + 4:H + 4 + B, 4 + i * (B + 6):4 + i * (B + 6) + B, :3] = np.clip(p * (1.0 + .10 * (.6 - g)), 0, 1)
grey = sheet[:H, :, :3].mean(2); kern = np.hanning(9); kern /= kern.sum()
for axis in (0, 1): grey = np.apply_along_axis(lambda z: np.convolve(z, kern, 'same'), axis, grey)
low_ = grey.copy(); kb = np.ones(61) / 61
for axis in (0, 1): low_ = np.apply_along_axis(lambda z: np.convolve(np.pad(z, 30, 'reflect'), kb, 'valid'), axis, low_)
relief = np.clip(grey - low_, -.12, .10)
im = bpy.data.images.new('club_high_color', S, S); im.pixels.foreach_set(sheet.ravel()); im.update(); im.pack()
M = bpy.data.materials.new('club'); M.use_nodes = True; nt = M.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .84; b.inputs['Metallic'].default_value = 0
up = lambda p: (p - X0) / L - .5


def build(name, fine):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv'); sides = 220 if fine else 10
    steps = np.unique(np.concatenate([np.linspace(X0, X1, 560), PROFILE[:, 0]])) if fine else [82, 104, 162, 232, 597, 900, 1120, 1330, 1550, 1710, 1820, 1880, 1896]
    full = 1 if fine else 1.05; rows = []
    for p in steps:
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides; r = 0
            if fine and 82 < p < 1896: r = relief[min(int((p - X0) / (X1 - X0) * H), H - 1), min(int(i / sides * S), S - 1)] * 60 * min(1, wide(p, 1) / 60)
            ring.append(Vector(((wide(p, 2) * full + r) / L * math.cos(a), (wide(p, 1) * full + r) / L * math.sin(a), up(p))))
        rows.append([bm.verts.new(c) for c in ([ring[0]] if p in (82, 1896) else ring)])
    for (p0, a), (p1, c) in zip(zip(steps, rows), list(zip(steps, rows))[1:]):
        for i in range(sides):
            q4 = [(a[i % len(a)], i, p0), (a[(i + 1) % len(a)], i + 1, p0), (c[(i + 1) % len(c)], i + 1, p1), (c[i % len(c)], i, p1)]; q4 = [e for j, e in enumerate(q4) if e[0] not in [d[0] for d in q4[:j]]]
            face = bm.faces.new([e[0] for e in q4]); face.smooth = True
            for l, e in zip(face.loops, q4): l[uv].uv = (e[1] / sides, (e[2] - X0) / (X1 - X0) * H / S)
    rng = np.random.default_rng(5)
    def stone(at, way, r, h, which, turn):
        """A blunt rough cone in a low collar of wood; seen from above it carries a drawn stone."""
        k = Matrix.Translation(at) @ Vector((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4() @ Matrix.Rotation(turn, 4, 'Z'); n = 28 if fine else 5; shape = [(1.0, -.25), (1.0, 0), (.93, .10), (.80, .25), (.60, .48), (.40, .70), (.20, .89), (.07, .985), (0, 1.0)] if fine else [(1.10, -.22), (0, 1.03)]
        edge = 1 + .06 * np.sin(np.arange(n) * 2 * math.pi / n * 5 + turn) + rng.normal(0, .03, n) if fine else np.ones(n); prev = None
        for m, z in shape:
            ring = [k @ Vector((r * m * edge[i] * (1 + (rng.normal(0, .02) if fine else 0)) * math.cos(2 * math.pi * i / n), r * m * edge[i] * math.sin(2 * math.pi * i / n), h * z)) for i in range(n)] if m else [k @ Vector((0, 0, h))]
            cur = [(bm.verts.new(c), m, i) for i, c in enumerate(ring)]
            if prev:
                for i in range(n):
                    q4 = [prev[i], prev[(i + 1) % n], *([cur[(i + 1) % n], cur[i]] if m else [cur[0]])]; face = bm.faces.new([e[0] for e in q4]); face.smooth = fine
                    for l, e in zip(face.loops, q4):
                        a = 2 * math.pi * e[2] / n; c = B / 2 * .96 * min(e[1], 1); l[uv].uv = ((4 + which * (B + 6) + B / 2 + c * math.cos(a)) / S, (H + 4 + B / 2 + c * math.sin(a)) / S)
            prev = cur
    for j, (p, deg) in enumerate(STONES + RIM):
        a = math.radians(deg); lean = .75 if j >= len(STONES) else np.clip(-(wide(p + 20, 1) - wide(p - 20, 1)) / 40, -.35, .5); ex, ey = wide(p, 2) / L, wide(p, 1) / L
        n = Vector((math.cos(a) / ex, math.sin(a) / ey, 0)).normalized(); size = np.interp(p, (1050, 1250, 1900), (.030, .034, .033)); stone(Vector((ex * math.cos(a), ey * math.sin(a), up(p))) - n * .002, (n + Vector((0, 0, lean))).normalized(), size * (.88 if j >= len(STONES) else 1), .050, j % 5, j * 1.7)
    stone(Vector((0, 0, up(1884))), Vector((0, 0, 1)), .036, .5 - up(1884), 3, .4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(M); return o


high = build('club_high', True); low = build('club_light', False)
bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); bpy.context.view_layer.objects.active = high
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'club-high.glb'), use_selection=True, export_format='GLB')
print('STATS high', sum(len(p.vertices) - 2 for p in high.data.polygons), 'long', round(high.dimensions.z, 3))
low.data.materials.clear(); low.data.uv_layers.remove(low.data.uv_layers[0]); bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
bake_from_high(high, low, out, 1024, .013, .034, angle=50)
export(low, high, out, 'club-light')
