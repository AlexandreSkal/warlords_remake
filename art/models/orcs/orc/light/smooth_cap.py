"""Take away the pale spike Tripo grew at the back of the cap: the far ear of the side views, seen as if it stood there (T668).

    blender -b --factory-startup --python-exit-code 1 -P smooth_cap.py -- <in.glb> <out.glb>

Front +X, up +Z. The points of the spike go back to the curve of the leather around it, and its faces take the paint of the leather below.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import load_high

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; o = load_high(src); me = o.data
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); z0, H = co[:, 2].min(), np.ptp(co[:, 2])
back = (co[:, 2] > z0 + .85 * H) & (co[:, 0] < np.median(co[co[:, 2] > z0 + .85 * H, 0])) & (abs(co[:, 1]) < .05)
tip = co[back][co[back][:, 0].argmin()]; high = back & (co[:, 2] > z0 + .88 * H); tip = co[high][co[high][:, 0].argmin()]; print('TIP', tip.round(3), 'share', round((tip[2] - z0) / H, 3))
r = np.hypot(co[:, 1] - tip[1], co[:, 2] - tip[2]); R = .024; ring = back & (r > R) & (r < R + .022)
def terms(p): y, z = p[:, 1] - tip[1], p[:, 2] - tip[2]; return np.stack([np.ones_like(y), y, z, y * y, y * z, z * z], 1)
fit = np.linalg.lstsq(terms(co[ring]), co[ring, 0], rcond=None)[0]; want = terms(co) @ fit; print('ring', int(ring.sum()), 'rest', np.abs(want[ring] - co[ring, 0]).max().round(4), 'spike', (want[high] - co[high, 0]).max().round(4))
t = np.clip((r - R * .8) / (R * .2), 0, 1); spike = back & (r < R) & (co[:, 0] < want + .02)
co[spike, 0] = (want + (co[:, 0] - want) * t)[spike]; me.vertices.foreach_set('co', co.ravel())
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); start = np.array([p.loop_start for p in me.polygons]); tri = np.array([p.vertices[:] for p in me.polygons]); mid = co[tri].mean(1)
mine = np.flatnonzero(spike[tri].all(1)); near = np.flatnonzero((np.hypot(mid[:, 1] - tip[1], mid[:, 2] - tip[2] + .058) < .034) & (mid[:, 0] < tip[0] + .09) & ~spike[tri].any(1)); tree = KDTree(len(near))
for k, i in enumerate(near): tree.insert(Vector((0, *mid[i, 1:])), k)
tree.balance()
for i in mine: k = near[tree.find(Vector((0, mid[i, 1], mid[i, 2] - .058)))[1]]; uv[start[i]:start[i] + 3] = uv[start[k]:start[k] + 3]
me.uv_layers.active.data.foreach_set('uv', uv.ravel()); bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.shade_smooth(); me.update(); print('faces painted', len(mine), 'from', len(near))
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_image_format='AUTO')
