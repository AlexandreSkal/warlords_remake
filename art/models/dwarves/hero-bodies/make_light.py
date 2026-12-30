"""Light body or weapon of a hero body, reduced from the high detail model (T599).

    blender -b --factory-startup -P make_light.py -- <high.glb> <out dir> <body|weapon> <triangles> [smooth up to] [lower edge of a fur collar] [blue=RRGGBB] [from=.06] [unwrap=60] [size=2048] [more=y,z,radius,gain ...] [near=.8] [face=.15] [hands=1.2 or .38:1.2]

The way of the Dwarf Hero (T579) without what was only his: the high model is closed with voxels, the relief of clothes is
smoothed (it comes back in the normal picture), and it is reduced with more triangles left on head and hands. After the bake
the cloth of the team gets the blue of the race. `more` keeps more triangles in a ball on the front of both sides, y off the middle,
one ball when y is 0, as often as needed (eyes and nose of the Orc, T668). A weapon is reduced as it is and keeps its place, head at -Y.
Axes: front +X, up +Z. Writes <piece>-light.glb and .blend, prints STATS.
"""
import os
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]
near = next(([float(v) for v in a[5:].split(':')] for a in args if a.startswith('near=')), None)  # above this share of the height the paint is also baked from close by, or the edge of an ear lands on the cap beside it (Goblin, T669)
args = [a for a in args if not a.startswith('near=')]
blue_of = next((a[5:] for a in args if a.startswith('blue=')), None)  # the cloth of the approved concept
start = float(next((a[5:] for a in args if a.startswith('from=')), .06))  # share of the height from which the clothes are smoothed: above a wide robe, whose thin cloth would sink behind the legs and take their colour
seam = float(next((a[7:] for a in args if a.startswith('unwrap=')), 60))  # lower where two parts share texels, as thin reins did with the chest of a horse (T635)
face = next((float(a[5:]) for a in args if a.startswith('face=')), None)  # a hunched body: the head is not at the top but in front, farther than this (T673)
src, out, piece, target, *top = [a for a in args if not a.startswith(('blue=', 'from=', 'unwrap=', 'size=', 'more=', 'face=', 'hands='))]
fur = [float(v) for v in top[1].split(':')] if len(top) > 1 else None  # from:to of the height, off the middle: there the light surface lies under the tips of the fur
top = float(top[0]) if top else .79  # share of the height up to which the clothes are smoothed; below fur, which would sink into the cloth
target, body = int(target), piece == 'body'
HEAD = 1.6  # how much larger each part counts when reducing
WRIST, HANDS = (float(v) for v in ('.38:' + next((a[6:] for a in args if a.startswith('hands=')), '1.2')).split(':')[-2:])  # where the hands begin, for arms longer than usual (T673)
TEAM = np.array([0x2F, 0x5F, 0xA8]) / 255 * .8
if blue_of: TEAM = np.array(list(bytes.fromhex(blue_of))) / 255
os.makedirs(out, exist_ok=True)
high = load_high(src)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.shade_smooth()
low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = piece + '_light'; bpy.context.scene.collection.objects.link(low)
low.data.materials.clear()
while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
low.data.remesh_voxel_size = .0032; low.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh()


def biggest(bm):
    """Drop everything but the largest connected piece: hidden inner shells and loose tufts."""
    left, best = set(bm.verts), []
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().link_edges:
                for v in e.verts:
                    if v in left: left.remove(v); todo.append(v); part.append(v)
        if len(part) > len(best): best = part
    keep = set(best); print('dropped', len(bm.verts) - len(best), 'of', len(bm.verts))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')


bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm)
z = [v.co.z for v in bm.verts]; bottom, H = min(z), max(z) - min(z); rel = lambda v: (v.co.z - bottom) / H
if body:
    cloth = [v for v in bm.verts if start < rel(v) < top and abs(v.co.y) < .37]
    for _ in range(5): bmesh.ops.smooth_vert(bm, verts=cloth, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(low.data); bm.free()


class Stretch:
    """Smoothly enlarge part of the body along one axis and across it, and undo it: larger parts keep more triangles."""
    def __init__(self, axis, steps, centre):
        self.axis, self.centre = axis, np.array(centre); self.at = np.linspace(-1, 1, 4001)
        self.k = np.interp(self.at, *zip(*steps)); way = np.cumsum(self.k) * (self.at[1] - self.at[0]); self.to = way - np.interp(0, self.at, way)

    def go(self, p, back=False):
        t = p[:, self.axis]; old = np.interp(t, self.to, self.at) if back else t; k = np.interp(old, self.at, self.k)
        q = self.centre + (p - self.centre) * (1 / k if back else k)[:, None]; q[:, self.axis] = old if back else np.interp(t, self.at, self.to); return q


class Ball:
    """Swell what lies in a ball, and undo it: tusks and the like keep more triangles."""
    def __init__(self, centre, radius, gain):
        t = np.linspace(0, 1, 2001); self.c, self.r = np.array(centre), t * radius; self.to = self.r * (1 + (gain - 1) * (1 - t * t * (3 - 2 * t))); assert (np.diff(self.to) > 0).all(), 'gain too large'

    def go(self, p, back=False):
        d = p - self.c; r = np.linalg.norm(d, axis=1); a, b = (self.to, self.r) if back else (self.r, self.to); near = (r < self.r[-1]) & (r > 1e-9); k = np.ones(len(p)); k[near] = np.interp(r[near], a, b) / r[near]; return self.c + d * k[:, None]


def move(f):
    p = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get('co', p)
    low.data.vertices.foreach_set('co', f(p.reshape(-1, 3)).ravel()); low.data.update()


warps = []
if body:
    Z = lambda r: bottom + r * H
    p = np.array([v.co for v in low.data.vertices]); head, hand = p[p[:, 2] > Z(.86)].mean(0), p[abs(p[:, 1]) > WRIST + .02]
    warps = [*([Stretch(1, [(-WRIST - .02, HANDS), (-WRIST + .02, 1), (WRIST - .02, 1), (WRIST + .02, HANDS)], (hand.mean(0)[0], 0, hand.mean(0)[2]))] if len(hand) else []),  # a horse has none (T607)
             Stretch(2, [(Z(.77), 1), (Z(.85), HEAD)], (head[0], 0, 0))]
    if face: tip = p[(p[:, 0] > face) & (p[:, 2] > Z(.5))].mean(0); warps[-1] = Stretch(0, [(face - .04, 1), (face + .02, HEAD)], (0, 0, tip[2]))
for a in args:
    if a.startswith('more='):
        y, z, radius, gain = map(float, a[5:].split(',')); v = np.array([v.co for v in low.data.vertices])
        for o in (1, -1) if y else (1,): k = np.hypot(v[:, 1] - o * y, v[:, 2] - z) < radius / 3; warps.insert(0, Ball((v[k, 0].max() - radius / 4, o * y, z), radius, gain))
for q in warps: move(q.go)
m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
for q in warps[::-1]: move(lambda v, q=q: q.go(v, True))
c = np.array([q.center for q in low.data.polygons]); r = (c[:, 2] - bottom) / H
if body: print('triangles: head', int((r > .82).sum()), 'hands', int((abs(c[:, 1]) > WRIST + .005).sum()), 'legs', int((r < .25).sum()), 'all', len(c))
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.35, angle_shape_threshold=.6)
print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges))
bm.to_mesh(low.data); bm.free()
if low.data.validate(verbose=False): print('repaired: faces that lay on each other')
size = int(next((a[5:] for a in args if a.startswith('size=')), 2048 if body else 1024))  # a machine reduced as a weapon still fills most of its unit's picture (T655)
unwrap(low, seam, .003 if body else .006)
PICTURES = '_color', '_normal', '_orm'
picture = lambda k: next(i for i in bpy.data.images if i.name.endswith(k))
far = {}
if fur:  # rays from farther out, or they start below the fur and paint the cloth on it; elsewhere they would blur eyes and mouth
    bake_from_high(high, low, out, size, .030, .051, angle=66); far = {k: _pixels(picture(k)) for k in PICTURES}
    for i in [i for i in bpy.data.images if i.name.startswith(low.name)]: bpy.data.images.remove(i)
bake_from_high(high, low, out, size, .014, .035, angle=66)
if fur:
    here = np.zeros((size, size), bool); uv = low.data.uv_layers.active.data; low.data.calc_loop_triangles(); count = 0
    for t in low.data.loop_triangles:
        c = np.mean([low.data.vertices[i].co for i in t.vertices], 0)
        if not (fur[0] < (c[2] - bottom) / H < fur[1] and abs(c[1]) > .105): continue
        q = np.array([uv[i].uv for i in t.loops]) * size; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 3, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, size); count += 1
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); inside = np.ones(gx.shape, bool); e = np.roll(q, -1, 0) - q; turn = np.sign(e[0, 0] * e[1, 1] - e[0, 1] * e[1, 0])
        for k in range(3): inside &= turn * (e[k, 0] * (gy - q[k, 1]) - e[k, 1] * (gx - q[k, 0])) > -2 * np.hypot(*e[k])  # two texels of margin
        here[y0:y1, x0:x1] |= inside
    for k in PICTURES: i = picture(k); a = _pixels(i); a[here] = far[k][here]; i.pixels.foreach_set(a.ravel()); i.update(); i.pack()
    print('fur baked from farther out:', count, 'triangles')
if near:  # near=<share of the height>[:<extrusion>]
    e = near[1] if len(near) > 1 else .005; far = {k: _pixels(picture(k)) for k in PICTURES}
    for i in [i for i in bpy.data.images if i.name.startswith(low.name)]: bpy.data.images.remove(i)
    hit = bake_from_high(high, low, out, size, e, e * 2.2, angle=66); uv = low.data.uv_layers.active.data; low.data.calc_loop_triangles(); tris = low.data.loop_triangles
    tall = np.zeros((size, size), bool); from PIL import Image, ImageDraw; sheet = Image.new('1', (size, size)); pen = ImageDraw.Draw(sheet)
    for t in tris:
        if np.mean([low.data.vertices[i].co.z for i in t.vertices]) > bottom + near[0] * H: pen.polygon([tuple(np.array(uv[i].uv) * size) for i in t.loops], fill=1, outline=1)
    tall = np.array(sheet); tall |= np.roll(tall, 2, 0) | np.roll(tall, -2, 0) | np.roll(tall, 2, 1) | np.roll(tall, -2, 1)
    for k in PICTURES: i = picture(k); a = _pixels(i); use = tall & hit; a[~use] = far[k][~use]; i.pixels.foreach_set(a.ravel()); i.update(); i.pack()
    print('baked from close by:', f'{(tall & hit).sum() / max(tall.sum(), 1):.0%} of what is above')

img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3].copy()
blue = np.clip((c[..., 2] - np.maximum(c[..., 0], c[..., 1]) * 1.25) / .06, 0, 1); sure = blue > .9
if body and sure.sum() > 1000:
    grey = c @ np.array([.3, .59, .11], np.float32)
    fold = np.clip(grey / grey[sure].mean(), .35, 1.7)[..., None]
    fold = np.where(fold < 1, 1 - (1 - fold) * .4, fold)  # the high model has dark stains on flat cloth: folds come from the relief
    a[..., :3] = np.clip(c + (TEAM * fold - c) * blue[..., None], 0, 1); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
    print('texels of the team', int(sure.sum()))

# where two parts nearly touch the ray met the wrong one and the relief points away: grey patches. Limit its slope.
nrm = next(i for i in bpy.data.images if i.name.endswith('_normal')); q = _pixels(nrm); v = q[..., :3] * 2 - 1
v[v[..., 2] < .1] = (0, 0, 1); slope = np.hypot(v[..., 0], v[..., 1]) / v[..., 2]; v[..., :2] *= np.minimum(1, 1.2 / np.maximum(slope, 1e-6))[..., None]
q[..., :3] = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5; nrm.pixels.foreach_set(q.ravel()); nrm.update(); nrm.pack()
export(low, high, out, piece + '-light')
