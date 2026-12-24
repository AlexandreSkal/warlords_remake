"""Build the light body of the Dwarf Crossbow from its high detail model (T203).

blender -b -P make_light_body.py -- <high.glb> <out dir> [triangles]

Tripo's own light body came with holes and slipped textures, so the high model is
closed with small voxels, its fur is smoothed, and it is reduced with more triangles
left on face and hands. Then colour, normal, roughness and metal are baked.
Axes: front +X, up +Z. Writes body-light.glb and body-light.blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 4700
HEAD, HANDS, LEGS = 1.8, 1.25, .8                                          # how much larger each part counts when reducing
SHIRT = 1.25                                                               # Tripo darkened the charcoal wool: back to views/body v001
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
    keep = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')


bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm)
top = max(v.co.z for v in bm.verts); bottom = min(v.co.z for v in bm.verts); H = top - bottom
rel = lambda v: (v.co.z - bottom) / H
fur = [v for v in bm.verts if .33 < rel(v) < .86 and abs(v.co.y) < .24]
hair = [v for v in bm.verts if rel(v) >= .86 and v.co.x < .02]
for _ in range(5): bmesh.ops.smooth_vert(bm, verts=fur + hair, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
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
p = np.array([v.co for v in low.data.vertices]); head, hand = p[p[:, 2] > Z(.84)].mean(0), p[abs(p[:, 1]) > .4].mean(0)
warps = [Stretch(1, [(-.40, HANDS), (-.36, 1), (.36, 1), (.40, HANDS)], (hand[0], 0, hand[2])),
         Stretch(2, [(Z(.28), LEGS), (Z(.36), 1), (Z(.80), 1), (Z(.88), HEAD)], (head[0], 0, 0))]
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

img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3]
wool = np.clip((.36 - c.max(-1)) / .08, 0, 1) * np.clip((.055 - (c[..., 0] - c[..., 2])) / .03, 0, 1)
a[..., :3] = np.clip(c * (1 + (SHIRT - 1) * wool[..., None]), 0, 1); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
export(low, high, out, 'body-light')
