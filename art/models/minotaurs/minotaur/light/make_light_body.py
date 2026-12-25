"""Light body of the Minotaur, reduced from the high detail model (T304).

blender -b -P make_light_body.py -- <high.glb> <out dir> [triangles]

Same way as the Human Peasant (T297): the high model is closed with voxels, coat and hair are
smoothed and it is reduced with more triangles left on head and hands. Then colour, normal,
roughness and metal are baked, and the breeches pulled to the approved views/body v001.
Axes: front +X, up +Z. Writes body-light.glb and body-light.blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 5110
HEAD, HANDS, LEGS = 1.5, 1.25, .9                                          # how much larger each part counts when reducing
high = load_high(src)
low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = 'body_light'; bpy.context.scene.collection.objects.link(low)
low.data.materials.clear()
while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
bm = bmesh.new(); bm.from_mesh(low.data)                                   # locks of the mane curl into small loops under the ears: fill them
for side in (1, -1): bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.Translation((-.040, side * .113, .309)) @ Matrix.Diagonal((.030, .013, .012, 1)))
bm.to_mesh(low.data); bm.free()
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
    keep = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')


bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm)
top = max(v.co.z for v in bm.verts); bottom = min(v.co.z for v in bm.verts); H = top - bottom
rel = lambda v: (v.co.z - bottom) / H
fur = [v for v in bm.verts if .06 < rel(v) < .97 and abs(v.co.y) < .40 and not (rel(v) > .72 and v.co.x > .02 and abs(v.co.y) < .13)
       and not (rel(v) > .85 and abs(v.co.y) > .05)]                       # not hands, hooves, face, horns
for _ in range(6): bmesh.ops.smooth_vert(bm, verts=fur, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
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
p = np.array([v.co for v in low.data.vertices]); head, hand = p[(p[:, 2] > Z(.80)) & (abs(p[:, 1]) < .15)].mean(0), p[abs(p[:, 1]) > .4].mean(0)
warps = [Stretch(1, [(-.40, HANDS), (-.36, 1), (.36, 1), (.40, HANDS)], (hand[0], 0, hand[2])),
         Stretch(2, [(Z(.18), LEGS), (Z(.26), 1), (Z(.74), 1), (Z(.82), HEAD)], (head[0], 0, 0))]
for q in warps: move(q.go)
m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
for q in warps[::-1]: move(lambda v: q.go(v, True))
c = np.array([q.center for q in low.data.polygons]); r = (c[:, 2] - bottom) / H
print('triangles: head', int((r > .8).sum()), 'hands', int((abs(c[:, 1]) > .385).sum()), 'legs', int((r < .22).sum()), 'all', len(c))
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.35, angle_shape_threshold=.6)
print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
unwrap(low, 60, .003)


def folded(n=1024):
    """Faces that lie on another one in the picture, the smaller of each two: smart project folds the tunic onto the jerkin."""
    owner = np.full((n, n), -1, np.int32); uv = low.data.uv_layers.active.data; low.data.calc_loop_triangles(); found = set(); size = [p.area for p in low.data.polygons]
    for t in low.data.loop_triangles:
        q = np.array([uv[l].uv for l in t.loops]) * n; m = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, n)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        inside = (np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])) > .02).all(0); part = owner[y0:y1, x0:x1]
        for other in np.unique(part[inside]):
            if other >= 0 and other != t.polygon_index: found.add(int(min(other, t.polygon_index, key=lambda k: size[k])))
        part[inside] = t.polygon_index
    return found


for _ in range(3):                                                         # give them their own place in the picture
    bad = folded(); print('folded faces', len(bad))
    if not bad: break
    for p in low.data.polygons: p.select = p.index in bad
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=np.radians(30), island_margin=.003)
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.003, rotate=False)
    bpy.ops.object.mode_set(mode='OBJECT')
bake_from_high(high, low, out, 2048, .014, .035, angle=66)

img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img)

# Tripo made the breeches more orange: pull them to views/body v001 front (its blue is the one of the back view)
root = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(root, 'content/art/unit-standard.json')): root = os.path.dirname(root)
pic = bpy.data.images.load(os.path.join(root, 'content/art/minotaurs/minotaur/views/body/v001/front.png')); f = _pixels(pic)[..., :3]; n = f.shape[0]
c = a[..., :3].copy(); uv = low.data.uv_layers.active.data; cloth = np.zeros(c.shape[:2], bool); m = c.shape[0]; low.data.calc_loop_triangles()
for t in low.data.loop_triangles:                                          # texels of the breeches: by height, away from the arms
    p = t.center
    if not (.20 < (p.z - bottom) / H < .36 and abs(p.y) < .19): continue
    q = np.array([uv[l].uv for l in t.loops]) * m; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, m)
    k = np.vstack([q.T, [1, 1, 1]])
    if abs(np.linalg.det(k)) < 1e-6: continue
    gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); cloth[y0:y1, x0:x1] |= (np.einsum('ij,jkl->ikl', np.linalg.inv(k), np.stack([gx, gy, np.ones(gx.shape)])) > -.15).all(0)
tan = lambda q: np.clip((q[..., 0] / np.maximum(q[..., 2], .02) - 1.75) / .25, 0, 1) * np.clip((q[..., 0] - .30) / .1, 0, 1)
legs = f[int(n * .33):int(n * .43), int(n * .30):int(n * .70)]            # rows count from the bottom
mask = tan(c) * cloth; have = np.median(c[mask > .9], 0); want = np.median(legs[(tan(legs) == 1) & (legs.min(-1) < .7)], 0); print('breeches', (have * 255).round(), 'to', (want * 255).round())
c = np.clip(c * (1 + (want / have - 1) * mask[..., None]), 0, 1)
a[..., :3] = c; img.pixels.foreach_set(a.ravel()); img.update(); img.pack(); bpy.data.images.remove(pic)

# where two parts nearly touch the ray met the wrong one and the relief points away: limit its slope
nrm = next(i for i in bpy.data.images if i.name.endswith('_normal')); q = _pixels(nrm); v = q[..., :3] * 2 - 1
v[v[..., 2] < .1] = (0, 0, 1); slope = np.hypot(v[..., 0], v[..., 1]) / v[..., 2]; v[..., :2] *= np.minimum(1, 1.2 / np.maximum(slope, 1e-6))[..., None]
q[..., :3] = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5; nrm.pixels.foreach_set(q.ravel()); nrm.update(); nrm.pack()
export(low, high, out, 'body-light')
