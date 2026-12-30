"""Poles, lashings, cords and banner of the Titan, built on views/standard and painted from it (T676).

    blender -b --factory-startup --python-exit-code 1 -P make_standard.py -- <views/standard/vNNN> <skull.glb|-> <out .glb>

Places are pixels of front.png (2048 wide); the thickness of the poles is measured in it, so every lashing is there. Two pictures, front and back, side by side,
are the paint. The skull is one Tripo model, set on both poles, the left one mirrored. Frame: front +X, up +Z, one unit is 1950 pixels, origin at the crossing of the poles.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFilter
VIEWS, SKULL, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
S, CX, CY = 1950., 1023., 1440.
front, back = (Image.open(os.path.join(VIEWS, n)).convert('RGB') for n in ('front.png', 'back.png')); F = np.asarray(front).astype(int)
def at(x, y, depth=0): return Vector((depth / S, (x - CX) / S, (CY - y) / S))
bpy.ops.wm.read_factory_settings(use_empty=True)

# --- the paint: holes and white background get the colour of what is near, so no white line shows at an edge
def spread(im):
    a = np.asarray(im).astype(np.float32); gy, gx = np.mgrid[:2048, :2048]; near = np.hypot(gx - 1022, gy - 660) < 238                 # the painted sun is never pure white, a hole is
    pure = np.asarray(Image.fromarray(((a.min(-1) > 249) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0; sun = near & ~pure
    cloth = np.zeros(sun.shape, bool); cloth[400:1100, 790:1250] = True; cloth &= np.asarray(Image.fromarray((((a[..., 2] > a[..., 0] + 14) & (a[..., 2] > a[..., 1] + 8)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))) > 110; hole = np.asarray(Image.fromarray((((a.min(-1) > 110) & cloth & ~sun) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    m = np.asarray(Image.fromarray(((a.min(-1) < 215) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7))) > 128; m = (m | sun) & ~(hole & ~sun); n = 2048; col, w, todo, out, k = a * m[..., None], m.astype(np.float32), ~m, a.copy(), 1
    while todo.any() and k < n:
        k *= 2; col = col.reshape(n // k, 2, n // k, 2, 3).sum((1, 3)); w = w.reshape(n // k, 2, n // k, 2).sum((1, 3)); up = np.repeat(np.repeat(w, k, 0), k, 1); here = todo & (up > 0); big = np.repeat(np.repeat(col / np.maximum(w, 1e-6)[..., None], k, 0), k, 1); out[here] = big[here]; todo &= ~here
    inside = np.asarray(im.filter(ImageFilter.GaussianBlur(12))).min(-1) < 170; out[hole & ~sun & inside] *= .45                          # holes in the cloth stay as dark worn spots
    return Image.fromarray(out.astype(np.uint8))
sheet = Image.new('RGB', (4096, 2048)); sheet.paste(spread(front), (0, 0)); sheet.paste(spread(back), (2048, 0)); png = OUT[:-4] + '-paint.png'; sheet.save(png)
mat = bpy.data.materials.new('standard'); mat.use_nodes = True; nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(png); t.image.pack(); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .78


def build(name, points, faces, uv):
    me = bpy.data.meshes.new(name); me.from_pydata(points, [], faces); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); layer = me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        p.use_smooth = True
        for l, q in zip(p.loop_indices, uv(p)): layer[l].uv = q
    return o
def paint(x, y, behind): return ((2039 - x) / 4096 + .5 if behind else x / 4096, 1 - y / 2048)


# --- a tube along a line of (x, y, depth, radius); paint goes round it: the front picture on the front half, a little drawn in so that no edge is met
def tube(name, line, n=40):
    line = np.array(line, float); P = []; Q = []; F_ = []; way = np.gradient(line[:, :2], axis=0); way /= np.linalg.norm(way, axis=1)[:, None]
    for (x, y, d, r), (dx, dy) in zip(line, way):
        for i in range(n): a = 2 * np.pi * i / n; s = np.sin(a); P.append(at(x - dy * s * r, y + dx * s * r, d + np.cos(a) * r)); Q.append((x, y, -dy * r, dx * r))
    m = len(line)
    for j in range(m - 1):
        for i in range(n): F_.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    F_ += [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
    def uv(p):
        k = [v % n for v in p.vertices]; mid = np.angle(np.mean([np.exp(2j * np.pi * q / n) for q in k])) if len(k) == 4 else 0; behind = abs(mid) > np.pi / 2; res = []
        for v, q in zip(p.vertices, k):
            a = 2 * np.pi * q / n; a = (a + np.pi) % (2 * np.pi) - np.pi; e = (a if not behind else np.sign(a if a else mid) * np.pi - a if abs(a) > 1e-6 else 0) / (np.pi / 2); e = np.clip(e, -1, 1) * .86; x, y, sx, sy = Q[v]; res.append(paint(x + sx * e, y + sy * e if y > 500 or n < 40 else 500 + (500 - y) * .5, behind) if y > 500 or n < 40 else paint(x + sx * e + np.sign(1023 - x) * .3005 * (500 - y) * 1.5, 500 + (500 - y) * .5, behind))
        return res
    o = build(name, P, F_, uv); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


solid = F.min(-1) < 235; parts = []
for k in (-1, 1):
    line = []
    for y in range(300, 1452, 5):
        c = 1023 + k * (336 - .3005 * (y - 480)); r = 36.
        if 700 < y < 1390 or 470 < y < 490:                                                                    # both edges are free there
            row = solid[y]; i = j = int(c)
            while row[i]: i -= 1
            while row[j]: j += 1
            if 30 < (j - i) / 2 < 48: r = min((j - i) / 2, 41)
        else: r = 36 + 5 * (np.cos((y - 540) / 90 * 2 * np.pi) > .55)
        line.append((c, y, k * -10 * np.clip((y - 1100) / 300, 0, 1), r))
    line += [(1023 + k * 52, 1475, -k * 10, 42), (1023 + k * 38, 1500, -k * 12, 40), (1023 + k * 33, 1560, -k * 12, 37), (1023 + k * 31, 1620, -k * 10, 33), (1023 + k * 31, 1735, -k * 8, 31), (1023 + k * 33, 1750, -k * 8, 32), (1023 + k * 35, 1800, -k * 8, 28), (1023 + k * 38, 1860, -k * 8, 22), (1023 + k * 40, 1915, -k * 8, 11), (1023 + k * 41, 1938, -k * 8, 3)]
    line = np.array(line); line[1:-12, 3] = (line[:-13, 3] + line[1:-12, 3] + line[2:-11, 3]) / 3; parts.append(tube(f'pole{k}', line))
    s = [(1023 + k * 372, 296, 0, 12), (1023 + k * 302, 318, 0, 12), (1023 + k * 285, 330, 0, 13), (1023 + k * 262, 348, 0, 13), (1023 + k * 245, 362, 0, 21), (1023 + k * 232, 374, 0, 20)]; parts.append(tube(f'cord{k}', s, 16))
# the lashing where they cross: a belt round both, thick bands on it
for y0, y1, w, d in ((1412, 1445, 92, 48), (1440, 1478, 90, 50), (1476, 1510, 80, 50), (1508, 1556, 74, 46)):
    n = 48; P, Q, F_ = [], [], []; ys = np.linspace(y0, y1, 7)
    for y, g in zip(ys, np.sin(np.linspace(.25, np.pi - .25, 7)) ** .5):
        for i in range(n): a = 2 * np.pi * i / n; P.append(at(1023 + np.sin(a) * w * (.93 + .07 * g), y + 9 * np.sin(a), np.cos(a) * d * (.85 + .15 * g))); Q.append((1023, y, w))
    for j in range(6):
        for i in range(n): F_.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    def uv(p):
        k = [v % n for v in p.vertices]; mid = np.angle(np.mean([np.exp(2j * np.pi * q / n) for q in k])); return [paint(1023 + np.sin(2 * np.pi * (v % n) / n) * w * .9, Q[v][1], abs(mid) > np.pi / 2) for v in p.vertices]
    o = build('belt', P, F_, uv); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); parts.append(o)

# --- the cloth: outline of the picture, small holes closed (the game has no holes in a cloth; they stay as dark spots)
blue = (F[..., 2] > F[..., 0] + 14) & (F[..., 2] > F[..., 1] + 8); yy, xx = np.mgrid[:2048, :2048]; blue |= (np.hypot(xx - 1026, yy - 660) < 150)
blue &= (xx > 765) & (xx < 1282) & (yy > 355) & (yy < 1156); im = Image.fromarray((blue * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)); im = im.filter(ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 127 else 0); ImageDraw.floodfill(im, (0, 0), 128); full = np.asarray(im) != 128
deep = np.asarray(Image.fromarray((full * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))).astype(float); deep = np.clip((deep - 150) / 95, 0, 1)                 # 0 at the edge of the cloth
C = 4; keep = full[C // 2::C, C // 2::C]; soft = np.asarray(front.convert('L').filter(ImageFilter.GaussianBlur(9))).astype(float); wide = np.asarray(front.convert('L').filter(ImageFilter.GaussianBlur(40))).astype(float)
def bulge(x, y):  # it hangs from its two upper corners: fullest under the middle of the cord, and the pictures give the folds
    u = (x - 1023) / 255; v = np.clip((y - 370) / 780, 0, 1); f = 26 * np.sin(np.pi * v ** .8) * max(0, 1 - u * u) + 7 * np.sin(u * 7 + v * 3) * v; j, i = min(int(y), 2047), min(int(x), 2047); sun = np.hypot(x - 1026, y - 660); return f + (0 if sun < 175 else np.clip(soft[j, i] - wide[j, i], -14, 14) * .7 * min((sun - 175) / 60, 1) * deep[j, i])
ids, P, F_ = {}, [], []
def vert(j, i, behind):
    if (j, i, behind) not in ids: ids[j, i, behind] = len(P); P.append(at(i * C, j * C, bulge(i * C, j * C) + (-5 if behind else 3)))
    return ids[j, i, behind]
cells = np.argwhere(keep)
for j, i in cells: F_.append((vert(j, i, 0), vert(j + 1, i, 0), vert(j + 1, i + 1, 0), vert(j, i + 1, 0))); F_.append((vert(j, i, 1), vert(j, i + 1, 1), vert(j + 1, i + 1, 1), vert(j + 1, i, 1)))
have = {tuple(c) for c in cells}
for j, i in cells:
    for dj, di, a, b_ in ((-1, 0, (j, i), (j, i + 1)), (1, 0, (j + 1, i + 1), (j + 1, i)), (0, -1, (j + 1, i), (j, i)), (0, 1, (j, i + 1), (j + 1, i + 1))):
        if (j + dj, i + di) not in have: F_.append((vert(*a, 0), vert(*b_, 0), vert(*b_, 1), vert(*a, 1)))
px = {v: (k[1] * C, k[0] * C, k[2]) for k, v in ids.items()}
o = build('banner', P, F_, lambda p: [paint(px[v][0], px[v][1], all(px[q][2] for q in p.vertices)) for v in p.vertices]); parts.append(o)
edge = {v for f in F_[2 * len(cells):] for v in f}; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
for _ in range(6): bmesh.ops.smooth_vert(bm, verts=[bm.verts[i] for i in edge], factor=.5, use_axis_x=False, use_axis_y=True, use_axis_z=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

if SKULL != '-':
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=SKULL); m = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); w = m.matrix_world.copy(); m.parent = None; m.data.transform(w); m.matrix_world = Matrix()
    bare = m.data.copy()
    for k in (1, -1):                                                                                          # skull.glb is made by set_skull.py: chin at height 0, the pole at the origin, face +X, upright, 1 = its height without horns
        q = m if k == 1 else m.copy()
        if k == -1: q.data = bare; bpy.context.scene.collection.objects.link(q)
        q.data.transform(Matrix.Translation(at(1023 + k * 352, 480, 0)) @ (Matrix.Scale(-1, 4, (0, 1, 0)) if k == -1 else Matrix()) @ Matrix.Scale(275 / S, 4)); q.name = f'skull{k}'
        if k == -1: q.data.flip_normals()
        parts.append(q)
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True); os.remove(png); print('STANDARD', sum(len(p.vertices) - 2 for o in parts for p in o.data.polygons), 'triangles')
