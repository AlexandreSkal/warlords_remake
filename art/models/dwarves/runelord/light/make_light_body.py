"""Light body of the RuneLord, reduced from the high detail model (T211).

blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]

Same way as the Dwarf Crossbow (T203): the high model is closed with voxels, the
mail and hair are smoothed (their relief comes back in the normal picture) and it
is reduced with more triangles left on face, beard and hands. Then colour, normal,
roughness and metal are baked and the colours pulled to the approved views/body v001.
Axes: front +X, up +Z. Writes body-light.glb and body-light.blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 5550
HEAD, HANDS, LEGS = 1.7, 1.25, .8                                          # how much larger each part counts when reducing
SASH = np.array([59, 70, 100]) / 255                                       # middle blue of views/body v001 front
EYES, EYE_Z, IRIS = (-.0228, .0243), .3787, np.array([46, 34, 28]) / 255          # eyes measured on the high model
high = load_high(src)
low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = 'body_light'; bpy.context.scene.collection.objects.link(low)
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
    keep = set(best); print('dropped', len(bm.verts) - len(best), 'of', len(bm.verts)); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')


bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm)
top = max(v.co.z for v in bm.verts); bottom = min(v.co.z for v in bm.verts); H = top - bottom
rel = lambda v: (v.co.z - bottom) / H
cloth = [v for v in bm.verts if .10 < rel(v) < .84 and abs(v.co.y) < .385 and not (v.co.x > .06 and abs(v.co.y) < .1 and rel(v) > .54)]
hair = [v for v in bm.verts if rel(v) >= .84 and v.co.x < .03]
for _ in range(6): bmesh.ops.smooth_vert(bm, verts=cloth + hair, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(low.data); bm.free()


class Stretch:
    """Smoothly enlarge part of the body along one axis and across it, and undo it: larger parts keep more triangles."""
    def __init__(self, axis, steps, centre):
        self.axis, self.centre = axis, np.array(centre); self.at = np.linspace(-1, 1, 4001)
        self.k = np.interp(self.at, *zip(*steps)); way = np.cumsum(self.k) * (self.at[1] - self.at[0]); self.to = way - np.interp(0, self.at, way)
    def go(self, p, back=False):
        t = p[:, self.axis]; old = np.interp(t, self.to, self.at) if back else t; k = np.interp(old, self.at, self.k)
        q = self.centre + (p - self.centre) * (1 / k if back else k)[:, None]; q[:, self.axis] = old if back else np.interp(t, self.at, self.to); return q


def move(f):
    p = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get('co', p); low.data.vertices.foreach_set('co', f(p.reshape(-1, 3)).ravel()); low.data.update()


Z = lambda r: bottom + r * H
p = np.array([v.co for v in low.data.vertices]); head, hand = p[p[:, 2] > Z(.86)].mean(0), p[abs(p[:, 1]) > .4].mean(0)
warps = [Stretch(1, [(-.40, HANDS), (-.36, 1), (.36, 1), (.40, HANDS)], (hand[0], 0, hand[2])),
         Stretch(2, [(Z(.28), LEGS), (Z(.36), 1), (Z(.78), 1), (Z(.86), HEAD)], (head[0], 0, 0))]
for q in warps: move(q.go)
m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
for q in warps[::-1]: move(lambda v: q.go(v, True))
c = np.array([q.center for q in low.data.polygons]); r = (c[:, 2] - bottom) / H
print('triangles: head', int((r > .82).sum()), 'hands', int((abs(c[:, 1]) > .385).sum()), 'legs', int((r < .33).sum()), 'all', len(c))
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.35, angle_shape_threshold=.6)
print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
unwrap(low, 60, .003)
bake_from_high(high, low, out, 2048, .014, .035, angle=66)


def positions(n):
    """Where on the body every texel lies: a picture of x, y, z."""
    at = np.zeros((n, n, 3), np.float32); at[..., 2] = -9; uv = low.data.uv_layers.active.data; low.data.calc_loop_triangles()
    for t in low.data.loop_triangles:
        q = np.array([uv[l].uv for l in t.loops]) * n; p = np.array([low.data.vertices[v].co for v in t.vertices]); m = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, n)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w = np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])); ok = (w > -.1).all(0)
        at[y0:y1, x0:x1][ok] = np.einsum('ikl,ij->klj', w, p)[ok]
    return at


def around(c, k=10):
    """Mean colour of the square round every texel."""
    s = np.pad(c.astype(np.float64), ((k + 1, k), (k + 1, k), (0, 0)), mode='edge').cumsum(0).cumsum(1); d = 2 * k + 1
    return ((s[d:, d:] - s[:-d, d:] - s[d:, :-d] + s[:-d, :-d]) / d ** 2).astype(np.float32)


# Tripo's colours pulled to views/body v001 front
img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3].copy(); at = positions(a.shape[0]); high_up = (at[..., 2] - bottom) / H
grey = lambda q: q @ np.array([.3, .59, .11], np.float32)
r, g, b = c[..., 0], c[..., 1], c[..., 2]
blue = np.clip((b - np.maximum(r, g) * 1.12) / .05, 0, 1); near = around(c)
on = lambda v, lo, hi, soft: np.clip((v - lo) / soft, 0, 1) * np.clip((hi - v) / soft, 0, 1)
mail = on(high_up, .27, .86, .01) * on(at[..., 1], -.372, .372, .004) * np.clip((.36 - grey(near)) / .06, 0, 1) * np.clip((.055 - (near[..., 0] - near[..., 2])) / .03, 0, 1) * np.clip((.05 - (near[..., 2] - near[..., 0])) / .02, 0, 1)
steel = (grey(c) * .8 + .11)[..., None] * np.array([1.04, 1, .95])         # rings less black, without the blue tint
new = c + (steel - c) * (mail * (1 - blue))[..., None]
cloth = high_up > .08; sure = (blue > .9) & cloth & (near[..., 2] - near[..., 0] > .1); mid = np.median(c[sure], 0)
fold = np.clip(grey(c) / grey(mid), .3, 2)[..., None] ** .5                # Tripo made the belt lighter than the hanging ends
wool = blue * cloth * np.clip((near[..., 2] - near[..., 0] - .05) / .05, 0, 1)
new += (SASH * .97 * fold - new) * wool[..., None]
skin = (abs(at[..., 1]) > .40); m = np.median(c[skin], 0); spot = skin * np.clip((.42 - grey(c)) / .08, 0, 1)      # black spot on the thumb
new += (m - new) * spot[..., None]
for y in EYES:                                                             # the reduction lost the dark iris under the brow
    d = np.hypot(at[..., 1] - y, (at[..., 2] - EYE_Z) / .75); face = at[..., 0] > .02
    new *= 1 - .22 * (face * np.exp(-(d / .010) ** 2))[..., None]
    new += (IRIS - new) * (face * np.clip((.0044 - d) / .0012, 0, 1))[..., None]
print('texels: sash', int(sure.sum()), 'mail', int((mail > .5).sum()), 'thumb spot', int((spot > .5).sum()))
a[..., :3] = np.clip(new, 0, 1); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()

# where two parts nearly touch the ray met the wrong one and the relief points away: grey patches. Limit its slope.
nrm = next(i for i in bpy.data.images if i.name.endswith('_normal')); q = _pixels(nrm); v = q[..., :3] * 2 - 1
v[v[..., 2] < .1] = (0, 0, 1); slope = np.hypot(v[..., 0], v[..., 1]) / v[..., 2]; v[..., :2] *= np.minimum(1, 1.2 / np.maximum(slope, 1e-6))[..., None]
q[..., :3] = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5; nrm.pixels.foreach_set(q.ravel()); nrm.update(); nrm.pack()
export(low, high, out, 'body-light')
