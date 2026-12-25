"""Blue tail fan of the Eagle, built from the approved top view (T345).

blender -b -P make_light_tail.py -- <concept/character/v001/sheet.png> <out dir>

The tail is edge-on in the four sides, so Tripo cannot make it. Its outline and colours are those of the upper bird
in the sheet; the under side is the same picture, darker, as in views/body bottom. Units: wing span = 1, front +X, up +Z,
beak at x = 0, shoulders at z = 0.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import export

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
START, HALF, LEVEL, N = .232, .082, -.036, 1024                            # where the fan leaves the body, half its width, its height, picture size
bpy.ops.wm.read_factory_settings(use_empty=True)
im = bpy.data.images.load(src); a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1, :, :3]; bpy.data.images.remove(im)
a = a[:a.shape[0] // 2]; solid = a.min(2) < .93; rows, cols = np.flatnonzero(solid.sum(1) > 2), np.flatnonzero(solid.sum(0) > 2)
a = a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]; W = a.shape[1]; solid = a.min(2) < .90
end = a.shape[0] / W


def inside(x, y):
    r, c = np.round(np.asarray(y) * W).astype(int), np.round((np.asarray(x) + .5) * W).astype(int)
    return solid[np.clip(r, 0, a.shape[0] - 1), np.clip(c, 0, W - 1)] & (r < a.shape[0])


# Sides of the fan give the point it opens from; from there the edge is read at every angle.
blue = solid & (a[..., 2] > a[..., 0] * 1.35); ys = np.linspace(end - .075, end - .050, 12)
wide = [np.flatnonzero(blue[int(y * W)])[[0, -1]] / W - .5 for y in ys]
k, b = np.polyfit(ys, [(q[1] - q[0]) / 2 for q in wide], 1); tip = -b / k; full = np.arctan(k)
radii = np.linspace(.03, end - tip + .01, 900)
edge = lambda t: radii[np.flatnonzero(inside(np.sin(t) * radii, tip + np.cos(t) * radii))[-1]]
angles = np.linspace(-full * .985, full * .985, 361); reach = np.array([edge(t) for t in angles])
reach = np.array([np.median(reach[max(0, i - 2):i + 3]) for i in range(361)])
FEATHERS = 7; notches = [0]                                                # the lowest edge near each of the six gaps
for i in range(1, FEATHERS):
    at = i * 360 // FEATHERS; notches.append(at - 14 + int(np.argmin(reach[at - 14:at + 15])))
notches.append(360); print('TAIL opens at', round(tip, 3), 'half angle', round(np.degrees(full), 1), 'gaps at', np.degrees(angles[notches]).round(1))
line = [notches[i] + (notches[i + 1] - notches[i]) * f for i in range(FEATHERS) for f in (0, .2, .5, .8)] + [360]
quill = [i % 4 == 2 for i in range(len(line))]

bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); grid = {}
place = lambda x, y, under: ((x + HALF) / (2 * HALF) / 2 + (.5 if under else 0), 1 - (y - START) / (end - START + .004))
for i, q in enumerate(line):
    t, r = np.interp(q, range(361), angles), np.interp(q, range(361), reach) - .0008; first = (START - tip) / np.cos(t)
    for j, f in enumerate((0, .62, 1)):
        d = first + (r - first) * f; x, y = np.sin(t) * d, tip + np.cos(t) * d; z = LEVEL - .05 * (y - START) - .6 * x * x
        thick = (.0035, .0022, 0)[j]; ridge = .0012 if quill[i] and j < 2 else 0
        for under in (False, True):
            grid[i, j, under] = grid[i, j, False] if under and j == 2 else (bm.verts.new((-y, x, z + ridge + (-thick if under else thick))), place(x, y, False), place(x, y, True))
def face(keys, under):
    f = bm.faces.new([grid[c][0] for c in keys]); f.smooth = True
    for loop, c in zip(f.loops, keys): loop[uv].uv = grid[c][2 if under else 1]
for i in range(len(line) - 1):
    for j in range(2):
        for under in (False, True):
            ring = [(i, j, under), (i, j + 1, under), (i + 1, j + 1, under), (i + 1, j, under)]; face(ring if under else ring[::-1], under)
bm.normal_update(); up = [f for f in bm.faces if f.normal.z > 0]; print('faces up', len(up), 'of', len(bm.faces))
me = bpy.data.meshes.new('tail_light'); bm.to_mesh(me); bm.free(); low = bpy.data.objects.new('tail_light', me); bpy.context.scene.collection.objects.link(low)

# Picture: upper side at the left, under side at the right; colours run on past the outline.
u, v = np.meshgrid((np.arange(N // 2) + .5) / (N // 2) * 2 * HALF - HALF, START + (1 - (np.arange(N) + .5) / N) * (end - START + .004))
c, r = (u + .5) * W, v * W; known = solid.copy(); full_pic = a.copy()
deep = np.arange(a.shape[0])[:, None] / W < end - .040; known &= ~deep | (blue & np.roll(blue, 3, 1) & np.roll(blue, -3, 1))       # nearer the body only blue: the white wing tips lie beside it
for _ in range(60):
    total, weight = np.zeros_like(full_pic), np.zeros(known.shape, np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): m = np.roll(known, (dy, dx), (0, 1)); total += np.roll(full_pic, (dy, dx), (0, 1)) * m[..., None]; weight += m
    new = ~known & (weight > 0); full_pic[new] = total[new] / weight[new][:, None]; known |= new
c0, r0 = np.clip(c.astype(int), 0, W - 2), np.clip(r.astype(int), 0, a.shape[0] - 2); fc, fr = np.clip(c - c0, 0, 1)[..., None], np.clip(r - r0, 0, 1)[..., None]
half = (full_pic[r0, c0] * (1 - fc) + full_pic[r0, c0 + 1] * fc) * (1 - fr) + (full_pic[r0 + 1, c0] * (1 - fc) + full_pic[r0 + 1, c0 + 1] * fc) * fr
def picture(name, rgb, srgb):
    im = bpy.data.images.new('tail_light_' + name, N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    q = np.ones((N, N, 4), np.float32); q[..., :3] = rgb; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); return im
mat = bpy.data.materials.new('tail_light'); mat.use_nodes = True; me.materials.append(mat); nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def node(kind, image=None):
    n = nt.nodes.new(kind)
    if image: n.image = image
    return n
col, orm, nor = (node('ShaderNodeTexImage', picture(*q)) for q in (('color', np.hstack([half, half * .8]), True), ('orm', (1, .7, 0), False), ('normal', (.5, .5, 1), False)))
sep, nm = node('ShaderNodeSeparateColor'), node('ShaderNodeNormalMap')
for x, y in ((col.outputs[0], bsdf.inputs['Base Color']), (orm.outputs[0], sep.inputs[0]), (sep.outputs[1], bsdf.inputs['Roughness']), (sep.outputs[2], bsdf.inputs['Metallic']), (nor.outputs[0], nm.inputs['Color']), (nm.outputs[0], bsdf.inputs['Normal'])): nt.links.new(x, y)
spare = bpy.data.objects.new('spare', bpy.data.meshes.new('spare')); bpy.context.view_layer.objects.active = low
export(low, spare, out, 'tail-light')
