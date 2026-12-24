"""Correct the colours of the light body of the Dwarf Runner (T166).

blender -b -P fix_body.py -- <body-light.blend from prepare_body.py> <out dir>
1. Blue paint that spilled on the neck becomes skin again.
2. The shirt gets the blue of the approved concept, back and front alike.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, _fill, export

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
SHIRT = np.array([0x3f, 0x4b, 0x72]) / 255          # middle blue of concept/character v002 and views/body v001
bpy.ops.wm.open_mainfile(filepath=src)
low = next(o for o in bpy.data.objects if o.type == 'MESH')
bsdf = next(n for n in low.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
img = bsdf.inputs['Base Color'].links[0].from_node.image
a = _pixels(img); n = a.shape[0]
bm = bmesh.new(); bm.from_mesh(low.data); uv = bm.loops.layers.uv.active


def blueness(f):
    c = sum((l[uv].uv for l in f.loops), Vector((0, 0))) / len(f.loops); hits = []
    for l in f.loops:
        for k in (.25, .6):
            u = c.lerp(l[uv].uv, k); p = a[int(u.y * n) % n, int(u.x * n) % n]; hits.append(p[2] > p[0] * 1.1)
    return np.mean(hits)


# Neck and chest: spread from the nape, stopping where the collar or the beard folds sharply.
mid = {f: f.calc_center_median() for f in bm.faces}
near = {f for f, c in mid.items() if c.z > .60 and abs(c.y) < .2}
stack = [f for f in near if mid[f].x < 0 and .70 < mid[f].z < .735 and abs(mid[f].y) < .03 and blueness(f) == 0]
assert stack, 'nape not found'
seen = set(stack)
while stack:
    for e in stack.pop().edges:
        if len(e.link_faces) == 2 and -35 <= math.degrees(e.calc_face_angle_signed()) <= 70:
            for g in e.link_faces:
                if g in near and g not in seen: seen.add(g); stack.append(g)
skin = {f for f in seen if blueness(f) <= .3}
for _ in range(3):                                   # painted faces held between skin faces
    skin |= {f for f in seen - skin if mid[f].z > .70 and sum(any(g in skin for g in e.link_faces) for e in f.edges) >= len(f.edges) / 2}
print('skin faces', len(skin))
assert 40 < len(skin) < 110, 'the neck was not told apart from the shirt'

where = np.zeros((n, n), bool); side = np.zeros((n, n), np.float32)
for f in bm.faces:
    q = [np.array(l[uv].uv) * n for l in f.loops]; x = [l.vert.co.x for l in f.loops]
    for i in range(1, len(q) - 1):
        t = np.array([q[0], q[i], q[i + 1]]); x0, y0 = np.floor(t.min(0)).astype(int) - 1; x1, y1 = np.ceil(t.max(0)).astype(int) + 2
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, n), min(y1, n); m = np.vstack([t.T, [1, 1, 1]])
        if x1 <= x0 or y1 <= y0 or abs(np.linalg.det(m)) < 1e-6: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w = np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])); ok = (w > -.03).all(0)
        side[y0:y1, x0:x1][ok] = np.einsum('ikl,i->kl', w, [x[0], x[i], x[i + 1]])[ok]
        if f in skin: where[y0:y1, x0:x1][ok] = True
bm.free()


def grow(m, k):
    for _ in range(k): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


stain = grow(where & (a[..., 0] - a[..., 2] < .13), 5) & where; clean = where & ~stain
tmp = bpy.data.images.new('tmp', n, n); b = a.copy(); b[~clean] = 0; tmp.pixels.foreach_set(b.ravel()); _fill(tmp, clean)
fill = _pixels(tmp)[..., :3]; bpy.data.images.remove(tmp)
for _ in range(24): fill = (fill + np.roll(fill, 3, 0) + np.roll(fill, -3, 0) + np.roll(fill, 3, 1) + np.roll(fill, -3, 1)) / 5
a[stain, :3] = fill[stain]
print('stain texels', int(stain.sum()), 'of', int(where.sum()))

r, g, bl = a[..., 0], a[..., 1], a[..., 2]
blue = np.clip((bl - np.maximum(r * 1.15, g * 1.05)) / .06, 0, 1) * ~where
sure = blue > .9; back = np.clip(.5 - side / .06, 0, 1)
gain = [SHIRT / np.median(a[sure & k, :3], axis=0) for k in (back < .1, back > .9)]
print('gain front', gain[0].round(2), 'back', gain[1].round(2))
g_ = gain[0] * (1 - back[..., None]) + gain[1] * back[..., None]
a[..., :3] = np.clip(a[..., :3] * (1 + (g_ - 1) * blue[..., None]), 0, 1)
img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
none = bpy.data.objects.new('none', None); bpy.context.scene.collection.objects.link(none)
export(low, none, out, 'body-light')
