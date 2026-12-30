"""Take the two small knobs off the left tusk of the Goblin, a slip of Tripo that the right one does not have (T669).

    blender -b --factory-startup --python-exit-code 1 -P mend.py -- <in.glb> <out.glb>

What of the left tusk lies outside the mirror image of the right one goes back onto it; paint and UV stay. Axes: front +X, his left +Y.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import load_high
src, out = sys.argv[sys.argv.index('--') + 1:]
o = load_high(src); me = o.data; bpy.ops.mesh.customdata_custom_splitnormals_clear(); n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lo, H = co[:, 2].min(), np.ptp(co[:, 2])
img = next(x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node.image; s = img.size[0]
px = np.empty(s * s * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(s, s, 4); rgb = np.zeros((n, 3)); uv = me.uv_layers.active.data
for l in me.loops: u = uv[l.index].uv; rgb[l.vertex_index] = px[int(u.y * s) % s, int(u.x * s) % s, :3]
rel = (co[:, 2] - lo) / H; face = (rel > .80) & (rel < .90) & (co[:, 0] > np.percentile(co[rel > .85][:, 0], 75)) & (abs(co[:, 1]) < .07)
ivory = face & (rgb[:, 0] > .62) & (rgb[:, 1] > .55)
print('ivory', int(ivory.sum()), 'left', co[ivory & (co[:, 1] > .02)].min(0).round(3), co[ivory & (co[:, 1] > .02)].max(0).round(3), 'right', co[ivory & (co[:, 1] < -.02)].min(0).round(3), co[ivory & (co[:, 1] < -.02)].max(0).round(3))
tris = [tuple(p.vertices) for p in me.polygons]
near = [t for t in tris if all(face[i] and co[i, 1] < 0 for i in t)]; flip = [Vector((x, -y, z)) for x, y, z in co]; tree = BVHTree.FromPolygons(flip, [t[::-1] for t in near])
low, high = co[ivory & (co[:, 1] > .02)].min(0), co[ivory & (co[:, 1] > .02)].max(0); own = face & ((co > low + (0, 0, .008)) & (co < high + .012)).all(1)  # with the grey rims of the knobs
moved = []
for i in np.flatnonzero(own):
    h, nr, _, d = tree.find_nearest(Vector(co[i]))
    if h is not None and (Vector(co[i]) - h).dot(nr) > .0006 and d < .012: me.vertices[i].co = h; moved.append(d)
print('MOVED', len(moved), 'up to', round(max(moved, default=0), 4)); me.update()
bpy.ops.object.shade_smooth(); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True)
