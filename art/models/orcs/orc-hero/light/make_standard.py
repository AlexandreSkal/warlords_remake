"""The standard of the Orc Hero as a solid on its approved views: pole, bar, bindings, ragged banner of two sides and the horned skull (T702).

    blender -b --factory-startup --python-exit-code 1 -P make_standard.py -- <views/standard> <out dir>

Places are pixels of the drawings (2048): x from the axis of the pole, rows from the top; depth from left.png. +Z up, +X where the banner looks, foot at z 0, 2.20 m.
The colours are the drawings themselves, laid on from the front, the back and the side. Writes standard-high.glb and standard-light.glb (same shape, fewer edges).
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
views, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
TALL, AX, FOOT, TOP = 2.20, 1003, 1942, 104; K = TALL / (FOOT - TOP); S = 2048


def picture(name):
    """The drawing with its colour carried out over the white; rows from the top."""
    im = bpy.data.images.load(os.path.abspath(os.path.join(views, name + '.png'))); a = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(S, S, 4)[::-1, :, :3].copy(); white = a.min(2) > .90; seen = white & False; edge = white.copy(); edge[1:-1, 1:-1] = False
    while True:                                                                                               # only the white round the drawing, not the sun
        n = edge.copy(); n[1:] |= edge[:-1]; n[:-1] |= edge[1:]; n[:, 1:] |= edge[:, :-1]; n[:, :-1] |= edge[:, 1:]; n &= white
        if (n == edge).all(): break
        edge = n
    rows_ = np.arange(S)[:, None]; gone = edge | (white | (a.min(2) > .72)) & ((rows_ > 800) | (rows_ < 292) & (rows_ > 225))      # the holes of the cloth are closed, the skull and the sun keep their white
    for _ in range(3): gone[1:-1, 1:-1] |= gone[:-2, 1:-1] | gone[2:, 1:-1] | gone[1:-1, :-2] | gone[1:-1, 2:]
    for _ in range(60):
        k = (~gone).astype(np.float32); s = np.zeros_like(a); w = np.zeros((S, S), np.float32)
        for ax in (0, 1):
            for d in (1, -1): s += np.roll(a * k[..., None], d, ax); w += np.roll(k, d, ax)
        new = gone & (w > 0); a[new] = s[new] / w[new][:, None]; gone &= ~new
    return a


F, B, L = picture('front'), picture('back'), picture('left')
# one picture: front (640..1400), back (640..1400), side (940..1100)
sheet = np.concatenate([F[:, 640:1400], B[:, 640:1400], L[:, 940:1100], np.repeat(L[:, 1010:1011], S - 1680, 1)], 1); g = sheet.mean(2); nx, ny = -np.gradient(g, axis=1) * 1.6, np.gradient(g, axis=0) * 1.6; nm = np.stack([nx, ny, np.ones_like(g)], 2); nm /= np.linalg.norm(nm, axis=2, keepdims=True); bone = np.clip((g - .35) / .3, 0, 1)
mat = bpy.data.materials.new('standard'); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nodes = {}
for name, px in (('color', sheet), ('normal', nm * .5 + .5), ('orm', np.stack([np.ones_like(g), .86 - .14 * bone, np.zeros_like(g)], 2))):
    im = bpy.data.images.new('standard_' + name, S, S); im.colorspace_settings.name = 'sRGB' if name == 'color' else 'Non-Color'; q = np.ones((S, S, 4), np.float32); q[..., :3] = px[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); nodes[name] = nt.nodes.new('ShaderNodeTexImage'); nodes[name].image = im
sep, nn = nt.nodes.new('ShaderNodeSeparateColor'), nt.nodes.new('ShaderNodeNormalMap'); ln = nt.links.new
ln(nodes['color'].outputs[0], bs.inputs['Base Color']); ln(nodes['orm'].outputs[0], sep.inputs[0]); ln(sep.outputs[1], bs.inputs['Roughness']); ln(sep.outputs[2], bs.inputs['Metallic']); ln(nodes['normal'].outputs[0], nn.inputs['Color']); ln(nn.outputs[0], bs.inputs['Normal'])
HEM = [(757, 940), (785, 1002), (845, 892), (905, 811), (935, 885), (965, 925), (1040, 909), (1085, 815), (1130, 894), (1175, 960), (1250, 1064), (1268, 995), (1283, 965)]                          # the torn lower edge
#        row  half width, front, back
SKULL = [(111, 9, 14, -10), (121, 34, 37, -27), (143, 45, 48, -36), (172, 47, 54, -36), (194, 42, 58, -31), (214, 30, 58, -12), (240, 22, 54, 4), (266, 22, 50, 6), (288, 15, 45, 12)]
HORN = [(44, 151, -6, 21), (78, 163, -34, 19), (108, 148, -50, 14), (127, 124, -36, 8), (132, 105, -14, 1.5)]                                                                                      # from the middle of the skull, row, depth, radius


def build(name, fine):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); at = lambda d, x, row: bm.verts.new((d * K, (x - AX) * K, (FOOT - row) * K)); parts = []; mid = 1015
    def loft(rows, tag, ends=True):
        fs = []
        for a, b in zip(rows, rows[1:]): n = len(a); fs += [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        if ends: fs += [bm.faces.new(rows[0]), bm.faces.new(rows[-1])]
        bmesh.ops.recalc_face_normals(bm, faces=fs); parts.append((tag, fs))
    n = 16 if fine else 6; turn = [2 * math.pi * (i + .5) / n for i in range(n)]; out_ = 1 / math.cos(math.pi / n) ** .5
    loft([[at(26 * out_ * math.cos(t), AX + 26 * out_ * math.sin(t), row) for t in turn] for row in ((1941, 1100, 262) if not fine else np.linspace(1941, 262, 24))], 'pole')
    tube = lambda xs, r: loft([[at(q * out_ * math.cos(t), x, 248 + q * out_ * math.sin(t)) for t in turn] for x, q in zip(xs, r)], 'bar')
    tube((691, 1355), (24, 24))
    for x0, x1, r in ((752, 790, 34), (1246, 1290, 34), (941, 984, 34), (1046, 1084, 34)): tube(*(((x0, x0 + 6, x1 - 6, x1), (r - 5, r, r, r - 5)) if fine else ((x0, x1), (r - 1, r - 1))))
    # skull: level slices; the brow stands out, the eyes are in the drawing
    m = 20 if fine else 8; rows = SKULL if not fine else [tuple(np.interp(i, np.arange(len(SKULL)), c) for c in zip(*SKULL)) for i in np.linspace(0, len(SKULL) - 1, 33)]
    loft([[at((f + b) / 2 + (f - b) / 2 * math.cos(t), mid + w * (abs(math.sin(t)) ** .85) * (1 if math.sin(t) > 0 else -1), r) for t in (2 * math.pi * (i + .5) / m for i in range(m))] for r, w, f, b in rows], 'skull')
    for s in (1, -1):
        H = HORN if not fine else [tuple(np.interp(i, np.arange(5), c) for c in zip(*HORN)) for i in np.linspace(0, 4, 17)]; P = [Vector((d, s * x, -r)) for x, r, d, _ in H]; c = 14 if fine else 5; rings = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(Vector((1, 0, 0))).normalized(); w = d.cross(u); rings.append([at(q.x, mid + q.y, -q.z) for q in (p + (u * math.cos(t) + w * math.sin(t)) * H[i][3] for t in (2 * math.pi * j / c for j in range(c)))])
        loft(rings, 'horn')
    # banner: two sides that meet at the edges, before and behind the pole
    X = [h[0] for h in HEM] if not fine else np.linspace(757, 1283, 53); low = np.interp(X, *zip(*HEM)); levels = (0, .42, 1) if not fine else np.linspace(0, 1, 9); tail = (1.,) if not fine else (.33, .66, 1.)
    grid = {}
    for side in (1, -1):
        for j, x in enumerate(X):
            edge = min(1, min(x - 757, 1283 - x) / 60); fold = 5 * math.sin((x - 757) / 23.) + 3 * math.sin((x - 757) / 9.7 + 1)
            sag = 256 + 6 * math.sin(math.pi * (x - 757) / 526)
            for i, r in enumerate([sag + (805 - sag) * q for q in levels] + [805 + (low[j] - 805) * q for q in tail]):
                last = i == len(levels) + len(tail) - 1; key = (0 if last or j in (0, len(X) - 1) else side, i, j)
                if key not in grid: grid[key] = at(key[0] * (6 + 25 * edge * (1 - .35 * max(0, (r - 805) / 260))) + fold * min(1, (r - 260) / 200) * .9, x, r)
    n_ = len(levels) + len(tail); get = lambda s, i, j: grid.get((s, i, j)) or grid[(0, i, j)]
    for side in (1, -1):
        fs = [bm.faces.new([get(side, i, j), get(side, i + 1, j), get(side, i + 1, j + 1), get(side, i, j + 1)][::side]) for i in range(n_ - 1) for j in range(len(X) - 1)]; parts.append(('cloth', fs))
    bm.normal_update()
    for tag, fs in parts:
        for f in fs:
            f.smooth = True; no = f.normal; k = 'side' if abs(no.y) > .80 and tag in ('skull', 'pole') else 'front' if no.x >= 0 else 'back'
            for l in f.loops:
                c = l.vert.co; x, row, d = c.y / K, FOOT - c.z / K, c.x / K
                if k == 'side': u = 1520 + min(max(1017 - d - 940, 2), 158)
                elif k == 'front': u = AX + x - 640
                else: u = 760 + (1033 - x) - 640                                                              # seen from behind; the pole is at 1033 there
                if tag == 'pole' and k != 'side': u = (u if k == 'front' else u); row = row if row > 1110 else 1110 + (1110 - row) % 700                                   # under the banner: the bare wood goes on
                if tag == 'bar' and abs(no.y) > .9: x_ = 1031 - d; u = 1520 + min(max(x_ - 940, 2), 158); row = 248 + (row - 248) * .8
                l[uv].uv = (u / S, 1 - row / S)
    me = bpy.data.meshes.new(name); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)); bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', use_selection=True, export_apply=True)
    print('STATS', name, sum(len(p.vertices) - 2 for p in me.polygons), [round(v, 3) for v in o.dimensions])


build('standard-high', True); build('standard-light', False)
