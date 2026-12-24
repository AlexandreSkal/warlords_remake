"""Light body of the Dwarf Berserker, reduced from the high detail model (T227).

blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]

Same way as the RuneLord (T211): the high model is closed with voxels, the ring mail is
smoothed (its relief comes back in the normal picture) and it is reduced, then colour, normal,
roughness and metal are baked and the colours pulled to the approved views/body v001.
The head is always inside the closed helmet: it is pressed flat into a lid at the neck, so
its triangles go to the parts one sees. model/body v001 keeps the head.
Axes: front +X, up +Z. Writes body-light.glb and body-light.blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 5050
HANDS, LEGS, NECK = 1.15, .9, .866                                          # how much larger hands and legs count when reducing; height of the lid over the body height
high = load_high(src)
low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = 'body_light'; bpy.context.scene.collection.objects.link(low)
low.data.materials.clear()
while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])


def move(f):
    p = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get('co', p); low.data.vertices.foreach_set('co', f(p.reshape(-1, 3)).ravel()); low.data.update()


co = np.array([v.co for v in low.data.vertices]); bottom, H = co[:, 2].min(), np.ptp(co[:, 2]); Z = lambda r: bottom + r * H
neck = co[(abs(co[:, 1]) < .13) & (abs(co[:, 2] - Z(NECK)) < .01)]; mid = (neck.min(0) + neck.max(0))[:2] / 2; print('neck', mid.round(3))
def behead(p):
    q = p.copy(); lid = Z(NECK - .034 * np.clip((p[:, 0] - mid[0]) / .07, 0, 1)); up = (abs(p[:, 1]) < .13) & (p[:, 2] > lid)      # lower in front, under the chin
    q[up, 2] = lid[up] + (p[up, 2] - lid[up]) * .04; q[up, :2] = mid + (p[up, :2] - mid) * .7; return q      # face and beard go in as well
move(behead)
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
low.data.remesh_voxel_size = .0032; low.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh()


def biggest(bm):
    """Drop everything but the largest connected piece: hidden inner shells and loose bits."""
    left, best = set(bm.verts), []
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().link_edges:
                for v in e.verts:
                    if v in left: left.remove(v); todo.append(v); part.append(v)
        if len(part) > len(best): best = part
    keep = set(best); print('dropped', len(bm.verts) - len(best), 'of', len(bm.verts)); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')


bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm); rel = lambda v: (v.co.z - bottom) / H
mail = [v for v in bm.verts if rel(v) > .775 and abs(v.co.y) < .115]
for _ in range(8): bmesh.ops.smooth_vert(bm, verts=mail, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(low.data); bm.free()


class Stretch:
    """Smoothly enlarge part of the body along one axis and across it, and undo it: larger parts keep more triangles."""
    def __init__(self, axis, steps, centre):
        self.axis, self.centre = axis, np.array(centre); self.at = np.linspace(-1, 1, 4001)
        self.k = np.interp(self.at, *zip(*steps)); way = np.cumsum(self.k) * (self.at[1] - self.at[0]); self.to = way - np.interp(0, self.at, way)
    def go(self, p, back=False):
        t = p[:, self.axis]; old = np.interp(t, self.to, self.at) if back else t; k = np.interp(old, self.at, self.k)
        q = self.centre + (p - self.centre) * (1 / k if back else k)[:, None]; q[:, self.axis] = old if back else np.interp(t, self.at, self.to); return q


p = np.array([v.co for v in low.data.vertices]); hand = p[abs(p[:, 1]) > .42].mean(0)
warps = [Stretch(1, [(-.43, HANDS), (-.39, 1), (.39, 1), (.43, HANDS)], (hand[0], 0, hand[2])), Stretch(2, [(Z(.24), LEGS), (Z(.32), 1)], (0, 0, 0))]
for q in warps: move(q.go)
m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
for q in warps[::-1]: move(lambda v: q.go(v, True))
c = np.array([q.center for q in low.data.polygons]); r = (c[:, 2] - bottom) / H
print('triangles: lid', int((r > NECK - .005).sum()), 'hands', int((abs(c[:, 1]) > .41).sum()), 'legs', int((r < .28).sum()), 'all', len(c))
bm = bmesh.new(); bm.from_mesh(low.data)
for s in (1, -1):                                                          # shoulder spikes end in one point: the small flat top the voxels left baked dark
    top = max((v for v in bm.verts if v.co.y * s > .13), key=lambda v: v.co.z); at = top.co.copy(); ends = [v for v in bm.verts if (v.co - at).length < .012]
    print('spike', len(ends)); bmesh.ops.pointmerge(bm, verts=ends, merge_co=at)
bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.35, angle_shape_threshold=.6)
print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
unwrap(low, 60, .003)
bake_from_high(high, low, out, 2048, .012, .030, angle=66)

# Tripo's blue cloth and iron pulled to views/body v001 front
root = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(root, 'content/art/unit-standard.json')): root = os.path.dirname(root)
pic = bpy.data.images.load(os.path.join(root, 'content/art/dwarves/dwarf-berserker/views/body/v001/front.png')); f = _pixels(pic)[..., :3].reshape(-1, 3); f = f[f.min(1) < .8]
img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3].copy()
grey = lambda q: q @ np.array([.3, .59, .11], np.float32); sat = lambda q: (q[..., 2] - q[..., 0]) / np.maximum(q[..., 2], .04)
wool, iron = lambda q: np.clip((sat(q) - .19) / .05, 0, 1), lambda q: np.clip((sat(q) + .02) / .04, 0, 1) * np.clip((.19 - sat(q)) / .04, 0, 1)
new = c.copy(); flat = c.reshape(-1, 3)
for name, part in (('wool', wool), ('iron', iron)):
    want, have = np.median(f[part(f) == 1], 0), np.median(flat[part(flat) == 1], 0); w = part(c)[..., None]
    k = want / grey(want) / (have / grey(have)) * (grey(want) / grey(have) if name == 'wool' else 1); print(name, (have * 255).round(), 'to', (want * 255).round()); new += (c * k - c) * w
a[..., :3] = np.clip(new, 0, 1); img.pixels.foreach_set(a.ravel()); img.update(); img.pack(); bpy.data.images.remove(pic)

# where two parts nearly touch the ray met the wrong one and the relief points away: limit its slope
nrm = next(i for i in bpy.data.images if i.name.endswith('_normal')); q = _pixels(nrm); v = q[..., :3] * 2 - 1
v[v[..., 2] < .1] = (0, 0, 1); slope = np.hypot(v[..., 0], v[..., 1]) / v[..., 2]; v[..., :2] *= np.minimum(1, 1.2 / np.maximum(slope, 1e-6))[..., None]
q[..., :3] = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5; nrm.pixels.foreach_set(q.ravel()); nrm.update(); nrm.pack()
export(low, high, out, 'body-light')
