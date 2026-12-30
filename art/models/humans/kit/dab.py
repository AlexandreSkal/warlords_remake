"""Paint out a spot the bake left on a light model (T607): texels within <radius> of a point get the mean colour around it.

    blender -b --python-exit-code 1 -P dab.py -- <body-light.blend> <out .glb> <x,y,z,radius> [...]     (axes of the light model: front +X)
"""
import sys
import bpy
import numpy as np
src, out, *spots = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=src); o = next(x for x in bpy.data.objects if x.type == 'MESH' and x.name.endswith('light')); me = o.data; me.calc_loop_triangles()
img = next(i for i in bpy.data.images if i.name.endswith('_color')); n = img.size[0]; a = np.empty(n * n * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(n, n, 4); uv = me.uv_layers[0].data
for spot in spots:
    *p, r = map(float, spot.split(',')); p = np.array(p); near = []
    for t in me.loop_triangles:
        c = np.array([me.vertices[i].co for i in t.vertices]); q = np.array([uv[l].uv for l in t.loops]) * n
        if np.linalg.norm(c.mean(0) - p) > r * 3 + np.ptp(c, 0).max(): continue
        m = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, n); gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        b = np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx + .5, gy + .5, np.ones(gx.shape)])); k = (b > -.05).all(0); d = np.linalg.norm(np.einsum('ikl,ij->klj', b, c) - p, axis=2)
        near += zip(gy[k], gx[k], d[k])
    near = np.array(near); y, x = near[:, 0].astype(int), near[:, 1].astype(int); ring = (near[:, 2] > r) & (near[:, 2] < r * 2); put = near[:, 2] <= r
    colour = np.median(a[y[ring], x[ring], :3], axis=0); print('SPOT', spot, int(put.sum()), 'texels', colour.round(2)); assert put.sum() > 10; a[y[put], x[put], :3] = colour
img.pixels.foreach_set(a.ravel()); img.update(); img.pack(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_tangents=True)
