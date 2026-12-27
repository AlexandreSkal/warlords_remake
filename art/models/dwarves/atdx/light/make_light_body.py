"""Light king and bearer of the Titan from their high detail models of Tripo (T522).

blender -b --factory-startup -P make_light_body.py -- <body|bearer> <high.glb> <out dir> [triangles]

Same method as the Dwarf Lord (T210): the high model is closed with small voxels and reduced, with the share
of triangles of each part set by enlarging it first; then the detail is baked. The bearer stands four times
in the group, so he gets few triangles. Axes: front +X, up +Z, widest side 1.
Writes <piece>-light.glb and .blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; piece, src, out = args[:3]
# triangles, voxel, how much larger head, hands, legs count when reducing, picture size, how far out a ray starts and goes
SET = {'body': (1200, .005, 1.5, .8, .95, 2048, .022, .06), 'bearer': (830, .005, 1.5, .8, .95, 2048, .022, .06)}[piece]
target = int(args[3]) if len(args) > 3 else SET[0]; HEAD, HANDS, LEGS = SET[2:5]

high = load_high(src)
co = np.empty(len(high.data.vertices) * 3); high.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
bottom, H = co[:, 2].min(), np.ptp(co[:, 2])
low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = piece + '_light'; bpy.context.scene.collection.objects.link(low)
low.data.materials.clear()
while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])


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


bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
low.data.remesh_voxel_size = SET[1]; low.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh()
bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm)
for _ in range(4): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)      # rings and locks are for the pictures
bm.to_mesh(low.data); bm.free()
Z = lambda r: bottom + r * H; p = np.array([v.co for v in low.data.vertices]); head, hand = p[p[:, 2] > Z(.85)].mean(0), p[abs(p[:, 1]) > .4].mean(0)
warps = [Stretch(1, [(-.40, HANDS), (-.36, 1), (.36, 1), (.40, HANDS)], (hand[0], 0, hand[2])),
         Stretch(2, [(Z(.24), LEGS), (Z(.32), 1), (Z(.76), 1), (Z(.84), HEAD), (Z(.94), HEAD), (Z(1), 1)], (head[0], 0, 0))]
for q in warps: move(q.go)
m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
for q in warps[::-1]: move(lambda v: q.go(v, True))
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
unwrap(low, 66, .004)
bake_from_high(high, low, out, SET[5], SET[6], SET[7], angle=80)

# Tripo made the skin wet, and pinker than the views
img, orm = (next(i for i in bpy.data.images if i.name.endswith(e)) for e in ('_color', '_orm')); a, b = _pixels(img), _pixels(orm); c = a[..., :3].copy()
skin = np.clip((c[..., 0] - c[..., 1] - .10) / .08, 0, 1) * np.clip((c[..., 2] - .28) / .1, 0, 1) * np.clip((c[..., 0] - .5) / .1, 0, 1)
a[..., :3] = c * (1 + skin[..., None] * (np.array([.985, 1.0, .88], np.float32) - 1)); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
b[..., 1] = np.maximum(b[..., 1], .68 * skin); orm.pixels.foreach_set(b.ravel()); orm.update(); orm.pack()
export(low, high, out, piece + '-light')
