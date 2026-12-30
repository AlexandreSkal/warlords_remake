"""Small teeth of the upper jaw of the wolf in ivory: Tripo painted them as gum (T677).

    blender -b --factory-startup --python-exit-code 1 -P mend_wolf.py -- <wolf from Tripo.glb> <out.glb>
"""
import sys
import bpy
import numpy as np
src, dst = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world.identity(); me = o.data
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
n = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node
while n.type != 'TEX_IMAGE': n = next(i for i in n.inputs if i.links).links[0].from_node
img = n.image; N = img.size[0]; a = np.empty(N * N * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(N, N, 4); new = a.copy()
co = np.array([v.co for v in me.vertices]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float); me.calc_loop_triangles(); count = 0
for t in me.loop_triangles:
    p = co[list(t.vertices)]; c = p.mean(0)
    if not (.418 < c[0] < .456 and .068 < c[2] < .091 and abs(c[1]) > .018): continue
    q = uv[list(t.loops)] * N; x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 1; gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); M = np.vstack([q.T, [1, 1, 1]]); d = abs(np.linalg.det(M))
    if d < 1e-9: continue
    b = np.einsum('ij,jkl->ikl', np.linalg.inv(M), np.stack([gx, gy, np.ones(gx.shape)])); k = b.min(0) > -.2; r, s = np.clip(gy[k].astype(int), 0, N - 1), np.clip(gx[k].astype(int), 0, N - 1); z = b[:, k].T @ p[:, 2]; v = a[r, s, :3]
    red = np.clip((v[:, 0] / np.maximum(v[:, 1], .02) - 1.35) / .4, 0, 1) * np.clip((.0885 - z) / .004, 0, 1); ivory = np.array([.80, .66, .48]) * (.72 + .28 * np.clip((.088 - z) / .012, 0, 1))[:, None]; new[r, s, :3] = v * (1 - red[:, None]) + ivory * red[:, None]; count += int((red > .5).sum())
img.pixels.foreach_set(new.ravel()); img.update(); img.pack(); print('texels of teeth', count)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_tangents=False); print('SAVED', len(me.polygons))
