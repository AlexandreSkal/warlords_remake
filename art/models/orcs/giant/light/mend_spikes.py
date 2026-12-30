"""Take the black of the hair off the shoulder spikes that stand beside it (T674): Tripo painted them half with hair.

    blender -b --factory-startup --python-exit-code 1 -P mend_spikes.py -- <in.glb> <out.glb>

Only the colour picture of the high detail model changes: in a box round the inner spike of each shoulder dark texels get the colour of that spike.
"""
import sys
import bpy
import numpy as np

src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.context.scene.objects if x.type == 'MESH'); me = o.data; me.calc_loop_triangles()
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
loops = np.empty(len(tri) * 3, int); me.loop_triangles.foreach_get('loops', loops); loops = loops.reshape(-1, 3)
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
low, high = co.min(0), co.max(0); mid = (low[2] + high[2]) / 2; c = co[tri].mean(1)
near = (abs(c[:, 1]) > .100) & (abs(c[:, 1]) < .150) & (c[:, 2] > mid + .295) & (c[:, 2] < mid + .37)
mat = me.materials[0]; b = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); im = b.inputs['Base Color'].links[0].from_node.image
w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
def texel(p): return np.clip((p * (w, h)).astype(int), 0, (w - 1, h - 1))
total = 0
for side in (1, -1):
    t = np.flatnonzero(near & (c[:, 1] * side > 0)); seen = a[tuple(texel(uv[loops[t]].mean(1)).T[::-1])][:, :3]
    dark = seen.max(1) < .30; horn = np.median(seen[(seen[:, 0] > .4) & (seen[:, 0] > seen[:, 2] * 1.5)], axis=0); print('side', side, 'triangles', len(t), 'dark', int(dark.sum()), 'horn', horn.round(3))
    mask = np.zeros((h, w), bool)
    for q in uv[loops[t[dark]]] * (w, h):
        x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 2
        if x1 - x0 < 60 and y1 - y0 < 60: mask[max(y0, 0):y1, max(x0, 0):x1] = True
    mask &= a[..., :3].max(2) < .36; total += int(mask.sum())
    old = a[mask][:, :3]; a[mask, :3] = np.clip(horn * (.75 + .9 * old.mean(1, keepdims=True)), 0, 1)
im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); print('texels', total)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=95)
