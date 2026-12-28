"""Light body of the Dwarf Hero, reduced from the high detail model (T579).

blender -b --factory-startup -P make_light_body.py -- <body high.glb> <out dir> [triangles] [mesh]

Same way as the RuneLord (T211): the high model is closed with voxels, mail, beard and lozenges are smoothed (their
relief comes back in the normal picture) and it is reduced with more triangles left on head and hands. Before that
the faint edge down the middle of the golden plate is rounded off in the high model. After the bake the steel gets
the grey of the hammer and the sash the blue of the banner. `mesh` stops before the bake.
Axes: front +X, up +Z. Writes body-light.glb and body-light.blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 5150
HEAD, HANDS, LEGS = 1.6, 1.2, .85                                          # how much larger each part counts when reducing
SASH = np.array([0x2F, 0x5F, 0xA8]) / 255 * .88                               # the blue of views/body and of the banner
STEEL = .72                                                                # Tripo's steel is nearly white
high = load_high(src)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.shade_smooth()


def round_keel(me, reach=.045):
    """The plate has an edge at y = 0, front and back: at every height |y| becomes a curve that starts flat."""
    p = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); n = np.empty(p.size); me.vertices.foreach_get('normal', n); n = n.reshape(-1, 3)
    lo, H = p[:, 2].min(), np.ptp(p[:, 2]); r = (p[:, 2] - lo) / H; y = abs(p[:, 1]); steps = np.arange(.55, .87, .01)
    for s in (1, -1):
        on = (y < reach) & (p[:, 0] * s > .02) & (n[:, 0] * s > .55); slope = []
        for a in steps:                                                    # how fast the normal turns away right beside the middle
            m = on & (abs(r - a) < .012) & (y > .001) & (y < .010); slope.append(np.median(n[m, 1] * np.sign(p[m, 1]) / (n[m, 0] * s)) if m.sum() > 20 else 0)
        slope = np.convolve(np.clip(slope, 0, .16), np.ones(3) / 3, 'same'); inside = np.interp(r, [.585, .605, .80, .82], [0, 1, 1, 0]) if s > 0 else np.interp(r, [.565, .585, .83, .85], [0, 1, 1, 0])
        k = np.interp(r, steps, slope) * inside; q = np.where(y < reach, (y * y / reach + reach) / 2 - y, 0); p[on, 0] -= s * (k * q)[on]
        print('keel', 'front' if s > 0 else 'back', 'slope %.3f' % slope.max(), 'moved at most %.4f' % (k * q)[on].max())
    me.vertices.foreach_set('co', p.ravel()); me.update()


round_keel(high.data)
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
cloth = [v for v in bm.verts if .06 < rel(v) < .80 and abs(v.co.y) < .37 and not (rel(v) > .74 and abs(v.co.y) > .09)]
hair = [v for v in bm.verts if .79 < rel(v) < .885 and v.co.x > .02 and abs(v.co.y) < .07]
for _ in range(6): bmesh.ops.smooth_vert(bm, verts=list(set(cloth + hair)), factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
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
if 'mesh' in args: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'body-mesh.blend')); sys.exit()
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


# steel, sash and brow
img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3].copy(); at = positions(a.shape[0]); r_ = (at[..., 2] - bottom) / H; y = abs(at[..., 1])
grey = lambda q: q @ np.array([.3, .59, .11], np.float32); near = around(c, 6)
on = lambda v, lo, hi, soft: np.clip((v - lo) / soft, 0, 1) * np.clip((hi - v) / soft, 0, 1)
plain = np.clip((.10 - np.ptp(near, axis=-1)) / .05, 0, 1)                  # no colour of its own: steel, not gold, skin or cloth
hips, arms = on(r_, .325, .545, .006), on(y, .13, .285, .006) * on(r_, .62, .88, .01)
steel = plain * np.maximum(hips, arms) * np.clip((grey(near) - .30) / .15, 0, 1)
new = c * (1 - steel[..., None] * (1 - STEEL * np.array([1, 1.005, 1.02], np.float32)))
blue = np.clip((c[..., 2] - np.maximum(c[..., 0], c[..., 1]) * 1.15) / .06, 0, 1) * on(r_, .50, .66, .01); sure = blue > .9
fold = np.clip(grey(c) / np.median(grey(c)[sure]), .35, 1.8)[..., None]; new += (SASH * fold - new) * blue[..., None]
head = (r_ > .945) & (at[..., 0] > .03); tone = np.median(c[(r_ > .97)], 0)   # two dark spots on the forehead
spot = head * np.clip((grey(tone) * 1.0 - grey(c)) / .03, 0, 1); new += (tone - new) * spot[..., None] * .95
print('texels: sash', int(sure.sum()), 'steel', int((steel > .5).sum()), 'spots', int((spot > .5).sum()))
a[..., :3] = np.clip(new, 0, 1); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()

# where two parts nearly touch the ray met the wrong one and the relief points away: grey patches. Limit its slope.
nrm = next(i for i in bpy.data.images if i.name.endswith('_normal')); q = _pixels(nrm); v = q[..., :3] * 2 - 1
v[v[..., 2] < .1] = (0, 0, 1); slope = np.hypot(v[..., 0], v[..., 1]) / v[..., 2]; v[..., :2] *= np.minimum(1, 1.2 / np.maximum(slope, 1e-6))[..., None]
q[..., :3] = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5; nrm.pixels.foreach_set(q.ravel()); nrm.update(); nrm.pack()
export(low, high, out, 'body-light')
