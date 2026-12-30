"""The staff of the Goblin Shaman as a solid, high detail and light, painted by its approved views (T680). No Tripo.

    blender -b --factory-startup --python-exit-code 1 -P make_staff.py -- <views/staff dir> <out dir>

After make_club.py of the Goblin: the pole follows the outlines of front.png and left.png, its bark goes in where the drawing is dark. The
three rings of bone are solids of their own. 1 long, head up (+Z), front of the drawing to +X, origin at the middle.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from PIL import Image
views, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
W, H = 2048, 200                                                                 # each side lies in a strip of the picture


def strip(name):
    """The drawing lies with the foot at the left: cut to the staff, scaled to 2000 px of length."""
    im = Image.open(os.path.join(views, name + '.png')).convert('RGB'); ink = np.asarray(im).min(2) < 225; r, c = np.where(ink.sum(1) > 3)[0], np.where(ink.sum(0) > 3)[0]; im = im.crop((c[0], r[0], c[-1] + 1, r[-1] + 1))
    a = np.asarray(im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS), np.float32) / 255; ink = a.min(2) < .88; e = np.array([np.where(k)[0][[0, -1]] if k.any() else (a.shape[0] // 2,) * 2 for k in ink.T], float); e[:, 1] += 1
    return a, ink, e.mean(1), (e[:, 1] - e[:, 0]) / 2


V = [strip(k) for k in ('front', 'left')]; half = V[0][3]
pole = np.median(half[1200:1500]); big = half > pole * 1.30; big[:1500] = False; runs, i = [], 0      # the rings stand out of the pole
while i < 2000:
    if big[i]:
        j = i
        while j < 2000 and big[j]: j += 1
        if j - i > 15 and half[i:j].max() > pole * 1.6: runs.append((i, j))
        i = j
    i += 1
print('rings', runs, 'pole', pole, 'ring', half[1500:].max()); assert len(runs) == 3
k = np.hanning(31); k /= k.sum(); smooth = lambda v: np.convolve(np.pad(v, 15, 'edge'), k, 'valid'); lines = []
for a, ink, mid, h in V:
    ok = np.ones(2000, bool)
    for i, j in runs: ok[i - 6:j + 6] = False
    t = np.arange(2000); h = h.copy(); h[:28] = h[28]; lines.append((smooth(np.interp(t, t[ok], mid[ok])), smooth(np.interp(t, t[ok], h[ok]))))      # the foot is blunt
sheet = np.full((W, W, 3), .3, np.float32); Y0 = (20, 260); FLAT = 80            # each side drawn straight and equally wide all along, so that no wide triangle leaves the paint
for (a, ink, mid, h), y in zip(V, Y0):
    u = (np.arange(2 * FLAT + 40) + .5 - FLAT - 20) / FLAT; low = np.array([h[max(0, i - 3):i + 4].min() for i in range(2000)]) - 3; at = np.clip(mid[None] + np.clip(u, -1, 1)[:, None] * low[None], 0, a.shape[0] - 1.01); i = at.astype(int); f = (at - i)[..., None]; k_ = np.arange(2000)[None]
    sheet[y:y + len(u), 24:2024] = a[i, k_] * (1 - f) + a[i + 1, k_] * f
uv = lambda side, x, u: ((24 + x) / W, 1 - (Y0[side] + FLAT + 20 + u * FLAT) / W)
grey = [np.apply_along_axis(lambda v: np.convolve(v, np.hanning(9) / np.hanning(9).sum(), 'same'), 1, a.mean(2)) for a, *_ in V]
P = {}


def build(fine):
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); m = 96 if fine else 7
    xs = np.linspace(3, 1996, 900) if fine else np.array([3, 24, 420, 860, 1290, 1560, 1900, 1965, 1996])
    def shape(x, g): c, s = math.cos(g), math.sin(g); q = [np.interp(x, np.arange(2000), l[i]) for l in lines for i in (0, 1)]; end = min(1, math.sqrt(min(x, 1999 - x) / 9 + .12)) if x > 1000 else max(.78, min(1, math.sqrt(x / 9 + .12))); return c * q[3] * end, s * q[1] * end, q
    def face(verts, info):
        f = bm.faces.new(verts); f.smooth = True; g = sum(math.cos(i[1]) for i in info), sum(math.sin(i[1]) for i in info); side = 0 if abs(g[0]) >= abs(g[1]) else 1
        for l, (x, g, r) in zip(f.loops, info):
            l[L].uv = uv(side, x, (math.sin(g) if side == 0 else math.cos(g)) * .92)
    rows = []
    for x in xs:
        row = []
        for j in range(m):
            g = 2 * math.pi * j / m; a, b, q = shape(x, g); d = 1 if not fine else 1 + .32 * float(np.clip((abs(math.cos(g)) ** 2 * grey[0][min(int(q[0] + math.sin(g) * q[1] * .9), grey[0].shape[0] - 1), int(x)] + abs(math.sin(g)) ** 2 * grey[1][min(int(q[2] + math.cos(g) * q[3] * .9), grey[1].shape[0] - 1), int(x)]) - .24, -.35, .2))
            row.append((bm.verts.new((a * d / 2000 - (q[2] - np.median(lines[1][0])) / 2000 * 0, b * d / 2000 + 0, x / 2000 - .5)), (x, g, q[1] if abs(math.sin(g)) else q[1])))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(m): c = [a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]]; face([v for v, _ in c], [i if n_ not in (1, 2) or j < m - 1 else (i[0], 2 * math.pi, i[2]) for n_, (_, i) in enumerate(c)])
    for r, turn in ((rows[0], -1), (rows[-1], 1)): face([v for v, _ in r][::turn], [i for _, i in r][::turn])
    n = 14 if fine else 3; m = 72 if fine else 8
    for i, j in runs:
        mid, wide = (i + j) / 2, (j - i) / 2 + 1; big_ = half[i:j].max(); core = pole * .80; rows = []
        for u in range(n + 1):
            t = math.pi * u / n; x = mid - math.cos(t) * wide; r = core + (big_ - core) * math.sin(t) ** .62 if 0 < u < n else core
            rows.append([(bm.verts.new((math.cos(g) * r / 2000, math.sin(g) * r / 2000, x / 2000 - .5)), (min(max(x, i + 5), j - 5), g, min(r, big_ * .92))) for g in np.arange(m) * 2 * math.pi / m])
        for a, b in zip(rows, rows[1:]):
            for q in range(m): c = [a[q], a[(q + 1) % m], b[(q + 1) % m], b[q]]; face([v for v, _ in c], [k_ for _, k_ in c])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return bm


def orm(nt, s):
    """Dull all over, as a picture: join_unit.py bakes from pictures."""
    i = bpy.data.images.get('dull') or bpy.data.images.new('dull', 16, 16, alpha=False)
    if not i.packed_file: i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.tile(np.array([1, .80, 0, 1], np.float32), 256)); i.update(); i.pack()
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], s.inputs['Roughness']); nt.links.new(q.outputs[2], s.inputs['Metallic'])


im = bpy.data.images.new('staff', W, W, alpha=False); a = np.ones((W, W, 4), np.float32); a[..., :3] = np.clip(sheet, 0, 1)[::-1]; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
for fine, name in ((True, 'staff-high'), (False, 'staff-light')):
    bm = build(fine); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    s = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], s.inputs['Base Color']); orm(nt, s); me.materials.append(m)
    if not fine: me.set_sharp_from_angle(angle=math.radians(62))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), use_selection=True, export_format='GLB'); print('STATS', name, sum(len(p.vertices) - 2 for p in me.polygons))
