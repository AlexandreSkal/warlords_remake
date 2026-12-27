"""Light king and bearer of the Titan from their high detail models of Tripo (T522, posed first since T524).

blender -b --factory-startup -P make_light_body.py -- <body|bearer> <high.glb> <out dir> [triangles]

The high model takes its pose of the game (pose.py), is closed with small voxels and reduced; head and hands are enlarged
while it is reduced, so they keep more triangles; then the detail is baked. The bearer stands four times in the group,
so he gets few triangles. Metres, front +X: the bearer with his soles at 0, the king where he sits in the group.
Writes <piece>-light.glb and .blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pose

args = sys.argv[sys.argv.index('--') + 1:]; piece, src, out = args[:3]
# triangles, voxel, picture size, how far out a ray starts and goes (metres); then parts to enlarge: middle, radius, how much
SET = {'body': (900, .010, 2048, .026, .11, [((-.10, 0, 3.22), .22, 1.5), (pose.GRIP, .15, 1.3), ((.24, .31, 2.47), .13, 1.0), ((.10, .163, 2.85), .08, 1.5), ((.10, -.163, 2.85), .08, 1.4)]),
       'bearer': (830, .010, 2048, .038, .12, [((0, 0, 1.67), .26, 1.5), ((.24, -.27, 1.42), .16, 1.35), ((.02, .47, .75), .13, 1.1)])}[piece]
target = int(args[3]) if len(args) > 3 else SET[0]

high = load_high(src); pose.apply(high, piece)
if piece == 'body':                                                        # what is left of the domes beside the pads is dark leather: as pale as it was it read as skin
    nt = high.data.materials[0].node_tree; to = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; was = to.links[0].from_socket
    at, mix = nt.nodes.new('ShaderNodeVertexColor'), nt.nodes.new('ShaderNodeMix'); at.layer_name = 'mantle'; mix.data_type, mix.blend_type = 'RGBA', 'MULTIPLY'
    nt.links.new(at.outputs[0], mix.inputs[0]); nt.links.new(was, mix.inputs[6]); mix.inputs[7].default_value = (.42, .30, .24, 1); nt.links.new(mix.outputs[2], to)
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


class Enlarge:
    """Smoothly enlarge what is round a point, and undo it: enlarged parts keep more triangles."""
    def __init__(self, at, radius, k):
        self.c = np.array(at, float); self.r = np.linspace(0, 6, 60001); self.to = np.cumsum(np.interp(self.r, [0, radius, radius * 1.6], [k, k, 1])) * (self.r[1] - self.r[0])
    def go(self, p, back=False):
        v = p - self.c; r = np.maximum(np.linalg.norm(v, axis=1), 1e-9); n = np.interp(r, self.to, self.r) if back else np.interp(r, self.r, self.to); return self.c + v * (n / r)[:, None]


def move(f):
    p = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get('co', p); low.data.vertices.foreach_set('co', f(p.reshape(-1, 3)).ravel()); low.data.update()


bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
low.data.remesh_voxel_size = SET[1]; low.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh()
bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm)
for _ in range(4): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)      # rings and locks are for the pictures
bm.to_mesh(low.data); bm.free()
if piece == 'body':                                                        # what the shoulder pads and the helmet hide (T539)
    p = np.array([v.co for v in low.data.vertices]); r, h, y = pose.in_pads(p); gone = (r < .935) & (h > .02) & (y > .235) | (p[:, 2] > pose.HEAD[2] - .045)
    bm = bmesh.new(); bm.from_mesh(low.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(gone)], context='VERTS'); biggest(bm); bm.to_mesh(low.data); bm.free()
warps = [Enlarge(*q) for q in SET[5]]
for q in warps: move(q.go)
m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
for q in warps[::-1]: move(lambda v: q.go(v, True))
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
unwrap(low, 66, .004)
bake_from_high(high, low, out, SET[2], SET[3], SET[4], angle=80)

# Tripo made the skin wet, and pinker than the views
img, orm = (next(i for i in bpy.data.images if i.name.endswith(e)) for e in ('_color', '_orm')); a, b = _pixels(img), _pixels(orm); c = a[..., :3].copy()
skin = np.clip((c[..., 0] - c[..., 1] - .10) / .08, 0, 1) * np.clip((c[..., 2] - .28) / .1, 0, 1) * np.clip((c[..., 0] - .5) / .1, 0, 1)
a[..., :3] = c * (1 + skin[..., None] * (np.array([.985, 1.0, .88], np.float32) - 1)); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
b[..., 1] = np.maximum(b[..., 1], .68 * skin); orm.pixels.foreach_set(b.ravel()); orm.update(); orm.pack()
export(low, high, out, piece + '-light')
